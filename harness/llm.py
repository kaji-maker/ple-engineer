# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Dual streaming LLM backends (Anthropic Messages & OpenAI Chat/Responses)."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
import json
import random
import re
import types
from typing import Any

import anthropic
import openai
import taskbridge

from .config import HarnessConfig, RATE_LIMIT_WAITS, RETRY_WAITS

RATE_LIMIT_TEXT_RE = re.compile(
    r"\b429\b|resource_exhausted|rate[ _]?limit|overloaded|too many requests",
    re.I,
)

NON_RETRYABLE_ERROR_RE = re.compile(
    r'"code"\s*:\s*40[123]\b'
    r"|status[_ ]?code['\":=\s]+40[123]\b"
    r"|prepayment credits"
    r"|credits? (?:are |is )?depleted"
    r"|insufficient_quota"
    r"|invalid_api_key"
    r"|api[ _]?key[^.\n]{0,30}not valid"
    r"|authentication_error"
    r"|permission_denied",
    re.I,
)

CONTEXT_FULL_RE = re.compile(
    r"context.?(length|window|size|limit)|maximum context|too many"
    r" tokens|prompt is too long|maximum prompt length"
    r"|(input|prompt|request|messages?)\b[^.]{0,40}(too long|exceed)"
    r"|exceed[^.]{0,40}(token|context)",
    re.I,
)
WINDOW_RE = re.compile(
    r"maximum context length (?:is |of )?(\d+)"
    r"|context (?:window|length|size)(?: limit)?(?: is| of)? (\d+)"
    r"|tokens? > (\d+) maximum|maximum number of tokens allowed \((\d+)\)"
    r"|maximum prompt length is (\d+)",
    re.I,
)
PROMPT_RE = re.compile(
    r"(\d+) input tokens|(\d+) in the messages|prompt is too long: (\d+)"
    r"|input token count \((\d+)\)|request contains (\d+) tokens",
    re.I,
)
RESPONSES_ONLY_RE = re.compile(
    r"/v1/responses|not supported.{0,80} in /v1/chat/completions"
)
UNSUPPORTED_RE = re.compile(
    r"unsupported|unrecogni[sz]ed|unknown|not supported|does not support|not"
    r" (allowed|permitted)|extra (inputs|fields)|unexpected",
    re.I,
)
BAD_REQUEST_CODES = frozenset({
    "invalid_request_error",
    "context_length_exceeded",
    "invalid_value",
    "invalid_prompt",
})
CALL_FIELDS = {"index", "id", "type", "function"}
FUNCTION_FIELDS = {"name", "arguments"}
DELTA_FIELDS = {
    "role",
    "content",
    "tool_calls",
    "function_call",
    "refusal",
    "audio",
    "annotations",
    "reasoning_content",
    "reasoning",
}
MIN_OUTPUT = 1024
CONTEXT_MARGIN = 1024


class OutOfTimeError(Exception):
  """Raised when retrying a model call would exceed the remaining task time."""


class CutOffError(asyncio.TimeoutError):
  """Raised when a model stream hits its per-call time reserve."""


class StreamCutError(Exception):
  """Raised when an SSE stream drops before a complete finish reason."""


class StreamBadRequestError(Exception):
  """Raised when an SSE stream yields a 400-equivalent error payload."""


@dataclass
class ModelReply:
  """Normalized assistant turn across Anthropic and OpenAI backends."""

  text: str = ""
  tool_calls: list[dict[str, Any]] = field(default_factory=list)
  finish_reason: str | None = None
  input_tokens: int = 0
  output_tokens: int = 0
  cache_read_tokens: int = 0
  cache_write_tokens: int = 0
  anthropic_blocks: list[dict[str, Any]] | None = None
  openai_extra: dict[str, Any] = field(default_factory=dict)
  reasoning: str = ""

  def to_message(self) -> dict[str, Any]:
    """Converts this reply into our canonical conversation turn dictionary."""
    return {
        "role": "assistant",
        "text": self.text,
        "tool_calls": self.tool_calls,
        "anthropic_blocks": self.anthropic_blocks,
        "openai_extra": self.openai_extra,
        "reasoning": self.reasoning,
    }


def strip_think_tags(text: str) -> str:
  """Strips `<think>...</think>` blocks emitted inline by open reasoning models."""
  return re.sub(r"<think>.*?(</think>|$)", "", text or "", flags=re.S).strip()


def _parse_json_args(raw_args: str, call_id: str, name: str) -> tuple[dict[str, Any] | None, str]:
  """Parses JSON arguments strictly (rejecting NaN/Infinity); returns `(dict|None, canonical_json)`."""
  def reject(constant: str) -> None:
    raise ValueError(f"{constant} is not valid JSON")

  try:
    parsed = json.loads(raw_args or "{}", parse_constant=reject)
    if not isinstance(parsed, dict):
      raise ValueError("arguments must be a JSON object")
    canonical = (
        json.dumps(parsed, ensure_ascii=False)
        .encode("utf-8", "replace")
        .decode("utf-8")
    )
    return parsed, canonical
  except ValueError:
    return None, "{}"


