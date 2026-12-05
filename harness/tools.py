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

"""Container tool schemas and concurrent execution for the PLE harness."""

from __future__ import annotations

import asyncio
import json
import posixpath
import shlex
from typing import Any

import taskbridge

from . import media
from .mcp import MCPManager, ToolOutput


def _tool_def(
    name: str, description: str, required: list[str], **properties: Any
) -> dict[str, Any]:
  """Builds a canonical tool schema dictionary."""
  return {
      "name": name,
      "description": description,
      "parameters": {
          "type": "object",
          "properties": properties,
          "required": required,
      },
  }


BUILTIN_TOOLS: list[dict[str, Any]] = [
    _tool_def(
        "bash",
        "Run a bash command in the task container and return its exit code and"
        " output. Each call starts a fresh subshell in workdir; only files"
        " persist. Put temporary scripts and logs in /tmp/agent_work/.",
        ["command"],
        command={"type": "string", "description": "Bash command string to execute."},
        timeout_sec={
            "type": "integer",
            "description": "Timeout in seconds (default 120, max 600).",
        },
        save_log={
            "type": "boolean",
            "description": (
                "If true, saves full stdout/stderr to /tmp/agent_work/ for"
                " line-by-line reading beyond 100 KB."
            ),
        },
    ),
    _tool_def(
        "read_file",
        "Read a UTF-8 text file with line numbers from the task container."
        " Use offset/limit to page large files. For images or PDFs, use"
        " view_image or inspect_pdf.",
        ["path"],
        path={"type": "string", "description": "File path (absolute or relative to workdir)."},
        offset={
            "type": "integer",
            "description": "1-based starting line number (default 1).",
        },
        limit={
            "type": "integer",
            "description": "Maximum number of lines to return (default 500).",
        },
    ),
    _tool_def(
        "write_file",
        "Create or overwrite a regular file in the task container (creates"
        " parent directories). Use append=true to append chunks.",
        ["path", "content"],
        path={"type": "string"},
        content={"type": "string"},
        append={
            "type": "boolean",
            "description": "Append to the file instead of overwriting.",
        },
    ),
    _tool_def(
        "edit_file",
        "Replace exact text in a UTF-8 file inside the task container."
        " old_text must match uniquely unless replace_all is true.",
        ["path", "old_text", "new_text"],
        path={"type": "string"},
        old_text={"type": "string"},
        new_text={"type": "string"},
        replace_all={"type": "boolean"},
    ),
    _tool_def(
        "view_image",
        "Visually inspect a raster image (PNG/JPEG/GIF/WEBP) in the task"
        " container (automatically falls back to page 1 for PDFs; use"
        " inspect_pdf for multi-page PDFs). Supports optional normalized"
        " crop=[x0, y0, x1, y1] in [0, 1] to zoom into dense regions.",
        ["path"],
        path={"type": "string"},
        max_dim={
            "type": "integer",
            "description": "Maximum width/height in pixels (default 1600).",
        },
        crop={
            "type": "array",
            "items": {"type": "number"},
            "description": "Optional normalized [x0, y0, x1, y1] crop region in [0, 1].",
        },
    ),
    _tool_def(
        "inspect_pdf",
        "Render pages of a PDF to PNG images for visual inspection and extract"
        " embedded text. Supports page ranges (e.g. '1-3' or '1,4') and"
        " normalized crop=[x0, y0, x1, y1] at high DPI for drawing callouts.",
        ["path"],
        path={"type": "string"},
        pages={
            "type": "string",
            "description": "1-based page spec, e.g. '1', '1-3', or '2,5' (max 4 pages).",
        },
        dpi={
            "type": "integer",
            "description": "Render resolution in DPI (default 150; use 250-300 with crop).",
        },
        crop={
            "type": "array",
            "items": {"type": "number"},
            "description": "Optional normalized [x0, y0, x1, y1] crop box in [0, 1].",
        },
        extract_text={
            "type": "boolean",
            "description": "Also include extracted embedded text (default true).",
        },
    ),
]

