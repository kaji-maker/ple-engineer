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

"""Worker + Adaptive Fresh-Context Verifier orchestration loop."""

from __future__ import annotations

import json
import re
from typing import Any

import taskbridge

from .config import HarnessConfig
from .context import compact_messages, estimate_tokens
from .llm import CutOffError, LLMClient, ModelReply, OutOfTimeError
from .mcp import MCPManager
from .prompts import (
    FIX_ROUND_TEMPLATE,
    VERIFIER_FOLLOWUP_USER_TEMPLATE,
    VERIFIER_SYSTEM_TEMPLATE,
    VERIFIER_USER_TEMPLATE,
    VERIFIER_WRAP_UP_PROMPT,
    WORKER_SYSTEM_TEMPLATE,
    WRAP_UP_PROMPT,
)
from .tools import ToolExecutor

MAX_CONTINUATION_NUDGES = 3
VERIFY_RESERVE_SEC = 300


def is_verifier_pass(verdict: str) -> bool:
  """Returns True when the Verifier explicitly reports PASS with no defects."""
  stripped = (verdict or "").strip()
  if not stripped:
    return True
  non_quoted_lines = [
      ln for ln in stripped.splitlines() if not ln.lstrip().startswith(">")
  ]
  cleaned = "\n".join(non_quoted_lines).strip()
  if not cleaned:
    return False
  verdicts = re.findall(
      r"^\s*(?:[*_#`\-\s])*VERDICT\s*:\s*(PASS|FAIL)\b",
      cleaned,
      re.I | re.M,
  )
  if verdicts:
    upper = [v.upper() for v in verdicts]
    if "FAIL" in upper:
      return False
    return upper[-1] == "PASS"
  first_non_empty = next(
      (ln for ln in non_quoted_lines if ln.strip()), ""
  )
  first_line = first_non_empty.strip("*_` .:\t").upper()
  return first_line in ("PASS", "VERDICT: PASS", "VERDICT PASS")


def _batch_signature(tool_calls: list[dict[str, Any]]) -> tuple[tuple[str, str], ...]:
  """Returns canonical `(name, sorted_args_json)` signature for a tool-call batch."""
  return tuple(
      (
          str(c.get("name") or ""),
          json.dumps(c.get("arguments") or {}, sort_keys=True, default=str),
      )
      for c in tool_calls
  )


def _outputs_all_failed(outputs: list[Any]) -> bool:
  """Returns True when every tool output in a non-empty batch indicates failure."""
  if not outputs:
    return False
  for out in outputs:
    text = str(getattr(out, "text", "") or "")
    if not (
        text.lstrip().lower().startswith("error:")
        or re.match(r"^\s*exit code\s+[1-9]\d*\b", text, re.I)
    ):
      return False
  return True