def _extra_fields(part: Any, known: set[str]) -> dict[str, Any]:
  fields = getattr(part, "model_extra", None) or {}
  return {k: v for k, v in fields.items() if k not in known and v is not None}


def _merge_thinking_blocks(
    blocks: list[dict[str, Any]], new: list[Any]
) -> list[dict[str, Any]]:
  out = [dict(b) for b in blocks]
  for blk in new:
    if not isinstance(blk, dict):
      continue
    last = out[-1] if out else None
    if (
        last is None
        or last.get("signature")
        or last.get("data")
        or blk.get("data")
        or last.get("type") != blk.get("type")
    ):
      out.append(dict(blk))
      continue
    last["thinking"] = (last.get("thinking") or "") + (blk.get("thinking") or "")
    if blk.get("signature"):
      last["signature"] = blk["signature"]
  return out


def _merged(old: Any, new: Any, key: str = "") -> Any:
  if key == "thinking_blocks" and isinstance(new, list):
    return _merge_thinking_blocks(old if isinstance(old, list) else [], new)
  if isinstance(old, dict) and isinstance(new, dict):
    return {**old, **{k: _merged(old.get(k), v, k) for k, v in new.items()}}
  if isinstance(old, list) and isinstance(new, list):
    return old + new
  return new


def _is_signed_thinking(block: Any) -> bool:
  return isinstance(block, dict) and bool(
      block.get("signature") or block.get("data")
  )


def _filter_openai_thinking(msg: dict[str, Any]) -> dict[str, Any]:
  if isinstance(msg.get("thinking_blocks"), list):
    msg["thinking_blocks"] = [
        b for b in msg["thinking_blocks"] if _is_signed_thinking(b)
    ]
  psf = msg.get("provider_specific_fields")
  if isinstance(psf, dict) and isinstance(psf.get("thinking_blocks"), list):
    msg["provider_specific_fields"] = {
        **psf,
        "thinking_blocks": [
            b for b in psf["thinking_blocks"] if _is_signed_thinking(b)
        ],
    }
  return msg


def _stream_error(error: Any) -> Exception:
  def field(name: str) -> Any:
    return error.get(name) if isinstance(error, dict) else getattr(error, name, None)

  msg = str(field("message") or "")
  named = {field("type"), field("code")} & BAD_REQUEST_CODES
  if named or CONTEXT_FULL_RE.search(msg):
    return StreamBadRequestError(msg)
  return StreamCutError(f"stream error: {msg}")


class _OpenAIReplyBuilder:
  """Accumulates streamed OpenAI Chat Completions deltas, preserving signatures."""

  def __init__(self) -> None:
    self.text = ""
    self.reasoning = ""
    self.calls: dict[int, dict[str, Any]] = {}
    self.usage: Any = None
    self.finish: str | None = None
    self.extra: dict[str, Any] = {}
    self._by_index: dict[Any, int] = {}
    self._by_id: dict[str, int] = {}
    self._last: int | None = None

  def add_call(self, part: Any) -> None:
    index = getattr(part, "index", None)
    call_id = getattr(part, "id", None) or ""
    fn = getattr(part, "function", None)
    name = (getattr(fn, "name", None) or "") if fn else ""
    key = self._by_index.get(index) if index is not None else None
    if key is not None and call_id and self.calls[key]["id"] not in ("", call_id):
      key = None
    if (
        key is not None
        and not call_id
        and name
        and self._is_new_call(self.calls[key], name)
    ):
      key = None
    if key is None and call_id:
      key = self._by_id.get(call_id)
    if (
        key is None
        and index is None
        and not call_id
        and self._last is not None
        and not (name and self._is_new_call(self.calls[self._last], name))
    ):
      key = self._last
    if key is None:
      key = len(self.calls)
      self.calls[key] = {
          "id": "",
          "name": "",
          "arguments": "",
          "extra": {},
          "function_extra": {},
      }
    if index is not None:
      self._by_index[index] = key
    if call_id:
      self._by_id[call_id] = key
    call = self.calls[key]
    call["id"] = call["id"] or call_id
    call["name"] = call["name"] or name
    call["arguments"] += (getattr(fn, "arguments", None) or "") if fn else ""
    call["extra"] = _merged(call["extra"], _extra_fields(part, CALL_FIELDS))
    if fn:
      call["function_extra"] = _merged(
          call["function_extra"], _extra_fields(fn, FUNCTION_FIELDS)
      )
    self._last = key

  @staticmethod
  def _is_new_call(call: dict[str, Any], name: str) -> bool:
    if not call["name"]:
      return False
    if name != call["name"]:
      return True
    try:
      return isinstance(json.loads(call["arguments"]), dict)
    except ValueError:
      return False