MCP_LAZY_TOOLS: list[dict[str, Any]] = [
    _tool_def(
        "mcp_find",
        "Search the task's local MCP application tools by keywords or tool name"
        " and return their descriptions and JSON parameter schemas.",
        ["query"],
        query={"type": "string", "description": "Keywords or tool name to search."},
        server={"type": "string", "description": "Optional server name filter."},
        limit={"type": "integer", "description": "Maximum results (default 8)."},
    ),
    _tool_def(
        "mcp_call",
        "Invoke one of the task's local MCP application tools discovered via"
        " mcp_find.",
        ["tool", "arguments"],
        tool={"type": "string", "description": "Exact `<server>__<tool>` name."},
        arguments={"type": "object", "description": "JSON object of tool arguments."},
    ),
]

WRITE_TOOL_NAMES = frozenset({"write_file", "edit_file"})


def clip_text(text: str, limit: int) -> str:
  """Middle-clips `text` to `limit` characters (2/3 head, 1/3 tail)."""
  if len(text) <= limit:
    return text
  head = (limit * 2) // 3
  tail = max(0, limit - head)
  return (
      f"{text[:head]}\n[... {len(text) - limit} characters cut ...]\n"
      + (text[-tail:] if tail else "")
  )


class ToolExecutor:
  """Executes built-in and MCP tools against a task session safely."""

  def __init__(
      self,
      session: taskbridge.Session,
      mcp: MCPManager,
      max_result_chars: int = 28000,
      max_concurrent: int = 6,
      finish_margin_sec: int = 180,
  ):
    self.session = session
    self.mcp = mcp
    self.max_result_chars = max_result_chars
    self.finish_margin_sec = finish_margin_sec
    self._sem = asyncio.Semaphore(max(1, max_concurrent))
    self._write_lock = asyncio.Lock()
    self._cmd_seq = 0

  def schemas(self, read_only: bool = False) -> list[dict[str, Any]]:
    """Returns canonical tool schemas for Worker (`read_only=False`) or Verifier."""
    tools = [
        t
        for t in BUILTIN_TOOLS
        if not (read_only and t["name"] in WRITE_TOOL_NAMES)
    ]
    if self.mcp.has_tools:
      if self.mcp.direct_mode:
        tools.extend(self.mcp.direct_schemas)
      else:
        tools.extend(MCP_LAZY_TOOLS)
    return tools

  def resolve_path(self, path: str) -> str:
    """Resolves `path` relative to `self.session.workdir`."""
    clean = path.strip()
    if clean.startswith("/"):
      return clean
    return posixpath.join(self.session.workdir, clean)

  async def execute_batch(
      self, calls: list[dict[str, Any]], read_only: bool = False
  ) -> list[ToolOutput]:
    """Executes tool calls concurrently (respecting semaphore and write lock)."""
    async def run_one(call: dict[str, Any]) -> ToolOutput:
      name = str(call.get("name") or "")
      args = call.get("arguments")
      if not isinstance(args, dict):
        return ToolOutput(
            text=f"error: tool arguments must be a JSON object, got {type(args).__name__}"
        )
      if "__invalid_json__" in args:
        return ToolOutput(
            text=(
                "error: tool arguments were not valid JSON; resend valid JSON"
                f" arguments (received prefix: {str(args['__invalid_json__'])[:120]!r})"
            )
        )
      if read_only and name in WRITE_TOOL_NAMES:
        return ToolOutput(
            text=f"error: {name} is disabled in read-only verifier mode"
        )
      async with self._sem:
        return await self.execute(name, args)

    return list(await asyncio.gather(*(run_one(c) for c in calls)))

  async def execute(self, name: str, args: dict[str, Any]) -> ToolOutput:
    """Dispatches one tool call and returns a clipped `ToolOutput`."""
    await self.session.log(f"{name} {json.dumps(args, default=str)[:400]}")
    try:
      if name == "bash":
        out = await self._bash(
            command=str(args["command"]),
            timeout_sec=args.get("timeout_sec", 120),
            save_log=bool(args.get("save_log", False)),
        )
      elif name == "read_file":
        out = await self._read_file(
            path=str(args["path"]),
            offset=args.get("offset", 1),
            limit=args.get("limit", 500),
        )
      elif name == "write_file":
        async with self._write_lock:
          out = await self._write_file(
              path=str(args["path"]),
              content=str(args["content"]),
              append=bool(args.get("append", False)),
          )
      elif name == "edit_file":
        async with self._write_lock:
          out = await self._edit_file(
              path=str(args["path"]),
              old_text=str(args["old_text"]),
              new_text=str(args["new_text"]),
              replace_all=bool(args.get("replace_all", False)),
          )
      elif name == "view_image":
        out = await self._view_image(
            path=str(args["path"]),
            max_dim=args.get("max_dim", 1600),
            crop=args.get("crop"),
        )
      elif name == "inspect_pdf":
        out = await self._inspect_pdf(
            path=str(args["path"]),
            pages=args.get("pages", "1"),
            dpi=args.get("dpi", 150),
            crop=args.get("crop"),
            extract_text=bool(args.get("extract_text", True)),
        )
      elif name == "mcp_find":
        out = self.mcp.find(
            query=str(args.get("query", "")),
            server=args.get("server"),
            limit=args.get("limit", 8),
        )
      elif name == "mcp_call":
        out = await self.mcp.call(
            tool_name=str(args.get("tool", "")),
            arguments=args.get("arguments"),
        )
      elif name in self.mcp.tools_by_name:
        out = await self.mcp.call(name, args)
      else:
        out = ToolOutput(text=f"error: unknown tool {name!r}")
    except (taskbridge.Cancelled, asyncio.CancelledError):
      raise
    except Exception as exc:  # pylint: disable=broad-exception-caught
      out = ToolOutput(text=f"error: {type(exc).__name__}: {exc}")

    out.text = clip_text(out.text, self.max_result_chars)
    return out

  async def _bash(
      self, command: str, timeout_sec: Any = 120, save_log: bool = False
  ) -> ToolOutput:
    cap = int(self.session.limits.get("exec_timeout_sec") or 600)
    left = self.session.time_left()
    if left is not None:
      cap = min(cap, max(1, int(left - min(self.finish_margin_sec, max(left, 0) / 4))))
    clamped = taskbridge.positive_int(timeout_sec, 120, cap)

    if save_log:
      self._cmd_seq += 1
      log_path = f"/tmp/agent_work/cmd_{self._cmd_seq}.log"
      wrapped = (
          f"mkdir -p /tmp/agent_work && "
          f"( {command}\n ) > {shlex.quote(log_path)} 2>&1; "
          f"rc=$?; head -c 16000 {shlex.quote(log_path)}; "
          f"echo ''; echo \"[full log saved at {log_path} ($(wc -l < {shlex.quote(log_path)}) lines)]\"; "
          f"exit $rc"
      )
      res = await self.session.exec(wrapped, clamped)
    else:
      res = await self.session.exec(command, clamped)

    note = " (timed out)" if res.get("timed_out") else ""
    trunc_note = (
        "\n[output truncated by container at 100 KB; re-run with save_log=true"
        " or redirect to /tmp/agent_work/ and page via read_file]"
        if res.get("truncated")
        else ""
    )
    body = res.get("output") or "(no output)"
    return ToolOutput(
        text=f"exit code {res['exit_code']}{note}\n{body}{trunc_note}"
    )

  async def _read_file(
      self, path: str, offset: Any = 1, limit: Any = 500
  ) -> ToolOutput:
    resolved = self.resolve_path(path)
    start_line = max(1, int(offset or 1))
    max_lines = max(1, min(int(limit or 500), 2000))
    try:
      data = await self.session.read_file(resolved)
    except taskbridge.TaskError as exc:
      if "10 MB" not in str(exc):
        raise
      end_line = start_line + max_lines - 1
      script = (
          "import sys\n"
          f"p = {resolved!r}\n"
          "with open(p, 'rb') as fh:\n"
          "  head = fh.read(8192)\n"
          "if head.startswith(b'%PDF-'): print('__PLE_PDF__'); sys.exit(0)\n"
          "if head.startswith((b'\\x89PNG\\r\\n\\x1a\\n', b'\\xff\\xd8\\xff', b'GIF87a', b'GIF89a')) or (head[:4] == b'RIFF' and head[8:12] == b'WEBP'):\n"
          "  print('__PLE_IMG__'); sys.exit(0)\n"
          "if head.startswith((b'PK\\x03\\x04', b'PK\\x05\\x06')) or b'\\x00' in head:\n"
          "  print('__PLE_BIN__'); sys.exit(0)\n"
          "with open(p, 'r', encoding='utf-8', errors='replace') as fh:\n"
          "  for idx, line in enumerate(fh, 1):\n"
          f"    if idx > {end_line}: break\n"
          f"    if idx >= {start_line}: sys.stdout.write(f'{{idx}}: {{line}}')\n"
      )
      res = await self.session.exec(f"python3 -c {shlex.quote(script)}", 60)
      if res["exit_code"] != 0:
        return ToolOutput(text=f"error: failed to read large file {path}: {res['output']}")
      out_text = res["output"].strip()
      if out_text == "__PLE_PDF__":
        return ToolOutput(
            text=f"{path} is a large PDF (>10 MB). Use inspect_pdf(path={path!r}, pages='1-3', dpi=150) to inspect it."
        )
      if out_text == "__PLE_IMG__":
        return ToolOutput(
            text=f"{path} is a large raster image (>10 MB). Use view_image(path={path!r}) to inspect it visually."
        )
      if out_text == "__PLE_BIN__":
        return ToolOutput(
            text=f"{path} is a large binary/archive file (>10 MB); inspect it via bash (python3, unzip -l, file, etc.)."
        )
      return ToolOutput(
          text=f"{path} (large file slice lines {start_line}-{end_line}):\n{res['output']}"
      )

    mime = media.detect_image_mime(data)
    if mime is not None:
      return ToolOutput(
          text=(
              f"{path} is a raster image ({mime}, {len(data)} bytes). "
              f"Use view_image(path={path!r}) to inspect it visually."
          )
      )
    if data.startswith(b"%PDF-"):
      return ToolOutput(
          text=(
              f"{path} is a PDF document ({len(data)} bytes). "
              f"Use inspect_pdf(path={path!r}, pages='1-3', dpi=150) to inspect it."
          )
      )
    if b"\0" in data[:8192]:
      return ToolOutput(
          text=(
              f"{path} is a binary file ({len(data)} bytes); inspect it via"
              " bash (python3, unzip -l, file, etc.)."
          )
      )

    text = data.decode("utf-8", "replace")
    if not text:
      return ToolOutput(text="(empty file)")
    lines = text.splitlines()
    total = len(lines)
    if start_line > total:
      return ToolOutput(
          text=f"{path} has {total} lines; offset {start_line} is past EOF."
      )
    end_line = min(total, start_line + max_lines - 1)
    numbered = "\n".join(
        f"{idx}: {lines[idx - 1]}" for idx in range(start_line, end_line + 1)
    )
    footer = (
        f"\n[showing lines {start_line}-{end_line} of {total}]"
        if end_line < total or start_line > 1
        else f"\n[{total} lines]"
    )
    return ToolOutput(text=numbered + footer)

  async def _write_file(
      self, path: str, content: str, append: bool = False
  ) -> ToolOutput:
    resolved = self.resolve_path(path)
    size = await self.session.write_file(resolved, content, append=append)
    return ToolOutput(text=f"{path} now holds {size} bytes")

  async def _edit_file(
      self,
      path: str,
      old_text: str,
      new_text: str,
      replace_all: bool = False,
  ) -> ToolOutput:
    resolved = self.resolve_path(path)
    raw = await self.session.read_file(resolved)
    try:
      text = raw.decode("utf-8")
    except UnicodeDecodeError:
      return ToolOutput(
          text=f"error: {path} is not valid UTF-8 text; edit it via python3 in bash"
      )
    count = text.count(old_text) if old_text else 0
    if count == 0:
      return ToolOutput(text=f"error: old_text not found in {path}")
    if count > 1 and not replace_all:
      return ToolOutput(
          text=(
              f"error: old_text occurs {count} times in {path}; provide more"
              " context or set replace_all=true"
          )
      )
    updated = text.replace(old_text, new_text, -1 if replace_all else 1)
    await self.session.write_file(resolved, updated)
    return ToolOutput(
        text=f"replaced {count if replace_all else 1} occurrence(s) in {path}"
    )

  async def _view_image(
      self, path: str, max_dim: Any = 1600, crop: Any = None
  ) -> ToolOutput:
    resolved = self.resolve_path(path)
    pdf_dpi = 250 if crop is not None else 150
    try:
      data = await self.session.read_file(resolved)
    except taskbridge.TaskError as exc:
      if "10 MB" in str(exc) and resolved.lower().endswith(".pdf"):
        return await self._inspect_pdf(
            path=path, pages="1", dpi=pdf_dpi, crop=crop, extract_text=False
        )
      raise
    if b"%PDF-" in data[:1024]:
      return await self._inspect_pdf(
          path=path, pages="1", dpi=pdf_dpi, crop=crop, extract_text=False
      )
    if data.startswith((b"PK\x03\x04", b"PK\x05\x06")):
      return ToolOutput(
          text=(
              f"Error: `{path}` is a ZIP/Office archive (PK signature), not a"
              " raster image. Inspect it via `bash` with Python."
          )
      )
    if media.detect_image_mime(data) is None:
      return ToolOutput(
          text=(
              f"Error: `{path}` is not a supported raster image"
              " (PNG/JPEG/GIF/WEBP). Use `inspect_pdf` for PDFs, `read_file`"
              " for text, or `bash` for other binaries."
          )
      )
    b64, mime, info = media.prepare_image_bytes(
        data, max_dim=int(max_dim or 1600), crop=crop
    )
    return ToolOutput(
        text=f"Image `{path}`: {info}",
        images=[{"base64": b64, "mime_type": mime, "label": path}],
    )

  async def _inspect_pdf(
      self,
      path: str,
      pages: Any = "1",
      dpi: Any = 150,
      crop: Any = None,
      extract_text: bool = True,
  ) -> ToolOutput:
    resolved = self.resolve_path(path)
    try:
      data = await self.session.read_file(resolved)
      if data.startswith((b"PK\x03\x04", b"PK\x05\x06")):
        return ToolOutput(
            text=(
                f"Error: `{path}` is a ZIP/Office archive (PK signature), not a"
                " PDF. Use `bash` with Python (`zipfile`, `openpyxl`,"
                " `python-docx`, `python-pptx`) to inspect it."
            ),
        )
      img_mime = media.detect_image_mime(data)
      if img_mime is not None:
        return ToolOutput(
            text=(
                f"Error: `{path}` is a {img_mime} image, not a PDF. Call"
                " `view_image` on it instead."
            ),
        )
      if b"%PDF-" not in data[:1024]:
        return ToolOutput(
            text=(
                f"Error: `{path}` is not a PDF (missing %PDF- header; inspect"
                " it with `read_file` or `bash`)."
            ),
        )
      summary, images = media.inspect_pdf_bytes(
          data,
          pages=pages,
          dpi=int(dpi or 150),
          crop=crop,
          extract_text=extract_text,
      )
      return ToolOutput(text=f"PDF `{path}`:\n{summary}", images=images)
    except taskbridge.TaskError as exc:
      if "10 MB" not in str(exc):
        raise
      self._cmd_seq += 1
      prefix = f"/tmp/agent_work/pdf_{self._cmd_seq}"
      cmd = media.build_large_pdf_render_command(
          resolved, prefix, pages=pages, dpi=int(dpi or 150), crop=crop, extract_text=extract_text
      )
      res = await self.session.exec(cmd, 120)
      if res["exit_code"] != 0:
        return ToolOutput(
            text=f"error: failed rendering large PDF {path}: {res['output']}"
        )
      payload = json.loads(res["output"].strip().splitlines()[-1])
      images: list[dict[str, str]] = []
      info_lines = [
          f"PDF `{path}` (>10 MB rendered in container): total_pages={payload.get('total')}"
      ]
      for pno, png_path in payload.get("rendered") or []:
        png_bytes = await self.session.read_file(png_path)
        b64, mime, info = media.prepare_image_bytes(
            png_bytes, crop=None if payload.get("cropped") else crop
        )
        images.append(
            {"base64": b64, "mime_type": mime, "label": f"{path}:p{pno}"}
        )
        info_lines.append(f"- page {pno}: {info}")
      if payload.get("text"):
        info_lines.append("\n" + str(payload["text"]))
      return ToolOutput(text="\n".join(info_lines), images=images)