async def run_agent_loop(
    session: taskbridge.Session,
    llm: LLMClient,
    executor: ToolExecutor,
    system_prompt: str,
    messages: list[dict[str, Any]],
    *,
    read_only: bool,
    reserve_sec: float,
    record_final: bool,
    max_turns: int | None = None,
    wrap_up_prompt: str = WRAP_UP_PROMPT,
) -> tuple[str, int]:
  """Runs a tool-calling agent loop until answer, turn cap, or reserve."""
  schemas = executor.schemas(read_only=read_only)
  nudges = 0
  head = ""
  tool_calls_count = 0
  turns = 0
  prompt_tokens = estimate_tokens(messages, system_prompt)
  last_sig: tuple[tuple[str, str], ...] | None = None
  repeat_streak = 0
  error_streak = 0
  compact_cooldown = 0

  while True:
    compact_cooldown = max(0, compact_cooldown - 1)
    left = session.time_left()
    if (left is not None and left < reserve_sec) or (
        max_turns is not None and turns >= max_turns
    ):
      summary = await _wrap_up(
          session,
          llm,
          system_prompt,
          messages,
          schemas,
          head,
          record_final,
          wrap_up_prompt=wrap_up_prompt,
      )
      return summary, tool_calls_count

    if prompt_tokens > llm.compact_threshold() and compact_cooldown == 0:
      changed, new_est = await compact_messages(
          messages,
          llm,
          system_prompt,
          session,
          llm.config,
          prompt_tokens,
          force=False,
          tools=schemas,
      )
      if changed and new_est <= int(llm.compact_threshold() * 0.85):
        prompt_tokens = new_est
        compact_cooldown = 3
      else:
        compact_cooldown = 6

    try:
      reply: ModelReply = await llm.complete(
          system_prompt=system_prompt,
          messages=messages,
          tools=schemas,
          session=session,
          reserve_sec=reserve_sec,
          head=head if record_final else None,
      )
    except (CutOffError, OutOfTimeError):
      summary = await _wrap_up(
          session,
          llm,
          system_prompt,
          messages,
          schemas,
          head,
          record_final,
          wrap_up_prompt=wrap_up_prompt,
      )
      return summary, tool_calls_count

    turns += 1
    prompt_tokens = reply.input_tokens or estimate_tokens(messages, system_prompt)

    if reply.text or reply.tool_calls or reply.anthropic_blocks:
      messages.append(reply.to_message())

    combined_text = (head + reply.text).strip()
    if record_final and combined_text:
      session.final_message = combined_text

    if not reply.tool_calls:
      if reply.text.strip() and reply.finish_reason == "length":
        if nudges < MAX_CONTINUATION_NUDGES:
          nudges += 1
          head = head + reply.text
          messages.append({
              "role": "user",
              "content": (
                  "Your output hit the token limit. Continue immediately where"
                  " you stopped, and place long artifacts in files with write_file."
              ),
          })
          continue
      if combined_text or nudges >= 2:
        fallback = session.final_message if record_final else ""
        return combined_text or fallback, tool_calls_count
      nudges += 1
      messages.append({
          "role": "user",
          "content": (
              "Continue solving the task; when complete, reply without tool calls"
              " summarizing your deliverables and verified results."
          ),
      })
      continue

    nudges = 0
    head = ""
    tool_calls_count += len(reply.tool_calls)
    outputs = await executor.execute_batch(reply.tool_calls, read_only=read_only)

    sig = _batch_signature(reply.tool_calls)
    repeat_streak = repeat_streak + 1 if sig == last_sig else 1
    last_sig = sig
    error_streak = error_streak + 1 if _outputs_all_failed(outputs) else 0

    left_now = session.time_left()
    time_tag = (
        f"\n[{max(0, int(left_now // 60))} minutes remaining]"
        if left_now is not None
        else ""
    )
    results_payload = []
    for idx, (call, out) in enumerate(zip(reply.tool_calls, outputs)):
      text_val = out.text
      if idx == len(outputs) - 1 and time_tag:
        text_val += time_tag
      results_payload.append({
          "tool_call_id": call["id"],
          "name": call["name"],
          "content": text_val,
          "images": out.images,
      })

    if results_payload and max_turns is not None:
      remaining = max_turns - turns
      warn_window = min(15, max(5, max_turns // 5))
      if 0 < remaining <= 5:
        results_payload[-1]["content"] += (
            f"\n[TURN BUDGET CRITICAL: only {remaining} turn(s) remaining —"
            " finalize and verify deliverables on disk now, then reply with"
            " your final summary without tool calls.]"
        )
      elif 0 < remaining <= warn_window:
        results_payload[-1]["content"] += (
            f"\n[{remaining} turn(s) remaining in this phase — converge now,"
            " finalize deliverables on disk, and run your final audit.]"
        )

    if repeat_streak >= 5:
      messages.append({"role": "tool_results", "results": results_payload})
      await session.log(
          f"loop_guard: breaking after {repeat_streak} identical consecutive tool batches"
      )
      summary = await _wrap_up(
          session,
          llm,
          system_prompt,
          messages,
          schemas,
          head,
          record_final,
          wrap_up_prompt=wrap_up_prompt,
      )
      return summary, tool_calls_count

    if results_payload:
      if repeat_streak >= 3:
        results_payload[-1]["content"] += (
            f"\n[LOOP ALERT: You repeated the exact same tool call(s)"
            f" {repeat_streak} times in a row. Stop repeating them—diagnose"
            " the root cause or switch strategy before continuing.]"
        )
      elif error_streak >= 5 and error_streak % 2 == 1:
        results_payload[-1]["content"] += (
            f"\n[STAGNATION ALERT: {error_streak} consecutive turns had"
            " failing commands/tools. Step back, inspect the root cause"
            " analytically, and change approach instead of retrying.]"
        )

    messages.append({"role": "tool_results", "results": results_payload})
    prompt_tokens = max(prompt_tokens, estimate_tokens(messages, system_prompt))


async def _wrap_up(
    session: taskbridge.Session,
    llm: LLMClient,
    system_prompt: str,
    messages: list[dict[str, Any]],
    schemas: list[dict[str, Any]],
    head: str,
    record_final: bool,
    wrap_up_prompt: str = WRAP_UP_PROMPT,
) -> str:
  """Prompts once with tools disabled when nearing deadline or turn cap."""
  left = session.time_left()
  fallback = session.final_message if record_final else ""
  if left is not None and left < 6:
    return (head.strip() or fallback)
  wrap_messages = list(messages) + [{"role": "user", "content": wrap_up_prompt}]
  wrap_reserve = 0.0 if left is None else max(2.0, left - min(180.0, max(10.0, left * 0.5)))
  try:
    reply = await llm.complete(
        system_prompt=system_prompt,
        messages=wrap_messages,
        tools=schemas,
        session=session,
        tool_choice="none",
        reserve_sec=wrap_reserve,
        head=head if record_final else None,
    )
    text = (head + reply.text).strip()
    if not text and schemas:
      left_retry = session.time_left()
      if left_retry is None or left_retry > 10:
        wrap_messages.append({
            "role": "user",
            "content": "Reply now in plain text only without tool calls.",
        })
        retry_reserve = (
            0.0
            if left_retry is None
            else max(2.0, left_retry - min(180.0, max(10.0, left_retry * 0.5)))
        )
        reply_retry = await llm.complete(
            system_prompt=system_prompt,
            messages=wrap_messages,
            tools=[],
            session=session,
            tool_choice="auto",
            reserve_sec=retry_reserve,
            head=head if record_final else None,
        )
        text = (head + reply_retry.text).strip()
    if record_final and text:
      session.final_message = text
      if not messages or messages[-1].get("role") != "assistant":
        messages.append({"role": "assistant", "text": text, "tool_calls": []})
    return text or fallback
  except Exception as exc:  # pylint: disable=broad-exception-caught
    await session.log(f"wrap_up failed: {type(exc).__name__}: {str(exc)[:200]}")
    return (head.strip() or fallback)


async def solve(session: taskbridge.Session) -> str:
  """Main taskbridge entrypoint: Worker + Adaptive Fresh-Context Verifier."""
  config = HarnessConfig.from_env()
  mcp = MCPManager(
      session,
      direct_max_tools=config.direct_mcp_max_tools,
      direct_max_chars=config.direct_mcp_max_chars,
      max_result_chars=config.tool_result_chars,
  )
  mcp_section = await mcp.connect()
  executor = ToolExecutor(
      session,
      mcp,
      max_result_chars=config.tool_result_chars,
      max_concurrent=config.max_concurrent_tools,
      finish_margin_sec=config.finish_margin_sec,
  )
  llm = LLMClient(config)

  total_left = session.time_left()
  finish_margin = (
      float(config.finish_margin_sec)
      if total_left is None
      else min(float(config.finish_margin_sec), max(total_left, 0.0) / 4.0)
  )
  minutes = str(int(total_left // 60)) if total_left is not None else "unlimited"

  worker_system = WORKER_SYSTEM_TEMPLATE.format(
      workdir=session.workdir,
      mcp_section=mcp_section,
      minutes=minutes,
  )
  worker_messages: list[dict[str, Any]] = [
      {"role": "user", "content": session.instruction}
  ]

  try:
    summary, worker_calls = await run_agent_loop(
        session,
        llm,
        executor,
        worker_system,
        worker_messages,
        read_only=False,
        reserve_sec=finish_margin,
        record_final=True,
        max_turns=config.worker_max_turns or None,
    )

    if config.enable_verifier and worker_calls >= config.min_verify_turns:
      verifier_system = VERIFIER_SYSTEM_TEMPLATE.format(
          workdir=session.workdir, mcp_section=mcp_section
      )
      prev_verdict = ""
      for round_idx in range(1, config.max_verify_rounds + 1):
        left = session.time_left()
        if left is not None and left < finish_margin + VERIFY_RESERVE_SEC:
          await session.log(
              f"verifier skipped at round {round_idx}: only {left:.0f}s left"
          )
          break
        await session.log(f"starting independent verifier round {round_idx}")
        if round_idx == 1:
          verifier_prompt = VERIFIER_USER_TEMPLATE.format(
              instruction=session.instruction,
              summary=summary or session.final_message or "(none)",
              workdir=session.workdir,
          )
          verifier_max_turns = config.verifier_max_turns or None
        else:
          verifier_prompt = VERIFIER_FOLLOWUP_USER_TEMPLATE.format(
              instruction=session.instruction,
              prev_round=round_idx - 1,
              prev_verdict=prev_verdict,
              summary=summary or session.final_message or "(none)",
              workdir=session.workdir,
              round_idx=round_idx,
          )
          verifier_max_turns = config.verifier_followup_max_turns or None
        verifier_messages: list[dict[str, Any]] = [{
            "role": "user",
            "content": verifier_prompt,
        }]
        try:
          verdict, _ = await run_agent_loop(
              session,
              llm,
              executor,
              verifier_system,
              verifier_messages,
              read_only=True,
              reserve_sec=finish_margin + 90.0,
              record_final=False,
              max_turns=verifier_max_turns,
              wrap_up_prompt=VERIFIER_WRAP_UP_PROMPT,
          )
        except taskbridge.Cancelled:
          raise
        except Exception as exc:  # pylint: disable=broad-exception-caught
          await session.log(
              f"verifier aborted at round {round_idx}: {type(exc).__name__}:"
              f" {str(exc)[:250]}"
          )
          break
        prev_verdict = verdict
        await session.log(f"verifier round {round_idx}: {verdict[:600]}")
        if is_verifier_pass(verdict):
          break
        left_after = session.time_left()
        if left_after is not None and left_after < finish_margin + 120.0:
          break
        worker_messages.append({
            "role": "user",
            "content": FIX_ROUND_TEMPLATE.format(verdict=verdict),
        })
        fixed_summary, fix_calls = await run_agent_loop(
            session,
            llm,
            executor,
            worker_system,
            worker_messages,
            read_only=False,
            reserve_sec=finish_margin,
            record_final=True,
            max_turns=config.fix_max_turns or None,
        )
        worker_calls += fix_calls
        if fixed_summary:
          summary = fixed_summary

    return summary or session.final_message
  except taskbridge.Cancelled:
    return session.final_message or "(stopped: task cancelled)"