class LLMClient:
  """Unified resilient LLM client dispatching to Anthropic Messages or OpenAI."""

  def __init__(
      self,
      config: HarnessConfig,
      *,
      anthropic_client: Any = None,
      openai_client: Any = None,
  ):
    self.config = config
    self.output_ceiling = config.max_output_tokens
    self.context_window: int | None = None
    self.last_prompt_tokens = 0
    self.max_output = self.output_ceiling
    self.token_limit_param = "max_completion_tokens"
    self.openai_effort = (
        {"reasoning_effort": config.openai_effort} if config.openai_effort else {}
    )
    self.responses_mode = config.use_responses_api
    self._last_tools: list[dict[str, Any]] = []

    if anthropic_client is not None:
      self._anthropic = anthropic_client
    elif config.provider == "anthropic":
      self._anthropic = anthropic.AsyncAnthropic(
          base_url=config.anthropic_base_url,
          api_key=config.anthropic_api_key,
          timeout=config.request_timeout_sec,
          max_retries=0,
      )
    else:
      self._anthropic = None

    if openai_client is not None:
      self._openai = openai_client
    elif config.provider == "openai":
      self._openai = openai.AsyncOpenAI(
          base_url=config.openai_base_url,
          api_key=config.openai_api_key,
          timeout=config.request_timeout_sec,
          max_retries=0,
      )
    else:
      self._openai = None

  def compact_threshold(self) -> int:
    """Computes token threshold at which proactive compaction runs."""
    if not self.context_window:
      return self.config.compact_at_tokens
    room = min(self.output_ceiling, self.context_window // 2)
    return max(
        self.context_window // 4,
        min(
            self.config.compact_at_tokens,
            self.context_window - room - CONTEXT_MARGIN,
        ),
    )

  def _room(self) -> int | None:
    if not self.context_window:
      return None
    return self.context_window - self.last_prompt_tokens - CONTEXT_MARGIN

  def output_limit(self) -> int:
    room = self._room()
    if room is None:
      return self.output_ceiling
    return max(MIN_OUTPUT, min(self.output_ceiling, room))

  async def summarize(
      self,
      system_prompt: str,
      messages: list[dict[str, Any]],
      session: taskbridge.Session,
      tools: list[dict[str, Any]] | None = None,
  ) -> str:
    """Runs a tool-disabled compaction summarization call."""
    active_tools = tools if tools is not None else self._last_tools
    try:
      reply = await self.complete(
          system_prompt=system_prompt,
          messages=messages,
          tools=active_tools,
          session=session,
          tool_choice="none",
          reserve_sec=float(self.config.finish_margin_sec),
          allow_compaction=False,
      )
      if reply.text.strip() or not active_tools:
        return reply.text
    except (taskbridge.Cancelled, asyncio.CancelledError, OutOfTimeError):
      raise
    except Exception:  # pylint: disable=broad-exception-caught
      if not active_tools:
        raise
    reply_retry = await self.complete(
        system_prompt=system_prompt,
        messages=messages,
        tools=[],
        session=session,
        tool_choice="auto",
        reserve_sec=float(self.config.finish_margin_sec),
        allow_compaction=False,
    )
    return reply_retry.text

  async def complete(
      self,
      *,
      system_prompt: str,
      messages: list[dict[str, Any]],
      tools: list[dict[str, Any]],
      session: taskbridge.Session,
      tool_choice: str = "auto",
      reserve_sec: float | None = None,
      head: str | None = None,
      allow_compaction: bool = True,
  ) -> ModelReply:
    """Streams one model completion with retries, parameter remedy, and compaction."""
    from .context import compact_messages, trim_unread_tool_outputs  # lazy avoid cycle

    self._last_tools = tools
    reserve = float(self.config.finish_margin_sec) if reserve_sec is None else reserve_sec
    rate_waits = iter(RATE_LIMIT_WAITS)
    other_waits = iter(RETRY_WAITS)

    while True:
      status_code: int | None = None
      try:
        if self.config.provider == "anthropic":
          reply = await self._stream_anthropic(
              system_prompt, messages, tools, tool_choice, reserve, session, head
          )
        else:
          reply = await self._stream_openai(
              system_prompt, messages, tools, tool_choice, reserve, session, head
          )
        if reply.finish_reason is None:
          raise StreamCutError("stream ended without a finish reason")
        self.last_prompt_tokens = reply.input_tokens or self.last_prompt_tokens
        await session.usage(
            self.config.model_name,
            input_tokens=reply.input_tokens,
            output_tokens=reply.output_tokens,
            cache_read_tokens=reply.cache_read_tokens,
        )
        return reply

      except (
          anthropic.APIStatusError,
          openai.APIStatusError,
          StreamBadRequestError,
      ) as exc:
        status = getattr(exc, "status_code", 400)
        status_code = status
        err_text = str(exc)
        if status == 400:
          if CONTEXT_FULL_RE.search(err_text) and allow_compaction:
            handled = await self._handle_context_full(
                err_text,
                messages,
                system_prompt,
                session,
                compact_messages,
                trim_unread_tool_outputs,
            )
            if handled:
              continue
          if self._remedy_params(err_text):
            continue
        if not (status in (408, 409, 429) or status >= 500):
          raise
        failure: Exception = exc

      except (
          anthropic.APIError,
          openai.APIError,
          StreamCutError,
      ) as exc:
        status_code = getattr(exc, "status_code", None)
        failure = exc

      if NON_RETRYABLE_ERROR_RE.search(str(failure)):
        await session.log(
            f"non-retryable model error ({str(failure)[:250]}); aborting retries"
        )
        raise failure

      is_rate_limit = status_code in (429, 503, 529) or bool(
          RATE_LIMIT_TEXT_RE.search(str(failure))
      )
      wait = next(rate_waits if is_rate_limit else other_waits, None)
      if wait is None:
        raise failure
      sleep_sec = round(wait * random.uniform(0.85, 1.15), 2)
      left = session.time_left()
      if left is not None and left - sleep_sec < reserve:
        await session.log(
            f"model call failed ({str(failure)[:250]}); no time to wait {sleep_sec:.1f}s"
        )
        raise OutOfTimeError(str(failure)[:250]) from failure
      await session.log(
          f"model call failed ({str(failure)[:250]}); retrying in {sleep_sec:.1f}s"
      )
      await asyncio.sleep(sleep_sec)

  async def _handle_context_full(
      self,
      error: str,
      messages: list[dict[str, Any]],
      system_prompt: str,
      session: taskbridge.Session,
      compact_fn: Any,
      trim_unread_fn: Any,
  ) -> bool:
    sent = self.max_output
    measured = self._learn_context(error)
    if measured and (self._room() or 0) >= MIN_OUTPUT and self.output_limit() < sent:
      return True
    changed, _ = await compact_fn(
        messages,
        self,
        system_prompt,
        session,
        self.config,
        self.last_prompt_tokens,
        force=True,
    )
    if changed:
      return True
    if not measured and self.output_limit() < sent:
      return True
    return bool(trim_unread_fn(messages))

  def _learn_context(self, error: str) -> bool:
    w_match = WINDOW_RE.search(error)
    p_match = PROMPT_RE.search(error)
    if w_match:
      self.context_window = int(next(g for g in w_match.groups() if g))
    if p_match:
      self.last_prompt_tokens = int(next(g for g in p_match.groups() if g))
    return bool(p_match and self.context_window)

  def _remedy_params(self, error: str) -> bool:
    if self.config.provider == "openai" and not self.responses_mode:
      if RESPONSES_ONLY_RE.search(error):
        self.responses_mode = True
        return True
    if (
        self.token_limit_param == "max_completion_tokens"
        and "max_completion_tokens" in error
        and UNSUPPORTED_RE.search(error)
    ):
      self.token_limit_param = "max_tokens"
      return True
    if self.openai_effort and re.search(r"reasoning[._]effort", error):
      self.openai_effort = {}
      return True
    if not UNSUPPORTED_RE.search(error):
      limit = re.search(r"(\d+)\s*\(exclusive\)", error)
      stated = re.search(
          r"at most (\d+)|(\d+), which is the maximum|maximum (?:allowed )?"
          r"(?:number of )?(?:output|completion) tokens (?:is |of )?(\d+)",
          error,
          re.I,
      )
      new_val: int | None = None
      if limit:
        new_val = int(limit.group(1)) - 1
      elif stated:
        new_val = int(next(g for g in stated.groups() if g))
      elif re.search(
          r"max_?(completion_)?tokens|maxOutputTokens|output tokens", error, re.I
      ):
        new_val = self.max_output // 2
      if new_val is not None and MIN_OUTPUT <= new_val < self.max_output:
        self.output_ceiling = new_val
        return True
    return False

  # ------------------------------------------------------------------
  # Anthropic Messages Backend
  # ------------------------------------------------------------------
  async def _stream_anthropic(
      self,
      system_prompt: str,
      messages: list[dict[str, Any]],
      tools: list[dict[str, Any]],
      tool_choice: str,
      reserve: float,
      session: taskbridge.Session,
      head: str | None,
  ) -> ModelReply:
    self.max_output = self.output_limit()
    anth_system = [{
        "type": "text",
        "text": system_prompt,
        "cache_control": {"type": "ephemeral"},
    }]
    anth_tools = self._to_anthropic_tools(tools)
    anth_messages = self._to_anthropic_messages(messages)

    kwargs: dict[str, Any] = {
        "model": self.config.model_name,
        "max_tokens": self.max_output,
        "system": anth_system,
        "messages": anth_messages,
    }
    if anth_tools:
      kwargs["tools"] = anth_tools
      kwargs["tool_choice"] = (
          {"type": "none"} if tool_choice == "none" else {"type": "auto"}
      )
    # Never send temperature/top_p/top_k/budget_tokens or forced tool_choice to Claude.
    if self.config.reasoning_effort_override:
      kwargs["output_config"] = {"effort": self.config.reasoning_effort_override}

    partial_text: list[str] = []

    async def read() -> ModelReply:
      async with self._anthropic.messages.stream(**kwargs) as stream:
        async for event in stream:
          etype = getattr(event, "type", "")
          if etype == "content_block_delta":
            delta = getattr(event, "delta", None)
            if getattr(delta, "type", "") == "text_delta":
              partial_text.append(getattr(delta, "text", "") or "")
        final_msg = await stream.get_final_message()
      return self._parse_anthropic_message(final_msg)

    left = session.time_left()
    timeout = None if left is None else max(0.1, left - reserve)
    try:
      return await asyncio.wait_for(read(), timeout)
    except (asyncio.TimeoutError, asyncio.CancelledError) as exc:
      if head is not None and partial_text:
        session.final_message = (
            (head + "".join(partial_text)).strip() or session.final_message
        )
      if isinstance(exc, asyncio.CancelledError):
        raise
      raise CutOffError() from None

  def _to_anthropic_tools(self, tools: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if not tools:
      return []
    out = [
        {
            "name": t["name"],
            "description": t.get("description") or t["name"],
            "input_schema": t.get("parameters") or {"type": "object", "properties": {}},
        }
        for t in tools
    ]
    out[-1] = {**out[-1], "cache_control": {"type": "ephemeral"}}
    return out

  def _to_anthropic_messages(
      self, messages: list[dict[str, Any]]
  ) -> list[dict[str, Any]]:
    """Converts canonical turns into Anthropic alternating user/assistant messages.

    Places up to 2 message-level `cache_control` breakpoints (on the previous
    and newest user/tool-result messages) so total breakpoints <= 4 including
    `system` and `tools[-1]`.
    """
    raw_anth: list[dict[str, Any]] = []

    def push_user(blocks: list[dict[str, Any]]) -> None:
      if raw_anth and raw_anth[-1]["role"] == "user":
        raw_anth[-1]["content"].extend(blocks)
      else:
        raw_anth.append({"role": "user", "content": list(blocks)})

    for msg in messages:
      role = msg.get("role")
      if role == "user":
        blocks: list[dict[str, Any]] = []
        text = str(msg.get("content") or "")
        if text:
          blocks.append({"type": "text", "text": text})
        for img in msg.get("images") or []:
          blocks.append({
              "type": "image",
              "source": {
                  "type": "base64",
                  "media_type": img["mime_type"],
                  "data": img["base64"],
              },
          })
        if not blocks:
          blocks.append({"type": "text", "text": "(empty)"})
        push_user(blocks)
      elif role == "assistant":
        blocks = self._build_anthropic_assistant_blocks(msg)
        if blocks:
          raw_anth.append({"role": "assistant", "content": blocks})
      elif role == "tool_results":
        tr_blocks: list[dict[str, Any]] = []
        for item in msg.get("results", []):
          content_blocks: list[dict[str, Any]] = [
              {"type": "text", "text": str(item.get("content") or "(empty)")}
          ]
          for img in item.get("images") or []:
            content_blocks.append({
                "type": "image",
                "source": {
                    "type": "base64",
                    "media_type": img["mime_type"],
                    "data": img["base64"],
                },
            })
          tr_blocks.append({
              "type": "tool_result",
              "tool_use_id": item["tool_call_id"],
              "content": content_blocks,
          })
        if tr_blocks:
          push_user(tr_blocks)

    user_indices = [i for i, m in enumerate(raw_anth) if m["role"] == "user"]
    mark_indices = []
    if len(user_indices) >= 2:
      mark_indices.append(user_indices[-2])
    if user_indices:
      mark_indices.append(user_indices[-1])
    for idx in mark_indices:
      content = raw_anth[idx]["content"]
      if content:
        content[-1] = {**content[-1], "cache_control": {"type": "ephemeral"}}
    return raw_anth

  def _build_anthropic_assistant_blocks(
      self, msg: dict[str, Any]
  ) -> list[dict[str, Any]]:
    raw_blocks = msg.get("anthropic_blocks")
    if isinstance(raw_blocks, list) and raw_blocks:
      kept: list[dict[str, Any]] = []
      for blk in raw_blocks:
        if not isinstance(blk, dict):
          continue
        btype = blk.get("type")
        if btype == "thinking" and not blk.get("signature"):
          continue
        if btype == "redacted_thinking" and not blk.get("data"):
          continue
        kept.append(dict(blk))
      if kept:
        return kept

    out: list[dict[str, Any]] = []
    text = str(msg.get("text") or "")
    if text:
      out.append({"type": "text", "text": text})
    for call in msg.get("tool_calls") or []:
      args = call.get("arguments")
      out.append({
          "type": "tool_use",
          "id": call["id"],
          "name": call["name"],
          "input": args if isinstance(args, dict) else {},
      })
    return out

  def _parse_anthropic_message(self, final_msg: Any) -> ModelReply:
    blocks: list[dict[str, Any]] = []
    text_parts: list[str] = []
    tool_calls: list[dict[str, Any]] = []

    for blk in getattr(final_msg, "content", None) or []:
      raw = (
          blk.model_dump(exclude_none=True)
          if hasattr(blk, "model_dump")
          else dict(blk)
      )
      btype = raw.get("type")
      if btype == "thinking":
        if raw.get("signature"):
          blocks.append(raw)
      elif btype == "redacted_thinking":
        if raw.get("data"):
          blocks.append(raw)
      elif btype == "text":
        t = str(raw.get("text") or "")
        text_parts.append(t)
        blocks.append({"type": "text", "text": t})
      elif btype == "tool_use":
        inp = raw.get("input")
        args_dict = inp if isinstance(inp, dict) else {}
        canonical = json.dumps(args_dict, ensure_ascii=False)
        tool_calls.append({
            "id": str(raw.get("id") or ""),
            "name": str(raw.get("name") or ""),
            "arguments": args_dict,
            "raw_arguments": canonical,
            "extra": {},
            "function_extra": {},
        })
        blocks.append({
            "type": "tool_use",
            "id": str(raw.get("id") or ""),
            "name": str(raw.get("name") or ""),
            "input": args_dict,
        })

    usage = getattr(final_msg, "usage", None)
    raw_in = int(getattr(usage, "input_tokens", 0) or 0)
    cache_read = int(getattr(usage, "cache_read_input_tokens", 0) or 0)
    cache_write = int(getattr(usage, "cache_creation_input_tokens", 0) or 0)
    out_toks = int(getattr(usage, "output_tokens", 0) or 0)
    stop_reason = getattr(final_msg, "stop_reason", None)
    if stop_reason == "max_tokens":
      finish = "length"
    elif stop_reason is not None:
      finish = str(stop_reason)
    else:
      finish = None

    return ModelReply(
        text="".join(text_parts),
        tool_calls=tool_calls,
        finish_reason=finish,
        input_tokens=raw_in + cache_read + cache_write,
        output_tokens=out_toks,
        cache_read_tokens=cache_read,
        cache_write_tokens=cache_write,
        anthropic_blocks=blocks,
    )

  # ------------------------------------------------------------------
  # OpenAI Chat Completions & Responses API Backend
  # ------------------------------------------------------------------
  async def _stream_openai(
      self,
      system_prompt: str,
      messages: list[dict[str, Any]],
      tools: list[dict[str, Any]],
      tool_choice: str,
      reserve: float,
      session: taskbridge.Session,
      head: str | None,
  ) -> ModelReply:
    self.max_output = self.output_limit()
    oai_messages = self._to_openai_messages(system_prompt, messages)
    if "claude" in self.config.model_name.lower():
      oai_messages = self._mark_openai_claude_cache(oai_messages)
    oai_tools = [
        {
            "type": "function",
            "function": {
                "name": t["name"],
                "description": (t.get("description") or t["name"])[:1024],
                "parameters": t.get("parameters")
                or {"type": "object", "properties": {}},
            },
        }
        for t in tools
    ]

    builder = _OpenAIReplyBuilder()

    async def read() -> None:
      if self.responses_mode:
        await self._read_responses_stream(
            builder, oai_messages, oai_tools, tool_choice
        )
        return
      kwargs: dict[str, Any] = {
          "model": self.config.model_name,
          "messages": oai_messages,
          "stream": True,
          "stream_options": {"include_usage": True},
          **self.openai_effort,
          self.token_limit_param: self.max_output,
      }
      if oai_tools:
        kwargs["tools"] = oai_tools
        kwargs["tool_choice"] = tool_choice
      stream = await self._openai.chat.completions.create(**kwargs)
      async for chunk in stream:
        builder.usage = chunk.usage or builder.usage
        if not chunk.choices:
          continue
        delta = chunk.choices[0].delta
        builder.finish = chunk.choices[0].finish_reason or builder.finish
        builder.text += delta.content or ""
        builder.reasoning += (
            getattr(delta, "reasoning_content", None)
            or getattr(delta, "reasoning", None)
            or ""
        )
        builder.extra = _merged(
            builder.extra, _extra_fields(delta, DELTA_FIELDS)
        )
        for part in delta.tool_calls or []:
          builder.add_call(part)

    left = session.time_left()
    timeout = None if left is None else max(0.1, left - reserve)
    try:
      await asyncio.wait_for(read(), timeout)
    except (asyncio.TimeoutError, asyncio.CancelledError) as exc:
      if head is not None:
        session.final_message = (
            strip_think_tags(head + builder.text) or session.final_message
        )
      if isinstance(exc, asyncio.CancelledError):
        raise
      raise CutOffError() from None
    except openai.APIError as exc:
      said = {
          "message": getattr(exc, "message", None) or str(exc),
          "type": getattr(exc, "type", None),
          "code": getattr(exc, "code", None),
      }
      if isinstance(exc, openai.APIStatusError) or isinstance(
          _stream_error(said), StreamCutError
      ):
        raise
      raise StreamBadRequestError(said["message"]) from exc

    parsed_calls: list[dict[str, Any]] = []
    for idx, call in builder.calls.items():
      cid = call["id"] or f"call_{idx}_{len(messages)}"
      cname = call["name"].split("<|")[0].strip()
      parsed_dict, canonical = _parse_json_args(call["arguments"], cid, cname)
      parsed_calls.append({
          "id": cid,
          "name": cname,
          "arguments": (
              parsed_dict
              if parsed_dict is not None
              else {"__invalid_json__": call["arguments"]}
          ),
          "raw_arguments": canonical,
          "extra": call["extra"],
          "function_extra": call["function_extra"],
      })

    extra_out = dict(builder.extra)
    _filter_openai_thinking(extra_out)
    usage = builder.usage
    details = getattr(usage, "prompt_tokens_details", None) if usage else None
    in_tok = int(getattr(usage, "prompt_tokens", 0) or 0) if usage else 0
    out_tok = int(getattr(usage, "completion_tokens", 0) or 0) if usage else 0
    cached = int(getattr(details, "cached_tokens", 0) or 0) if details else 0

    return ModelReply(
        text=strip_think_tags(builder.text),
        tool_calls=parsed_calls,
        finish_reason=builder.finish,
        input_tokens=in_tok,
        output_tokens=out_tok,
        cache_read_tokens=cached,
        openai_extra=extra_out,
        reasoning=builder.reasoning,
    )

  async def _read_responses_stream(
      self,
      builder: _OpenAIReplyBuilder,
      oai_messages: list[dict[str, Any]],
      oai_tools: list[dict[str, Any]],
      tool_choice: str,
  ) -> None:
    effort = self.openai_effort.get("reasoning_effort")
    resp_input = self._to_responses_input(oai_messages)
    kwargs: dict[str, Any] = {
        "model": self.config.model_name,
        "input": resp_input,
        "stream": True,
        "store": False,
        "include": ["reasoning.encrypted_content"],
        "max_output_tokens": self.max_output,
    }
    if oai_tools:
      kwargs["tools"] = [
          {"type": "function", **t["function"], "strict": False}
          for t in oai_tools
      ]
      kwargs["tool_choice"] = tool_choice
    if effort:
      kwargs["reasoning"] = {"effort": effort}

    stream = await self._openai.responses.create(**kwargs)
    async for event in stream:
      kind = getattr(event, "type", "")
      if kind == "response.output_text.delta":
        builder.text += getattr(event, "delta", "") or ""
      elif kind in ("error", "response.failed"):
        err_obj = getattr(getattr(event, "response", None), "error", None) or event
        raise _stream_error(err_obj)
      elif kind in ("response.completed", "response.incomplete"):
        done = event.response
        items = [i.model_dump(exclude_none=True) for i in done.output or []]
        builder.extra = {"output_items": items}
        builder.text = "".join(
            part.get("text", "")
            for item in items
            if item.get("type") == "message"
            for part in item.get("content") or []
            if part.get("type") == "output_text"
        )
        for item in items:
          if item.get("type") == "function_call":
            builder.calls[len(builder.calls)] = {
                "id": item.get("call_id") or "",
                "name": item.get("name") or "",
                "arguments": item.get("arguments") or "",
                "extra": {},
                "function_extra": {},
            }
        u = done.usage
        if u is not None:
          d = getattr(u, "input_tokens_details", None)
          builder.usage = types.SimpleNamespace(
              prompt_tokens=u.input_tokens or 0,
              completion_tokens=u.output_tokens or 0,
              prompt_tokens_details=types.SimpleNamespace(
                  cached_tokens=getattr(d, "cached_tokens", 0) or 0
              ),
          )
        reason = getattr(done.incomplete_details, "reason", None)
        if kind == "response.completed":
          builder.finish = "tool_calls" if builder.calls else "stop"
        else:
          builder.finish = reason if reason == "content_filter" else "length"

  def _to_openai_messages(
      self, system_prompt: str, messages: list[dict[str, Any]]
  ) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = [{"role": "system", "content": system_prompt}]

    def _to_parts(content: str | list[dict[str, Any]]) -> list[dict[str, Any]]:
      if isinstance(content, list):
        return list(content)
      return [{"type": "text", "text": content}] if content else []

    def push_user(content: str | list[dict[str, Any]]) -> None:
      if out and out[-1].get("role") == "user":
        prev = out[-1]["content"]
        if isinstance(prev, str) and isinstance(content, str):
          merged = "\n\n".join(p for p in (prev, content) if p)
          out[-1] = {"role": "user", "content": merged}
        else:
          parts = _to_parts(prev) + _to_parts(content)
          out[-1] = {"role": "user", "content": parts or ""}
      else:
        out.append({"role": "user", "content": content})

    for msg in messages:
      role = msg.get("role")
      if role == "user":
        imgs = msg.get("images") or []
        text = str(msg.get("content") or "")
        if not imgs:
          push_user(text)
        else:
          parts: list[dict[str, Any]] = []
          if text:
            parts.append({"type": "text", "text": text})
          for img in imgs:
            parts.append({
                "type": "image_url",
                "image_url": {
                    "url": f"data:{img['mime_type']};base64,{img['base64']}"
                },
            })
          push_user(parts)
      elif role == "assistant":
        extra = dict(msg.get("openai_extra") or {})
        turn: dict[str, Any] = {
            **extra,
            "role": "assistant",
            "content": msg.get("text") or None,
        }
        calls = msg.get("tool_calls") or []
        if calls:
          turn["tool_calls"] = [
              {
                  **c.get("extra", {}),
                  "id": c["id"],
                  "type": "function",
                  "function": {
                      **c.get("function_extra", {}),
                      "name": c["name"],
                      "arguments": c.get("raw_arguments") or "{}",
                  },
              }
              for c in calls
          ]
        if msg.get("reasoning"):
          turn["reasoning_content"] = msg["reasoning"]
        out.append(_filter_openai_thinking(turn))
      elif role == "tool_results":
        attached_imgs: list[dict[str, str]] = []
        for item in msg.get("results", []):
          out.append({
              "role": "tool",
              "tool_call_id": item["tool_call_id"],
              "content": str(item.get("content") or ""),
          })
          attached_imgs.extend(item.get("images") or [])
        if attached_imgs:
          img_parts: list[dict[str, Any]] = [{
              "type": "text",
              "text": "Visual image(s) produced by the tool call(s) above:",
          }]
          for img in attached_imgs:
            img_parts.append({
                "type": "image_url",
                "image_url": {
                    "url": f"data:{img['mime_type']};base64,{img['base64']}"
                },
            })
          push_user(img_parts)
    return out

  @staticmethod
  def _mark_openai_claude_cache(
      messages: list[dict[str, Any]]
  ) -> list[dict[str, Any]]:
    out = list(messages)
    for idx in {0, len(out) - 1}:
      m = out[idx]
      content = m.get("content")
      if isinstance(content, str) and content:
        out[idx] = {
            **m,
            "content": [{
                "type": "text",
                "text": content,
                "cache_control": {"type": "ephemeral"},
            }],
        }
      elif isinstance(content, list) and content:
        copied = list(content)
        copied[-1] = {**copied[-1], "cache_control": {"type": "ephemeral"}}
        out[idx] = {**m, "content": copied}
      else:
        out[idx] = {**m, "cache_control": {"type": "ephemeral"}}
    return out

  @staticmethod
  def _to_responses_input(messages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    for m in messages:
      if m["role"] == "tool":
        items.append({
            "type": "function_call_output",
            "call_id": m["tool_call_id"],
            "output": m["content"],
        })
      elif m["role"] != "assistant":
        content = m["content"]
        if isinstance(content, list):
          resp_parts: list[dict[str, Any]] = []
          for part in content:
            if not isinstance(part, dict):
              continue
            ptype = part.get("type")
            if ptype == "text":
              resp_parts.append({
                  "type": "input_text",
                  "text": str(part.get("text") or ""),
              })
            elif ptype == "image_url":
              img_obj = part.get("image_url")
              url = (
                  img_obj.get("url", "")
                  if isinstance(img_obj, dict)
                  else str(img_obj or "")
              )
              resp_parts.append({"type": "input_image", "image_url": url})
            else:
              resp_parts.append(part)
          content = resp_parts
        items.append({"role": m["role"], "content": content})
      elif "output_items" in m:
        calls = iter(m.get("tool_calls") or [])
        for item in m["output_items"]:
          call = next(calls, None) if item.get("type") == "function_call" else None
          if call:
            item = {
                **item,
                "call_id": call["id"],
                "name": call["function"]["name"],
                "arguments": call["function"]["arguments"],
            }
          items.append(item)
      else:
        if m.get("content"):
          items.append({"role": "assistant", "content": m["content"]})
        items.extend(
            {
                "type": "function_call",
                "call_id": c["id"],
                "name": c["function"]["name"],
                "arguments": c["function"]["arguments"],
            }
            for c in (m.get("tool_calls") or [])
        )
    return items
