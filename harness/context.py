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

"""Cache-preserving 3-tier context management and overflow recovery."""

from __future__ import annotations

import json
from typing import Any

import taskbridge

from .config import HarnessConfig
from .prompts import COMPACTION_SUMMARY_PROMPT
from .tools import clip_text

UNREAD_KEEP_CHARS = 600
OLD_RESULT_KEEP_CHARS = 400
CONTEXT_MARGIN_TOKENS = 1024
MIN_OUTPUT_TOKENS = 1024


def estimate_tokens(messages: list[dict[str, Any]], system_prompt: str = "") -> int:
  """Rough token estimate (~4 JSON chars per token, counting base64 images as ~1500 tok)."""
  total_chars = len(system_prompt)
  image_tokens = 0
  for msg in messages:
    role = msg.get("role")
    if role == "tool_results":
      for item in msg.get("results", []):
        total_chars += len(str(item.get("content") or ""))
        image_tokens += 1500 * len(item.get("images") or [])
    elif role == "assistant":
      total_chars += len(str(msg.get("text") or ""))
      total_chars += len(str(msg.get("reasoning") or ""))
      for blk in msg.get("anthropic_blocks") or []:
        if isinstance(blk, dict) and blk.get("type") == "thinking":
          total_chars += len(str(blk.get("thinking") or ""))
      total_chars += len(json.dumps(msg.get("tool_calls") or []))
    else:
      total_chars += len(str(msg.get("content") or ""))
      image_tokens += 1500 * len(msg.get("images") or [])
  return total_chars // 4 + image_tokens


def drop_stale_images(
    messages: list[dict[str, Any]], keep_recent_turns: int
) -> int:
  """Drops base64 images from older turns while preserving the latest image turns."""
  image_indices: list[int] = []
  for idx, msg in enumerate(messages):
    if msg.get("role") == "tool_results":
      if any(item.get("images") for item in msg.get("results", [])):
        image_indices.append(idx)
    elif msg.get("images"):
      image_indices.append(idx)

  if keep_recent_turns > 0:
    stale = image_indices[:-keep_recent_turns]
  else:
    stale = image_indices

  dropped = 0
  for idx in stale:
    msg = messages[idx]
    if msg.get("role") == "tool_results":
      for item in msg.get("results", []):
        imgs = item.get("images") or []
        if imgs:
          dropped += len(imgs)
          item["images"] = []
          item["content"] = (
              str(item.get("content") or "")
              + "\n[older image(s) omitted to save context; call view_image or inspect_pdf again if needed]"
          )
    elif msg.get("images"):
      dropped += len(msg["images"])
      msg["images"] = []
      msg["content"] = (
          str(msg.get("content") or "")
          + "\n[older image(s) omitted to save context]"
      )
  return dropped


def trim_old_tool_outputs(
    messages: list[dict[str, Any]],
    keep_recent_results: int,
    force: bool = False,
) -> int:
  """Shrinks older read tool outputs without modifying the latest unread turn."""
  # Locate all individual tool result entries excluding the final message if unread.
  last_assistant = max(
      (i for i, m in enumerate(messages) if m.get("role") == "assistant"),
      default=-1,
  )
  entries: list[tuple[int, dict[str, Any]]] = []
  for idx, msg in enumerate(messages):
    if msg.get("role") == "tool_results":
      is_unread = idx > last_assistant
      if not is_unread:
        for item in msg.get("results", []):
          entries.append((idx, item))

  target_entries = entries if force else entries[: max(0, len(entries) - keep_recent_results)]
  trimmed = 0
  for _, item in target_entries:
    content = str(item.get("content") or "")
    if len(content) > OLD_RESULT_KEEP_CHARS + 200:
      item["content"] = (
          content[:OLD_RESULT_KEEP_CHARS]
          + "\n[... trimmed to save context; re-run tool if needed ...]"
      )
      trimmed += 1
  return trimmed


