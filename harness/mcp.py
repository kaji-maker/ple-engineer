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

"""Adaptive MCP server connection, BM25 lazy tool discovery, and multimodal execution."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
import json
import math
import re
from typing import Any

import taskbridge

from . import media

DIRECT_PROMPT_NOTE = (
    "\n\n## Task MCP Tools\n"
    "The task exposes local application tools directly as `<server>__<tool>` functions."
)

LAZY_PROMPT_TEMPLATE = """

## Task MCP Tools (On-Demand Discovery)
The task exposes {total_tools} local application tools across {server_count} server(s). To preserve prompt efficiency, schemas are loaded on demand:
{server_summary}
IMPORTANT: When local MCP apps (e.g., mail, wiki, project/issue trackers, calendars, databases, cloud drives) are mounted, critical governing updates, correspondence, directives, study records, or data gaps often exist ONLY inside those apps and NOT in `/filesystem/`. You MUST query every relevant application via `mcp_find` + `mcp_call` before drawing conclusions.
Use `mcp_find(query=..., server=...)` to search for tools and view their JSON parameter schemas, then `mcp_call(tool=..., arguments=...)` to invoke them."""


@dataclass
class ToolOutput:
  """Structured result returned by any tool, supporting both text and images."""

  text: str
  images: list[dict[str, str]] = field(default_factory=list)


def tokenize_identifier(text: str) -> list[str]:
  """Splits camelCase, snake_case, kebab-case, and punctuation into lowercase tokens."""
  spaced = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", text or "")
  return [tok for tok in re.split(r"[^a-z0-9]+", spaced.lower()) if tok]


def unique_tool_name(name: str, taken: set[str] | dict[str, Any]) -> str:
  """Sanitizes and truncates `name` to <= 64 chars while avoiding collisions."""
  clean = re.sub(r"[^A-Za-z0-9_-]", "_", name).strip("_") or "mcp_tool"
  # Never expose a bare tool named "web_search" (blocked on non-Claude /v1/messages)
  if clean == "web_search":
    clean = "task_mcp_web_search"
  candidate, idx = clean[:64], 1
  while candidate in taken:
    idx += 1
    suffix = f"_{idx}"
    candidate = f"{clean[: 64 - len(suffix)]}{suffix}"
  return candidate


class _MCPServerClient(taskbridge.MCPClient):
  """Named wrapper around `taskbridge.MCPClient`."""

  def __init__(self, session: taskbridge.Session, spec: dict[str, Any]):
    super().__init__(session, spec["url"], client="ple-engineer")
    self.name = str(spec.get("name") or "mcp")
    self.tools: list[dict[str, Any]] = []

  async def start(self) -> None:
    await self.initialize()
    self.tools = await self.list_tools()


class MCPManager:
  """Manages all task MCP servers with adaptive direct vs. lazy BM25 discovery."""

  def __init__(
      self,
      session: taskbridge.Session,
      direct_max_tools: int = 30,
      direct_max_chars: int = 15000,
      max_result_chars: int = 28000,
  ):
    self.session = session
    self.direct_max_tools = direct_max_tools
    self.direct_max_chars = direct_max_chars
    self.max_result_chars = max_result_chars
    self.tools_by_name: dict[str, tuple[_MCPServerClient, dict[str, Any]]] = {}
    self.servers: list[_MCPServerClient] = []
    self.direct_mode: bool = False
    self.direct_schemas: list[dict[str, Any]] = []
    self._bm25_docs: list[dict[str, Any]] = []
    self._idf: dict[str, float] = {}
    self._avg_len: float = 1.0

  @property
  def has_tools(self) -> bool:
    return bool(self.tools_by_name)

  async def connect(self) -> str:
    """Connects to all configured MCP servers and returns prompt guidance text."""
    retry_delays = (2.0, 5.0)
    for spec in self.session.mcp_servers:
      client: _MCPServerClient | None = None
      server_name = str(spec.get("name") or "mcp")
      last_exc: Exception | None = None
      for attempt in range(len(retry_delays) + 1):
        candidate = _MCPServerClient(self.session, spec)
        try:
          await candidate.start()
          client = candidate
          break
        except (taskbridge.Cancelled, asyncio.CancelledError):
          raise
        except Exception as exc:  # pylint: disable=broad-exception-caught
          last_exc = exc
          if attempt < len(retry_delays):
            delay = retry_delays[attempt]
            await self.session.log(
                f"MCP server {server_name} connect attempt {attempt + 1} failed"
                f" ({type(exc).__name__}: {exc}); retrying in {delay:.0f}s"
            )
            await asyncio.sleep(delay)
      if client is None:
        await self.session.log(
            f"MCP server {server_name} unavailable after"
            f" {len(retry_delays) + 1} attempts: {last_exc}"
        )
        continue
      self.servers.append(client)
      for tool in client.tools:
        fq_name = unique_tool_name(
            f"{client.name}__{tool['name']}", self.tools_by_name
        )
        self.tools_by_name[fq_name] = (client, tool)
      await self.session.log(
          f"MCP server {client.name}: {len(client.tools)} tools"
      )

    if not self.tools_by_name:
      return ""

    self._build_search_index()

    candidate_schemas = [
        {
            "name": name,
            "description": (tool.get("description") or tool["name"])[:1024],
            "parameters": _clean_schema(tool.get("inputSchema")),
        }
        for name, (_, tool) in self.tools_by_name.items()
    ]
    serialized_len = len(json.dumps(candidate_schemas))
    if (
        len(candidate_schemas) <= self.direct_max_tools
        and serialized_len <= self.direct_max_chars
    ):
      self.direct_mode = True
      self.direct_schemas = candidate_schemas
      return DIRECT_PROMPT_NOTE

    self.direct_mode = False
    return LAZY_PROMPT_TEMPLATE.format(
        total_tools=len(self.tools_by_name),
        server_count=len(self.servers),
        server_summary=self._format_server_summary(),
    )

  def _format_server_summary(self) -> str:
    """Builds a compact per-server capability summary covering up to 24 app groups."""
    read_keywords = ("list", "search", "get", "read", "query", "find")
    lines = []
    for server in self.servers:
      grouped: dict[str, list[str]] = {}
      for tool in server.tools:
        prefix = tokenize_identifier(tool["name"])[:1]
        key = prefix[0] if prefix else "misc"
        grouped.setdefault(key, []).append(tool["name"])

      top_groups = sorted(
          grouped.items(), key=lambda kv: (-len(kv[1]), kv[0])
      )[:24]
      parts = []
      for key, names in top_groups:
        rep = next(
            (n for kw in read_keywords for n in names if kw in n.lower()),
            names[0],
        )
        parts.append(f"{key}({len(names)}, e.g. {rep})")
      lines.append(
          f"- `{server.name}` ({len(server.tools)} tools across"
          f" {len(grouped)} groups: {'; '.join(parts)})"
      )
    return "\n".join(lines)

  def _build_search_index(self) -> None:
    """Builds a lightweight BM25 inverted index over tool names and descriptions."""
    docs = []
    df: dict[str, int] = {}
    total_len = 0
    for name, (server, tool) in self.tools_by_name.items():
      name_tokens = tokenize_identifier(tool["name"])
      server_tokens = tokenize_identifier(server.name)
      desc_tokens = tokenize_identifier(tool.get("description") or "")
      # Weight name tokens 3x and server tokens 2x via repeated term frequency.
      weighted = name_tokens * 3 + server_tokens * 2 + desc_tokens
      tf: dict[str, int] = {}
      for tok in weighted:
        tf[tok] = tf.get(tok, 0) + 1
      for tok in tf:
        df[tok] = df.get(tok, 0) + 1
      doc_len = max(1, len(weighted))
      total_len += doc_len
      docs.append({
          "name": name,
          "raw_name": tool["name"].lower(),
          "server": server.name,
          "tool": tool,
          "tf": tf,
          "len": doc_len,
      })
    n_docs = max(1, len(docs))
    self._bm25_docs = docs
    self._avg_len = total_len / n_docs
    self._idf = {
        tok: math.log(1.0 + (n_docs - freq + 0.5) / (freq + 0.5))
        for tok, freq in df.items()
    }

  def find(
      self, query: str, server: str | None = None, limit: int = 8
  ) -> ToolOutput:
    """Searches MCP tools with BM25 + exact-match scoring and returns schemas."""
    limit = max(1, min(int(limit), 15))
    q_raw = (query or "").strip().lower()
    q_tokens = tokenize_identifier(q_raw)
    server_filter = (server or "").strip().lower()

    scored: list[tuple[float, dict[str, Any]]] = []
    k1, b = 1.5, 0.75
    for doc in self._bm25_docs:
      if server_filter and server_filter not in doc["server"].lower():
        continue
      score = 0.0
      if q_raw:
        if q_raw == doc["name"].lower() or q_raw == doc["raw_name"]:
          score += 100.0
        elif q_raw in doc["name"].lower():
          score += 12.0
        for tok in q_tokens:
          freq = doc["tf"].get(tok, 0)
          if freq:
            idf = self._idf.get(tok, 0.5)
            denom = freq + k1 * (1.0 - b + b * (doc["len"] / self._avg_len))
            score += idf * (freq * (k1 + 1.0)) / denom
          else:
            # Partial substring match fallback for abbreviated domain terms.
            if any(tok in k for k in doc["tf"]):
              score += 0.35
      else:
        score = 1.0
      if score > 0.0:
        scored.append((score, doc))

    scored.sort(key=lambda item: (-item[0], item[1]["name"]))
    top = [doc for _, doc in scored[:limit]]
    if not top:
      return ToolOutput(
          text=(
              f"No MCP tools matched query={query!r}"
              + (f" on server={server!r}" if server else "")
              + ".\nAvailable servers:\n"
              + self._format_server_summary()
          )
      )

    entries = []
    for doc in top:
      tool = doc["tool"]
      desc = (tool.get("description") or "")[:400]
      schema = json.dumps(_clean_schema(tool.get("inputSchema")))
      entries.append(
          f"### `{doc['name']}` (server: `{doc['server']}`)\n"
          f"{desc}\n"
          f"parameters: {schema}"
      )
    while len(entries) > 1 and len("\n\n".join(entries)) > 24000:
      entries.pop()
    return ToolOutput(text="\n\n".join(entries))

  async def call(self, tool_name: str, arguments: Any) -> ToolOutput:
    """Executes an MCP tool and preserves both text and image outputs."""
    if isinstance(arguments, str):
      try:
        arguments = json.loads(arguments) if arguments.strip() else {}
      except ValueError as exc:
        return ToolOutput(text=f"error: arguments must be a JSON object ({exc})")
    if arguments is None:
      arguments = {}
    if not isinstance(arguments, dict):
      return ToolOutput(text="error: arguments must be a JSON object")

    entry = self.tools_by_name.get(tool_name)
    if entry is None:
      # Also allow unprefixed name if unambiguous.
      matches = [
          val
          for val in self.tools_by_name.values()
          if val[1]["name"] == tool_name
      ]
      if len(matches) == 1:
        entry = matches[0]
      else:
        return ToolOutput(
            text=(
                f"error: unknown MCP tool {tool_name!r}; call `mcp_find` to"
                " look up exact `<server>__<tool>` names"
            )
        )

    server, tool = entry
    result = await server.call_tool(tool["name"], arguments)
    parts: list[str] = []
    images: list[dict[str, str]] = []
    content = (
        result.get("content") if isinstance(result.get("content"), list) else []
    )
    for item in content:
      if not isinstance(item, dict):
        continue
      kind = item.get("type")
      if kind == "text":
        parts.append(str(item.get("text", "")))
      elif kind == "image":
        raw_b64 = item.get("data")
        if isinstance(raw_b64, str) and raw_b64:
          try:
            raw_bytes = media.base64.b64decode(raw_b64)
            b64, mime, info = media.prepare_image_bytes(raw_bytes)
            images.append(
                {"base64": b64, "mime_type": mime, "label": f"mcp:{tool_name}"}
            )
            parts.append(f"[image from {tool_name}: {info}]")
          except Exception as exc:  # pylint: disable=broad-exception-caught
            parts.append(f"[image from {tool_name} failed to decode: {exc}]")
      elif kind == "resource":
        parts.append(json.dumps(item.get("resource"))[: self.max_result_chars])
      elif kind == "resource_link":
        parts.append(json.dumps(item)[: self.max_result_chars])
      else:
        parts.append(f"[{kind or 'unknown'} content]")
    if not parts and result.get("structuredContent") is not None:
      parts.append(json.dumps(result["structuredContent"]))
    text = "\n".join(parts) or "(no content)"
    if result.get("isError"):
      text = f"error: {text}"
    return ToolOutput(text=text, images=images)


def _clean_schema(schema: Any) -> dict[str, Any]:
  """Removes `$schema` and ensures a valid object schema for function calling."""
  if not isinstance(schema, dict) or not schema:
    return {"type": "object", "properties": {}}
  cleaned = {k: v for k, v in schema.items() if k != "$schema"}
  if "type" not in cleaned:
    cleaned["type"] = "object"
  if cleaned.get("type") == "object" and "properties" not in cleaned:
    cleaned["properties"] = {}
  return cleaned