def trim_unread_tool_outputs(messages: list[dict[str, Any]]) -> int:
  """Emergency last-resort shrink for unread tool results on context overflow."""
  last_assistant = max(
      (i for i, m in enumerate(messages) if m.get("role") == "assistant"),
      default=-1,
  )
  trimmed = 0
  for msg in messages[last_assistant + 1 :]:
    if msg.get("role") == "tool_results":
      for item in msg.get("results", []):
        if item.get("images"):
          item["images"] = []
          trimmed += 1
        content = str(item.get("content") or "")
        if len(content) > UNREAD_KEEP_CHARS * 2:
          item["content"] = clip_text(content, max(UNREAD_KEEP_CHARS, len(content) // 2))
          trimmed += 1
  return trimmed


async def compact_messages(
    messages: list[dict[str, Any]],
    llm: Any,
    system_prompt: str,
    session: taskbridge.Session,
    config: HarnessConfig,
    prompt_tokens: int,
    force: bool = False,
    tools: list[dict[str, Any]] | None = None,
) -> tuple[bool, int]:
  """Executes 3-tier cache-friendly context compaction.

  Tier 1: Drop stale images and trim older read tool results (keeps recent
  turns, Claude thinking signatures, and Gemini thought signatures intact).
  Tier 2: Summarize older middle turns via LLM handoff memo if still large.
  Tier 3 (when `force=True` fails Tiers 1-2): Shrink unread outputs.
  """
  pre_est = max(1, estimate_tokens(messages, system_prompt))
  scale = min(4.0, max(1.0, prompt_tokens / pre_est)) if prompt_tokens > 0 else 1.0

  changed = False
  keep_imgs = 1 if force else config.keep_recent_image_turns
  dropped_imgs = drop_stale_images(messages, keep_recent_turns=keep_imgs)
  if dropped_imgs:
    changed = True
    await session.log(f"context: dropped {dropped_imgs} stale image(s)")

  trimmed = trim_old_tool_outputs(
      messages, keep_recent_results=config.keep_recent_results, force=force
  )
  if trimmed:
    changed = True
    await session.log(f"context: trimmed {trimmed} old tool result(s)")

  est = estimate_tokens(messages, system_prompt)
  projected = int(est * scale)
  threshold = llm.compact_threshold()
  target = int(threshold * (0.65 if force else 0.70))
  if changed and projected <= target:
    return True, projected

  # Tier 2: Summarize earlier middle turns while keeping initial prompt and last ~4 turns.
  if len(messages) >= 8:
    cut = max(2, len(messages) - 4)
    # Never start the kept tail on a tool_results turn without its assistant call.
    while cut > 2 and messages[cut].get("role") == "tool_results":
      cut -= 1
    if cut >= 4:
      try:
        summary_text = await llm.summarize(
            system_prompt,
            messages[:cut] + [{"role": "user", "content": COMPACTION_SUMMARY_PROMPT}],
            session,
            tools=tools,
        )
        if summary_text.strip():
          handoff = {
              "role": "user",
              "content": (
                  "## Engineering Handoff Notes (Earlier Turns Condensed)\n"
                  + summary_text.strip()
              ),
          }
          # Preserve initial instruction message[0], replace [1:cut] with handoff.
          if messages[cut].get("role") == "user":
            # Merge with messages[cut] to avoid back-to-back user turns.
            merged_content = (
                handoff["content"] + "\n\n" + str(messages[cut].get("content") or "")
            )
            messages[cut] = {**messages[cut], "content": merged_content}
            messages[1:cut] = []
          else:
            messages[1:cut] = [handoff]
          new_est = estimate_tokens(messages, system_prompt)
          await session.log(
              f"context: condensed {cut - 1} earlier turn(s) into handoff memo"
          )
          return True, int(new_est * min(scale, 1.5))
      except Exception as exc:  # pylint: disable=broad-exception-caught
        await session.log(f"context: summarization skipped ({str(exc)[:200]})")

  if force:
    unread_trimmed = trim_unread_tool_outputs(messages)
    if unread_trimmed:
      changed = True
      await session.log(
          f"context: trimmed {unread_trimmed} unread result(s) after overflow"
      )

  return changed, int(estimate_tokens(messages, system_prompt) * scale)
