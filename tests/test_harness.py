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

"""Offline unit and end-to-end WebSocket protocol tests for `ple-engineer`."""

from __future__ import annotations

import asyncio
import base64
from dataclasses import dataclass
import io
import json
import os
import pathlib
import socket
import sys
import types
from typing import Any

from PIL import Image
import pymupdf
import pytest
import websockets

HARNESS_ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(HARNESS_ROOT) not in sys.path:
  sys.path.insert(0, str(HARNESS_ROOT))

import taskbridge  # noqa: E402
from harness import agent, config, context, llm, mcp, media, tools  # noqa: E402


# ---------------------------------------------------------------------------
# Helpers & Fakes
# ---------------------------------------------------------------------------
class FakeSession:
  """In-memory stand-in for `taskbridge.Session` backed by a `tmp_path`."""

  def __init__(
      self,
      root: pathlib.Path,
      *,
      instruction: str = "Solve task.",
      agent_timeout_sec: float | None = 3600.0,
      mcp_servers: list[dict[str, Any]] | None = None,
  ):
    self.root = root
    self.workdir = str(root)
    self.instruction = instruction
    self.limits = {
        "agent_timeout_sec": agent_timeout_sec,
        "exec_timeout_sec": 600,
    }
    self.mcp_servers = mcp_servers or []
    self._left = agent_timeout_sec
    self.final_message = ""
    self.logs: list[str] = []
    self.usage_records: list[dict[str, Any]] = []
    self.http_handler: Any = None

  def time_left(self) -> float | None:
    return self._left

  async def log(self, text: str) -> None:
    self.logs.append(text)

  async def usage(
      self,
      model: str,
      input_tokens: int = 0,
      output_tokens: int = 0,
      cache_read_tokens: int = 0,
  ) -> None:
    self.usage_records.append({
        "model": model,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "cache_read_tokens": cache_read_tokens,
    })

  async def read_file(self, path: str) -> bytes:
    p = pathlib.Path(path)
    if not p.is_absolute():
      p = self.root / p
    if not p.exists():
      raise taskbridge.TaskError(f"missing file: {path}")
    return p.read_bytes()

  async def write_file(
      self, path: str, data: bytes | str, append: bool = False
  ) -> int:
    p = pathlib.Path(path)
    if not p.is_absolute():
      p = self.root / p
    p.parent.mkdir(parents=True, exist_ok=True)
    raw = data.encode() if isinstance(data, str) else bytes(data)
    if append and p.exists():
      raw = p.read_bytes() + raw
    p.write_bytes(raw)
    return len(raw)

  async def exec(self, command: str, timeout_sec: int = 120) -> dict[str, Any]:
    proc = await asyncio.create_subprocess_shell(
        command,
        cwd=str(self.root),
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.STDOUT,
    )
    stdout, _ = await asyncio.wait_for(proc.communicate(), timeout=timeout_sec)
    out = stdout.decode("utf-8", "replace")
    return {
        "exit_code": proc.returncode or 0,
        "output": out[:100_000],
        "truncated": len(out) > 100_000,
        "timed_out": False,
    }

  async def http(
      self,
      url: str,
      method: str = "POST",
      headers: dict[str, str] | None = None,
      body: bytes = b"",
      timeout_sec: int = 120,
  ) -> dict[str, Any]:
    if self.http_handler is None:
      raise taskbridge.TaskError("no fake http handler")
    return await self.http_handler(url, method, headers or {}, body)


def make_png_bytes(width: int = 200, height: int = 120, color=(20, 90, 200)) -> bytes:
  img = Image.new("RGB", (width, height), color)
  buf = io.BytesIO()
  img.save(buf, format="PNG")
  return buf.getvalue()


def make_pdf_bytes(pages: list[str]) -> bytes:
  doc = pymupdf.open()
  for text in pages:
    page = doc.new_page(width=612, height=792)
    page.insert_text((72, 100), text, fontsize=14)
  data = doc.tobytes()
  doc.close()
  return data


# ---------------------------------------------------------------------------
# 1. Config & Routing Tests
# ---------------------------------------------------------------------------
def test_config_provider_and_effort(monkeypatch: pytest.MonkeyPatch) -> None:
  monkeypatch.setenv("MODEL_NAME", "claude-opus-5-5")
  monkeypatch.setenv("ANTHROPIC_BASE_URL", "http://localhost:4000")
  monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
  cfg = config.HarnessConfig.from_env()
  assert cfg.provider == "anthropic"

  monkeypatch.delenv("ANTHROPIC_BASE_URL", raising=False)
  cfg_oai = config.HarnessConfig.from_env()
  assert cfg_oai.provider == "openai"
  assert cfg_oai.openai_effort == "max"

  monkeypatch.setenv("MODEL_NAME", "gemini-4-argon")
  cfg_gem = config.HarnessConfig.from_env()
  assert cfg_gem.provider == "openai"
  assert cfg_gem.openai_effort == "high"

  monkeypatch.setenv("MODEL_NAME", "llama-4-maverick")
  cfg_llama = config.HarnessConfig.from_env()
  assert cfg_llama.openai_effort is None


# ---------------------------------------------------------------------------
# 2. Anthropic Backend: Prompt Caching, Thinking Preservation & Multimodal
# ---------------------------------------------------------------------------
@pytest.mark.asyncio
async def test_anthropic_backend_caching_thinking_and_images(
    tmp_path: pathlib.Path,
) -> None:
  captured_calls: list[dict[str, Any]] = []

  @dataclass
  class FakeBlock:
    payload: dict[str, Any]
    def model_dump(self, exclude_none: bool = True) -> dict[str, Any]:
      return dict(self.payload)

  class FakeAnthropicStream:
    def __init__(self, msg: Any):
      self._msg = msg
    async def __aenter__(self) -> "FakeAnthropicStream":
      return self
    async def __aexit__(self, *args: Any) -> None:
      return None
    def __aiter__(self):
      async def gen():
        yield types.SimpleNamespace(
            type="content_block_delta",
            delta=types.SimpleNamespace(type="text_delta", text="working"),
        )
      return gen()
    async def get_final_message(self) -> Any:
      return self._msg

  class FakeAnthropicClient:
    def __init__(self, responses: list[Any]):
      self._responses = iter(responses)
      self.messages = self

    def stream(self, **kwargs: Any) -> FakeAnthropicStream:
      captured_calls.append(kwargs)
      return FakeAnthropicStream(next(self._responses))

  turn1_msg = types.SimpleNamespace(
      content=[
          FakeBlock({"type": "thinking", "thinking": "check beam", "signature": "sig_abc"}),
          FakeBlock({"type": "thinking", "thinking": "unsigned drop me"}),
          FakeBlock({"type": "redacted_thinking", "data": "opaque_blob"}),
          FakeBlock({"type": "text", "text": "Inspecting drawing."}),
          FakeBlock({"type": "tool_use", "id": "tu_1", "name": "view_image", "input": {"path": "plan.png"}}),
      ],
      stop_reason="tool_use",
      usage=types.SimpleNamespace(
          input_tokens=100,
          output_tokens=50,
          cache_read_input_tokens=400,
          cache_creation_input_tokens=50,
      ),
  )
  turn2_msg = types.SimpleNamespace(
      content=[FakeBlock({"type": "text", "text": "Done checking drawing."})],
      stop_reason="end_turn",
      usage=types.SimpleNamespace(
          input_tokens=20,
          output_tokens=30,
          cache_read_input_tokens=600,
          cache_creation_input_tokens=0,
      ),
  )

  cfg = config.HarnessConfig(
      model_name="claude-opus-5-5",
      model_api="google-cloud/claude-opus-5-5",
      provider="anthropic",
      openai_base_url="http://proxy/v1",
      openai_api_key="test",
      anthropic_base_url="http://proxy",
      anthropic_api_key="test",
      reasoning_effort_override=None,
      openai_effort="max",
      max_output_tokens=32000,
      compact_at_tokens=150000,
      enable_verifier=False,
      max_verify_rounds=0,
      min_verify_turns=4,
      verifier_max_turns=35,
      verifier_followup_max_turns=20,
      finish_margin_sec=180,
      direct_mcp_max_tools=30,
      direct_mcp_max_chars=15000,
      tool_result_chars=28000,
      keep_recent_results=10,
      keep_recent_image_turns=4,
      max_concurrent_tools=6,
      request_timeout_sec=1800.0,
      use_responses_api=False,
  )
  fake_client = FakeAnthropicClient([turn1_msg, turn2_msg])
  client = llm.LLMClient(cfg, anthropic_client=fake_client)
  session = FakeSession(tmp_path)

  png_b64 = base64.b64encode(make_png_bytes()).decode()
  schemas = [{"name": "view_image", "description": "View image", "parameters": {"type": "object", "properties": {}}}]
  history: list[dict[str, Any]] = [{"role": "user", "content": "Review plan.png"}]

  reply1 = await client.complete(
      system_prompt="System prompt",
      messages=history,
      tools=schemas,
      session=session,
  )
  assert reply1.input_tokens == 550
  assert reply1.cache_read_tokens == 400
  assert len(reply1.anthropic_blocks or []) == 4  # unsigned thinking dropped!

  history.append(reply1.to_message())
  history.append({
      "role": "tool_results",
      "results": [{
          "tool_call_id": "tu_1",
          "name": "view_image",
          "content": "Image plan.png",
          "images": [{"base64": png_b64, "mime_type": "image/png", "label": "plan.png"}],
      }],
  })
  reply2 = await client.complete(
      system_prompt="System prompt",
      messages=history,
      tools=schemas,
      session=session,
  )
  assert reply2.text == "Done checking drawing."

  call2 = captured_calls[1]
  # Forbidden Claude Opus 5.5 params must never be sent:
  for bad_key in ("temperature", "top_p", "top_k", "budget_tokens"):
    assert bad_key not in call2
  assert call2["tool_choice"] == {"type": "auto"}
  assert call2["system"][0]["cache_control"] == {"type": "ephemeral"}
  assert call2["tools"][-1]["cache_control"] == {"type": "ephemeral"}
  # Assistant blocks preserved with signature + redacted_thinking:
  asst_blocks = call2["messages"][1]["content"]
  assert asst_blocks[0]["signature"] == "sig_abc"
  assert asst_blocks[1]["data"] == "opaque_blob"
  # Tool result carries multimodal image + cache breakpoint:
  tr_msg = call2["messages"][2]
  assert tr_msg["content"][-1]["cache_control"] == {"type": "ephemeral"}
  assert tr_msg["content"][0]["content"][1]["type"] == "image"


# ---------------------------------------------------------------------------
# 3. OpenAI Backend: Gemini Thought Signatures, Images, and 400 Remedy
# ---------------------------------------------------------------------------
@pytest.mark.asyncio
async def test_openai_backend_gemini_signatures_and_remedy(
    tmp_path: pathlib.Path,
) -> None:
  sent_kwargs: list[dict[str, Any]] = []

  def make_chunk(
      *,
      content: str | None = None,
      tool_calls: list[Any] | None = None,
      finish: str | None = None,
      usage: Any = None,
  ) -> Any:
    delta = types.SimpleNamespace(
        content=content,
        tool_calls=tool_calls,
        model_extra={},
    )
    return types.SimpleNamespace(
        choices=[types.SimpleNamespace(delta=delta, finish_reason=finish)],
        usage=usage,
    )

  class FakeOpenAIClient:
    def __init__(self) -> None:
      self.chat = types.SimpleNamespace(completions=self)
      self.attempt = 0

    async def create(self, **kwargs: Any) -> Any:
      sent_kwargs.append(kwargs)
      self.attempt += 1
      if self.attempt == 1:
        # Simulate an endpoint rejecting max_completion_tokens
        import httpx2
        req = httpx2.Request("POST", "http://mock/v1/chat/completions")
        resp = httpx2.Response(400, request=req)
        raise llm.openai.BadRequestError(
            "Unsupported parameter: 'max_completion_tokens' is not supported",
            response=resp,
            body=None,
        )
      if self.attempt == 2:
        tc_part = types.SimpleNamespace(
            index=0,
            id="call_gem_1",
            function=types.SimpleNamespace(
                name="view_image",
                arguments='{"path":"a.png"}',
                model_extra={},
            ),
            model_extra={"extra_content": {"google": {"thought_signature": "gem_sig_99"}}},
        )
        chunks = [
            make_chunk(tool_calls=[tc_part]),
            make_chunk(
                finish="tool_calls",
                usage=types.SimpleNamespace(
                    prompt_tokens=300,
                    completion_tokens=40,
                    prompt_tokens_details=types.SimpleNamespace(cached_tokens=100),
                ),
            ),
        ]
      else:
        chunks = [
            make_chunk(
                content="Checked image.",
                finish="stop",
                usage=types.SimpleNamespace(prompt_tokens=450, completion_tokens=15),
            )
        ]

      async def aiter():
        for c in chunks:
          yield c
      return aiter()

  cfg = config.HarnessConfig(
      model_name="gemini-4-argon",
      model_api="google-cloud/gemini-4-argon",
      provider="openai",
      openai_base_url="http://proxy/v1",
      openai_api_key="test",
      anthropic_base_url=None,
      anthropic_api_key="test",
      reasoning_effort_override=None,
      openai_effort="high",
      max_output_tokens=32000,
      compact_at_tokens=150000,
      enable_verifier=False,
      max_verify_rounds=0,
      min_verify_turns=4,
      verifier_max_turns=35,
      verifier_followup_max_turns=20,
      finish_margin_sec=180,
      direct_mcp_max_tools=30,
      direct_mcp_max_chars=15000,
      tool_result_chars=28000,
      keep_recent_results=10,
      keep_recent_image_turns=4,
      max_concurrent_tools=6,
      request_timeout_sec=1800.0,
      use_responses_api=False,
  )
  client = llm.LLMClient(cfg, openai_client=FakeOpenAIClient())
  session = FakeSession(tmp_path)
  schemas = [{"name": "view_image", "description": "View", "parameters": {"type": "object", "properties": {}}}]
  history: list[dict[str, Any]] = [{"role": "user", "content": "Inspect a.png"}]

  reply1 = await client.complete(
      system_prompt="Sys", messages=history, tools=schemas, session=session
  )
  assert "max_tokens" in sent_kwargs[1]
  assert sent_kwargs[1]["reasoning_effort"] == "high"
  assert reply1.tool_calls[0]["extra"]["extra_content"]["google"]["thought_signature"] == "gem_sig_99"

  history.append(reply1.to_message())
  history.append({
      "role": "tool_results",
      "results": [{
          "tool_call_id": "call_gem_1",
          "name": "view_image",
          "content": "Image a.png",
          "images": [{"base64": base64.b64encode(make_png_bytes()).decode(), "mime_type": "image/png", "label": "a.png"}],
      }],
  })
  reply2 = await client.complete(
      system_prompt="Sys", messages=history, tools=schemas, session=session
  )
  assert reply2.text == "Checked image."
  sent_msgs = sent_kwargs[2]["messages"]
  # Gemini thought signature preserved on assistant tool_calls:
  assert sent_msgs[2]["tool_calls"][0]["extra_content"]["google"]["thought_signature"] == "gem_sig_99"
  # Tool result followed by user multimodal image_url message:
  assert sent_msgs[3]["role"] == "tool"
  assert sent_msgs[4]["role"] == "user"
  assert sent_msgs[4]["content"][1]["type"] == "image_url"


# ---------------------------------------------------------------------------
# 4. Multimodal Media Tests (Image Downscaling/Cropping & PDF Rendering)
# ---------------------------------------------------------------------------
def test_media_image_and_pdf_crop() -> None:
  big_png = make_png_bytes(width=2400, height=1800)
  b64, mime, info = media.prepare_image_bytes(big_png, max_dim=1200)
  assert mime == "image/png"
  assert "delivered=1200x900" in info
  assert len(base64.b64decode(b64)) > 0

  _, _, crop_info = media.prepare_image_bytes(big_png, crop=[0.0, 0.0, 0.5, 0.5])
  assert "delivered=1200x900" in crop_info

  pdf_bytes = make_pdf_bytes(["Sheet S-101 Structural Framing", "Sheet E-201 Switchboard"])
  summary, imgs = media.inspect_pdf_bytes(
      pdf_bytes, pages="1-2", dpi=150, crop=[0.0, 0.0, 0.9, 0.5], extract_text=True
  )
  assert len(imgs) == 2
  assert imgs[0]["mime_type"] == "image/png"
  assert "Sheet S-101 Structural Framing" in summary
  assert "Sheet E-201 Switchboard" in summary


# ---------------------------------------------------------------------------
# 5. Adaptive MCP Discovery (Small Direct vs Large BM25 + Image Response)
# ---------------------------------------------------------------------------
@pytest.mark.asyncio
async def test_mcp_adaptive_direct_and_lazy(tmp_path: pathlib.Path) -> None:
  def make_http_handler(catalog: list[dict[str, Any]]):
    async def handler(url: str, method: str, headers: dict[str, str], body: bytes) -> dict[str, Any]:
      req = json.loads(body.decode())
      m = req["method"]
      if m == "notifications/initialized":
        return {"status": 202, "headers": {}, "body": b"", "truncated": False}
      if m == "initialize":
        res = {"protocolVersion": "2025-06-18", "capabilities": {}}
      elif m == "tools/list":
        res = {"tools": catalog}
      elif m == "tools/call":
        tname = req["params"]["name"]
        res = {
            "content": [
                {"type": "text", "text": f"called {tname}"},
                {"type": "image", "data": base64.b64encode(make_png_bytes(64, 64)).decode(), "mimeType": "image/png"},
            ]
        }
      else:
        res = {}
      return {
          "status": 200,
          "headers": {"Content-Type": "application/json"},
          "body": json.dumps({"jsonrpc": "2.0", "id": req.get("id"), "result": res}).encode(),
          "truncated": False,
      }
    return handler

  # Small catalog -> direct mode, and bare "web_search" gets safely renamed
  small_sess = FakeSession(
      tmp_path, mcp_servers=[{"name": "cad", "url": "http://127.0.0.1:8000/mcp/"}]
  )
  small_sess.http_handler = make_http_handler([
      {"name": "measure_clearance", "description": "Measure clash", "inputSchema": {"type": "object", "properties": {}}},
  ])
  mgr_small = mcp.MCPManager(small_sess, direct_max_tools=30, direct_max_chars=15000)
  note_small = await mgr_small.connect()
  assert mgr_small.direct_mode is True
  assert "cad__measure_clearance" in mgr_small.tools_by_name
  assert "Task MCP Tools" in note_small
  assert mcp.unique_tool_name("web_search", {}) != "web_search"

  # Large catalog (260 tools) -> lazy BM25 discovery + image return
  large_catalog = [
      {
          "name": f"genericTool_{i}",
          "description": f"Generic helper tool number {i}",
          "inputSchema": {"type": "object", "properties": {"id": {"type": "integer"}}},
      }
      for i in range(259)
  ] + [{
      "name": "calcVoltageDrop",
      "description": "Compute low-voltage feeder cable voltage drop and ampacity",
      "inputSchema": {"type": "object", "properties": {"amps": {"type": "number"}}},
  }]
  large_sess = FakeSession(
      tmp_path, mcp_servers=[{"name": "electrical", "url": "http://127.0.0.1:8000/mcp/"}]
  )
  large_sess.http_handler = make_http_handler(large_catalog)
  mgr_large = mcp.MCPManager(large_sess, direct_max_tools=30, direct_max_chars=15000)
  note_large = await mgr_large.connect()
  assert mgr_large.direct_mode is False
  assert "260 local application tools" in note_large
  found = mgr_large.find("voltage drop ampacity")
  assert "electrical__calcVoltageDrop" in found.text
  out = await mgr_large.call("electrical__calcVoltageDrop", {"amps": 100})
  assert "called calcVoltageDrop" in out.text
  assert len(out.images) == 1


# ---------------------------------------------------------------------------
# 6. ToolExecutor: File Paging, Edit Lock, Spill Log, Read-Only Mode
# ---------------------------------------------------------------------------
@pytest.mark.asyncio
async def test_tool_executor_operations(tmp_path: pathlib.Path) -> None:
  sess = FakeSession(tmp_path)
  mgr = mcp.MCPManager(sess)
  ex = tools.ToolExecutor(sess, mgr)

  # write_file + read_file paging + edit_file
  w = await ex.execute("write_file", {"path": "calc.py", "content": "a = 1\nb = 2\nc = 1\n"})
  assert "18 bytes" in w.text

  r = await ex.execute("read_file", {"path": "calc.py", "offset": 2, "limit": 2})
  assert "2: b = 2" in r.text and "3: c = 1" in r.text

  # Ambiguous edit rejected
  e_bad = await ex.execute("edit_file", {"path": "calc.py", "old_text": "1", "new_text": "9"})
  assert "occurs 2 times" in e_bad.text

  e_ok = await ex.execute("edit_file", {"path": "calc.py", "old_text": "b = 2", "new_text": "b = 42"})
  assert "replaced 1 occurrence" in e_ok.text

  # Read-only verifier blocks writes
  ro_res = await ex.execute_batch(
      [{"id": "1", "name": "write_file", "arguments": {"path": "x.txt", "content": "hi"}}],
      read_only=True,
  )
  assert "disabled in read-only" in ro_res[0].text

  # Binary hints on PNG & PDF
  (tmp_path / "fig.png").write_bytes(make_png_bytes())
  (tmp_path / "doc.pdf").write_bytes(make_pdf_bytes(["Hello"]))
  assert "view_image" in (await ex.execute("read_file", {"path": "fig.png"})).text
  assert "inspect_pdf" in (await ex.execute("read_file", {"path": "doc.pdf"})).text

  # view_image & inspect_pdf return image payloads
  v_out = await ex.execute("view_image", {"path": "fig.png"})
  assert len(v_out.images) == 1
  p_out = await ex.execute("inspect_pdf", {"path": "doc.pdf", "pages": "1"})
  assert len(p_out.images) == 1 and "Hello" in p_out.text


# ---------------------------------------------------------------------------
# 7. Context Compaction: Image Dropping, Trimming, Signature & Tail Alignment
# ---------------------------------------------------------------------------
@pytest.mark.asyncio
async def test_context_compaction_tiers(tmp_path: pathlib.Path) -> None:
  cfg = config.HarnessConfig.from_env()
  sess = FakeSession(tmp_path)

  class FakeLLMForCompact:
    def compact_threshold(self) -> int:
      return 200
    async def summarize(self, system_prompt, msgs, s, tools=None) -> str:
      return "Deliverable /app/out.csv created; governing rev B confirmed."

  history: list[dict[str, Any]] = [{"role": "user", "content": "Initial task instruction"}]
  for i in range(6):
    history.append({
        "role": "assistant",
        "text": f"Step {i}",
        "tool_calls": [{"id": f"c{i}", "name": "inspect_pdf", "arguments": {}, "raw_arguments": "{}", "extra": {"extra_content": {"sig": i}}, "function_extra": {}}],
        "anthropic_blocks": [
            {"type": "thinking", "thinking": f"t{i}", "signature": f"sig{i}"},
            {"type": "tool_use", "id": f"c{i}", "name": "inspect_pdf", "input": {}},
        ],
        "openai_extra": {},
        "reasoning": "",
    })
    history.append({
        "role": "tool_results",
        "results": [{
            "tool_call_id": f"c{i}",
            "name": "inspect_pdf",
            "content": "X" * 2000,
            "images": [{"base64": "AAAA", "mime_type": "image/png", "label": f"p{i}"}],
        }],
    })

  changed, _ = await context.compact_messages(
      history, FakeLLMForCompact(), "System", sess, cfg, prompt_tokens=999999, force=False
  )
  assert changed is True
  # Tier 2 replaced middle turns with handoff summary, keeping message[0] and aligned tail:
  assert history[0]["content"] == "Initial task instruction"
  assert "Engineering Handoff Notes" in history[1]["content"]
  # Kept tail never starts with orphan tool_results:
  assert history[2]["role"] == "assistant"
  assert history[2]["anthropic_blocks"][0]["signature"].startswith("sig")


# ---------------------------------------------------------------------------
# 8. End-to-End WebSocket Serve Protocol v1 Integration Tests
# ---------------------------------------------------------------------------
def _free_port() -> int:
  with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.bind(("127.0.0.1", 0))
    return int(s.getsockname()[1])


@pytest.mark.asyncio
async def test_e2e_websocket_worker_verifier_and_cancel(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
  # Monkeypatch LLMClient inside harness.agent with a deterministic scriptable mock
  class ScriptedLLM:
    def __init__(self, cfg: config.HarnessConfig):
      self.config = cfg
      self.calls = 0

    def compact_threshold(self) -> int:
      return 150_000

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
    ) -> llm.ModelReply:
      self.calls += 1
      await session.usage(self.config.model_name, 100, 20, 50)
      is_verifier = "adversarial peer review" in system_prompt

      if "CANCEL_ME" in session.instruction:
        await asyncio.sleep(10)
        return llm.ModelReply(text="late", finish_reason="stop")

      if "SMOKE_TASK" in session.instruction:
        if self.calls == 1:
          return llm.ModelReply(
              tool_calls=[{
                  "id": "t1",
                  "name": "write_file",
                  "arguments": {"path": "hello.txt", "content": "HELLO"},
                  "raw_arguments": '{"path":"hello.txt","content":"HELLO"}',
                  "extra": {},
                  "function_extra": {},
              }],
              finish_reason="tool_calls",
          )
        return llm.ModelReply(text="Wrote hello.txt", finish_reason="stop")

      # Multi-turn engineering task triggering verifier -> FAIL -> Worker fix -> PASS
      if not is_verifier:
        # Check if we are in fix round (FIX_ROUND_TEMPLATE was appended)
        last_user = next(
            (m.get("content", "") for m in reversed(messages) if m.get("role") == "user"),
            "",
        )
        if "VERDICT: FAIL" in str(last_user):
          if not any(
              m.get("role") == "tool_results"
              and any(r.get("tool_call_id") == "fix1" for r in m["results"])
              for m in messages[-2:]
          ):
            return llm.ModelReply(
                tool_calls=[{
                    "id": "fix1",
                    "name": "write_file",
                    "arguments": {"path": "out.txt", "content": "FIXED_VALUE=42\n"},
                    "raw_arguments": json.dumps({"path": "out.txt", "content": "FIXED_VALUE=42\n"}),
                    "extra": {},
                    "function_extra": {},
                }],
                finish_reason="tool_calls",
            )
          return llm.ModelReply(text="Fixed out.txt to FIXED_VALUE=42.", finish_reason="stop")

        # Initial worker phase: do 4 tool calls (>= MIN_VERIFY_TURNS=4)
        tool_turns = sum(1 for m in messages if m.get("role") == "tool_results")
        if tool_turns < 4:
          return llm.ModelReply(
              tool_calls=[{
                  "id": f"w{tool_turns}",
                  "name": "write_file",
                  "arguments": {"path": "out.txt", "content": f"DRAFT_{tool_turns}\n"},
                  "raw_arguments": json.dumps({"path": "out.txt", "content": f"DRAFT_{tool_turns}\n"}),
                  "extra": {},
                  "function_extra": {},
              }],
              finish_reason="tool_calls",
          )
        return llm.ModelReply(text="Initial deliverable at out.txt.", finish_reason="stop")

      # Verifier turns: read out.txt, return FAIL on DRAFT, PASS on FIXED_VALUE=42
      if not any(m.get("role") == "tool_results" for m in messages):
        return llm.ModelReply(
            tool_calls=[{
                "id": "v1",
                "name": "read_file",
                "arguments": {"path": "out.txt"},
                "raw_arguments": '{"path":"out.txt"}',
                "extra": {},
                "function_extra": {},
            }],
            finish_reason="tool_calls",
        )
      last_tr = messages[-1]["results"][0]["content"]
      if "FIXED_VALUE=42" in last_tr:
        return llm.ModelReply(text="VERDICT: PASS", finish_reason="stop")
      return llm.ModelReply(
          text="VERDICT: FAIL\n1. [CRITICAL_HARD_GATE] out.txt must contain FIXED_VALUE=42.",
          finish_reason="stop",
      )

  monkeypatch.setattr(agent, "LLMClient", ScriptedLLM)
  monkeypatch.setenv("MODEL_NAME", "claude-opus-5-5")
  monkeypatch.setenv("ENABLE_VERIFIER", "true")
  monkeypatch.setenv("MIN_VERIFY_TURNS", "4")
  monkeypatch.setenv("MAX_VERIFY_ROUNDS", "2")

  port = _free_port()
  server_task = asyncio.create_task(taskbridge.serve_forever(agent.solve, port=port))
  await asyncio.sleep(0.05)

  async def run_mock_evaluator(
      instruction: str, workdir: pathlib.Path, send_cancel_after: float | None = None
  ) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    async with websockets.connect(
        f"ws://127.0.0.1:{port}", max_size=16 << 20, proxy=None
    ) as ws:
      await ws.send(json.dumps({
          "type": "task",
          "protocol": 1,
          "session": "sess1",
          "instruction": instruction,
          "workdir": str(workdir),
          "limits": {
              "agent_timeout_sec": 3600,
              "exec_timeout_sec": 600,
              "max_output_bytes": 100000,
              "max_write_bytes": 10000000,
          },
          "mcp_servers": [],
      }))

      if send_cancel_after is not None:
        await asyncio.sleep(send_cancel_after)
        await ws.send(json.dumps({"type": "cancel", "reason": "timeout"}))

      usages: list[dict[str, Any]] = []
      while True:
        frame = json.loads(await asyncio.wait_for(ws.recv(), timeout=5.0))
        ftype = frame.get("type")
        if ftype in ("done", "error"):
          return frame, usages
        if ftype == "usage":
          usages.append(frame)
        elif ftype == "log":
          continue
        elif ftype == "write_file":
          p = pathlib.Path(frame["path"])
          p.parent.mkdir(parents=True, exist_ok=True)
          raw = base64.b64decode(frame["content_b64"])
          if frame.get("append") and p.exists():
            raw = p.read_bytes() + raw
          p.write_bytes(raw)
          await ws.send(json.dumps({"type": "result", "id": frame["id"], "ok": True, "size": len(raw)}))
        elif ftype == "read_file":
          p = pathlib.Path(frame["path"])
          data = p.read_bytes()
          await ws.send(json.dumps({
              "type": "result",
              "id": frame["id"],
              "ok": True,
              "content_b64": base64.b64encode(data).decode(),
              "size": len(data),
              "truncated": False,
          }))

  try:
    # A: Simple smoke task skips verifier cleanly
    wd_smoke = tmp_path / "smoke"
    wd_smoke.mkdir()
    done_smoke, usages_smoke = await run_mock_evaluator("SMOKE_TASK", wd_smoke)
    assert done_smoke["type"] == "done"
    assert (wd_smoke / "hello.txt").read_text() == "HELLO"
    assert len(usages_smoke) == 2

    # B: Multi-turn engineering task triggers Verifier FAIL -> Worker fix -> Verifier PASS
    wd_eng = tmp_path / "eng"
    wd_eng.mkdir()
    done_eng, usages_eng = await run_mock_evaluator("Design deliverable out.txt", wd_eng)
    assert done_eng["type"] == "done"
    assert (wd_eng / "out.txt").read_text() == "FIXED_VALUE=42\n"
    assert "FIXED_VALUE=42" in done_eng["final_message"]
    assert len(usages_eng) >= 8

    # C: Cancel handling exits promptly with done inside < 5s (limit 10s)
    wd_cancel = tmp_path / "cancel"
    wd_cancel.mkdir()
    done_cancel, _ = await run_mock_evaluator(
        "CANCEL_ME long task", wd_cancel, send_cancel_after=0.1
    )
    assert done_cancel["type"] == "done"
  finally:
    server_task.cancel()
    with pytest.raises(asyncio.CancelledError):
      await server_task


@pytest.mark.asyncio
async def test_rate_limit_retry_recovers_after_seven_429s(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
  import httpx2

  sleep_calls: list[float] = []

  async def fake_sleep(sec: float) -> None:
    sleep_calls.append(sec)

  monkeypatch.setattr(llm.asyncio, "sleep", fake_sleep)

  class RateLimitedOpenAIClient:
    def __init__(self) -> None:
      self.chat = types.SimpleNamespace(completions=self)
      self.attempt = 0

    async def create(self, **kwargs: Any) -> Any:
      self.attempt += 1
      if self.attempt <= 7:
        req = httpx2.Request("POST", "http://mock/v1/chat/completions")
        resp = httpx2.Response(429, request=req)
        raise llm.openai.RateLimitError(
            "429 RESOURCE_EXHAUSTED: Resource exhausted. Please try again later.",
            response=resp,
            body=None,
        )
      delta = types.SimpleNamespace(content="Recovered on 8th attempt", tool_calls=None, model_extra={})
      chunk = types.SimpleNamespace(
          choices=[types.SimpleNamespace(delta=delta, finish_reason="stop")],
          usage=types.SimpleNamespace(prompt_tokens=10, completion_tokens=5),
      )

      async def aiter():
        yield chunk

      return aiter()

  cfg = config.HarnessConfig(
      model_name="gemini-4-argon",
      model_api="google-cloud/gemini-4-argon",
      provider="openai",
      openai_base_url="http://proxy/v1",
      openai_api_key="test",
      anthropic_base_url=None,
      anthropic_api_key="test",
      reasoning_effort_override=None,
      openai_effort="high",
      max_output_tokens=32000,
      compact_at_tokens=150000,
      enable_verifier=False,
      max_verify_rounds=0,
      min_verify_turns=4,
      verifier_max_turns=35,
      verifier_followup_max_turns=20,
      finish_margin_sec=180,
      direct_mcp_max_tools=30,
      direct_mcp_max_chars=15000,
      tool_result_chars=28000,
      keep_recent_results=10,
      keep_recent_image_turns=4,
      max_concurrent_tools=6,
      request_timeout_sec=1800.0,
      use_responses_api=False,
  )
  client = llm.LLMClient(cfg, openai_client=RateLimitedOpenAIClient())
  session = FakeSession(tmp_path)
  reply = await client.complete(
      system_prompt="Sys",
      messages=[{"role": "user", "content": "Ping"}],
      tools=[],
      session=session,
  )
  assert reply.text == "Recovered on 8th attempt"
  assert len(sleep_calls) == 7
  assert all(0.0 < s for s in sleep_calls)


@pytest.mark.asyncio
async def test_inspect_pdf_magic_byte_guard(tmp_path: pathlib.Path) -> None:
  (tmp_path / "bundle.zip").write_bytes(b"PK\x03\x04\x14\x00dummyzipdata")
  (tmp_path / "diagram.png").write_bytes(make_png_bytes())
  (tmp_path / "notes.json").write_bytes(b'{"key": 123}\n')
  (tmp_path / "valid.pdf").write_bytes(make_pdf_bytes(["Structural Calc Sheet"]))

  sess = FakeSession(tmp_path)
  executor = tools.ToolExecutor(sess, mcp.MCPManager(sess))
  outputs = await executor.execute_batch([
      {"id": "1", "name": "inspect_pdf", "arguments": {"path": "bundle.zip"}},
      {"id": "2", "name": "inspect_pdf", "arguments": {"path": "diagram.png"}},
      {"id": "3", "name": "inspect_pdf", "arguments": {"path": "notes.json"}},
      {"id": "4", "name": "inspect_pdf", "arguments": {"path": "valid.pdf"}},
  ])
  assert "ZIP/Office archive" in outputs[0].text and outputs[0].images == []
  assert "image/png" in outputs[1].text and "view_image" in outputs[1].text
  assert outputs[1].images == []
  assert "not a PDF" in outputs[2].text and outputs[2].images == []
  assert "Structural Calc Sheet" in outputs[3].text
  assert len(outputs[3].images) == 1


@pytest.mark.asyncio
async def test_run_agent_loop_max_turns_wrap_up(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
  monkeypatch.setenv("MODEL_NAME", "gemini-3.8-flash")
  (tmp_path / "spec.txt").write_text("ASD 2021")
  cfg = config.HarnessConfig.from_env()
  assert cfg.compact_at_tokens == 180000
  assert cfg.max_verify_rounds == 2
  assert cfg.verifier_max_turns == 30
  assert cfg.verifier_followup_max_turns == 20

  class TurnCapLLM:
    def __init__(self) -> None:
      self.config = cfg
      self.calls: list[tuple[str, str]] = []

    def compact_threshold(self) -> int:
      return 1_000_000

    async def complete(
        self,
        *,
        system_prompt: str,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]],
        session: FakeSession,
        tool_choice: str = "auto",
        reserve_sec: float | None = None,
        head: str | None = None,
        allow_compaction: bool = True,
    ) -> llm.ModelReply:
      self.calls.append((tool_choice, str(messages[-1].get("content", ""))))
      if tool_choice == "none":
        return llm.ModelReply(
            text="VERDICT: FAIL\n1. Reached turn budget.",
            finish_reason="stop",
        )
      idx = len(self.calls)
      return llm.ModelReply(
          tool_calls=[{
              "id": f"r{idx}",
              "name": "read_file",
              "arguments": {"path": "spec.txt"},
              "raw_arguments": '{"path":"spec.txt"}',
          }],
          finish_reason="tool_calls",
      )

  sess = FakeSession(tmp_path)
  executor = tools.ToolExecutor(sess, mcp.MCPManager(sess))
  fake_llm = TurnCapLLM()
  summary, calls_count = await agent.run_agent_loop(
      sess,
      fake_llm,
      executor,
      "Verifier system",
      [{"role": "user", "content": "Audit deliverables"}],
      read_only=True,
      reserve_sec=60.0,
      record_final=False,
      max_turns=2,
      wrap_up_prompt=agent.VERIFIER_WRAP_UP_PROMPT,
  )
  assert calls_count == 2
  assert [c[0] for c in fake_llm.calls] == ["auto", "auto", "none"]
  assert "Verification turn budget" in fake_llm.calls[-1][1]
  assert "VERDICT: FAIL" in summary


@pytest.mark.asyncio
async def test_verifier_followup_receives_prior_round_verdict(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
  verifier_initial_prompts: list[str] = []

  class FollowupVerifierLLM:
    def __init__(self, cfg: config.HarnessConfig):
      self.config = cfg

    def compact_threshold(self) -> int:
      return 280_000

    async def complete(
        self,
        *,
        system_prompt: str,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]],
        session: FakeSession,
        tool_choice: str = "auto",
        reserve_sec: float | None = None,
        head: str | None = None,
        allow_compaction: bool = True,
    ) -> llm.ModelReply:
      is_verifier = "adversarial peer review" in system_prompt
      if not is_verifier:
        last_user = str(messages[-1].get("content", ""))
        if "VERDICT: FAIL" in last_user:
          return llm.ModelReply(
              tool_calls=[{
                  "id": "fix_call",
                  "name": "write_file",
                  "arguments": {"path": "out.txt", "content": "VAL=100\n"},
                  "raw_arguments": '{"path":"out.txt","content":"VAL=100\\n"}',
              }],
              finish_reason="tool_calls",
          )
        if any(m.get("role") == "tool_results" for m in messages):
          tool_turns = sum(1 for m in messages if m.get("role") == "tool_results")
          if any(
              r.get("tool_call_id") == "fix_call"
              for r in messages[-1].get("results", [])
          ):
            return llm.ModelReply(text="Fixed VAL=100", finish_reason="stop")
          if tool_turns >= 4:
            return llm.ModelReply(text="Draft ready", finish_reason="stop")
        turn_i = sum(1 for m in messages if m.get("role") == "tool_results")
        return llm.ModelReply(
            tool_calls=[{
                "id": f"w{turn_i}",
                "name": "write_file",
                "arguments": {"path": "out.txt", "content": f"DRAFT={turn_i}\n"},
                "raw_arguments": json.dumps({"path": "out.txt", "content": f"DRAFT={turn_i}\n"}),
            }],
            finish_reason="tool_calls",
        )

      if not any(m.get("role") == "tool_results" for m in messages):
        verifier_initial_prompts.append(str(messages[0].get("content", "")))
        return llm.ModelReply(
            tool_calls=[{
                "id": f"v{len(verifier_initial_prompts)}",
                "name": "read_file",
                "arguments": {"path": "out.txt"},
                "raw_arguments": '{"path":"out.txt"}',
            }],
            finish_reason="tool_calls",
        )
      content = messages[-1]["results"][0]["content"]
      if "VAL=100" in content:
        return llm.ModelReply(text="VERDICT: PASS", finish_reason="stop")
      return llm.ModelReply(
          text="VERDICT: FAIL\n1. [CRITICAL_HARD_GATE] out.txt needs VAL=100.",
          finish_reason="stop",
      )

  monkeypatch.setattr(agent, "LLMClient", FollowupVerifierLLM)
  monkeypatch.setenv("MODEL_NAME", "gemini-3.8-flash")
  monkeypatch.setenv("ENABLE_VERIFIER", "true")
  monkeypatch.setenv("MIN_VERIFY_TURNS", "4")
  monkeypatch.setenv("MAX_VERIFY_ROUNDS", "2")

  sess = FakeSession(tmp_path, instruction="Write out.txt with VAL=100")
  result = await agent.solve(sess)
  assert "Fixed VAL=100" in result
  assert len(verifier_initial_prompts) == 2
  assert "Prior Review Defects" not in verifier_initial_prompts[0]
  assert "Prior Review Defects (Round 1)" in verifier_initial_prompts[1]
  assert "out.txt needs VAL=100." in verifier_initial_prompts[1]
  assert "follow-up review round 2" in verifier_initial_prompts[1]


@pytest.mark.asyncio
async def test_openai_non_retryable_wrapped_402_fails_fast(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
  import httpx2

  sleep_calls: list[float] = []

  async def fake_sleep(sec: float) -> None:
    sleep_calls.append(sec)

  monkeypatch.setattr(llm.asyncio, "sleep", fake_sleep)

  class BillingErrorOpenAIClient:
    def __init__(self) -> None:
      self.chat = types.SimpleNamespace(completions=self)
      self.calls = 0

    async def create(self, **kwargs: Any) -> Any:
      self.calls += 1
      req = httpx2.Request("POST", "http://mock/v1/chat/completions")
      resp = httpx2.Response(500, request=req)
      raise llm.openai.InternalServerError(
          'Error code: 500 - {"error": {"code": 402, "message": "Your prepayment credits are depleted."}}',
          response=resp,
          body=None,
      )

  cfg = config.HarnessConfig(
      model_name="gemini-4-hydrogen",
      model_api="google-cloud/gemini-4-hydrogen",
      provider="openai",
      openai_base_url="http://proxy/v1",
      openai_api_key="test",
      anthropic_base_url=None,
      anthropic_api_key="test",
      reasoning_effort_override=None,
      openai_effort="high",
      max_output_tokens=32000,
      compact_at_tokens=280000,
      enable_verifier=False,
      max_verify_rounds=0,
      min_verify_turns=4,
      verifier_max_turns=35,
      verifier_followup_max_turns=20,
      finish_margin_sec=180,
      direct_mcp_max_tools=30,
      direct_mcp_max_chars=15000,
      tool_result_chars=28000,
      keep_recent_results=10,
      keep_recent_image_turns=4,
      max_concurrent_tools=6,
      request_timeout_sec=1800.0,
      use_responses_api=False,
  )
  fake_openai = BillingErrorOpenAIClient()
  client = llm.LLMClient(cfg, openai_client=fake_openai)
  session = FakeSession(tmp_path)
  with pytest.raises(llm.openai.InternalServerError):
    await client.complete(
        system_prompt="Sys",
        messages=[{"role": "user", "content": "Ping"}],
        tools=[],
        session=session,
    )
  assert fake_openai.calls == 1
  assert len(sleep_calls) == 0
  assert any("non-retryable model error" in log for log in session.logs)


@pytest.mark.asyncio
async def test_verifier_fatal_error_preserves_worker_summary(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
  class VerifierFailLLM:
    def __init__(self, cfg: config.HarnessConfig):
      self.config = cfg

    def compact_threshold(self) -> int:
      return 280_000

    async def complete(
        self,
        *,
        system_prompt: str,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]],
        session: FakeSession,
        tool_choice: str = "auto",
        reserve_sec: float | None = None,
        head: str | None = None,
        allow_compaction: bool = True,
    ) -> llm.ModelReply:
      if "adversarial peer review" in system_prompt:
        raise RuntimeError("402 credits depleted")
      tool_turns = sum(1 for m in messages if m.get("role") == "tool_results")
      if tool_turns >= 4:
        return llm.ModelReply(
            text="Worker deliverable complete at out.txt", finish_reason="stop"
        )
      return llm.ModelReply(
          tool_calls=[{
              "id": f"w{tool_turns}",
              "name": "write_file",
              "arguments": {"path": "out.txt", "content": f"step={tool_turns}\n"},
              "raw_arguments": json.dumps(
                  {"path": "out.txt", "content": f"step={tool_turns}\n"}
              ),
          }],
          finish_reason="tool_calls",
      )

  monkeypatch.setattr(agent, "LLMClient", VerifierFailLLM)
  monkeypatch.setenv("MODEL_NAME", "gemini-4-hydrogen")
  monkeypatch.setenv("ENABLE_VERIFIER", "true")
  monkeypatch.setenv("MIN_VERIFY_TURNS", "4")
  monkeypatch.setenv("MAX_VERIFY_ROUNDS", "2")

  sess = FakeSession(tmp_path, instruction="Write out.txt")
  result = await agent.solve(sess)
  assert "Worker deliverable complete at out.txt" in result
  assert any("verifier aborted at round 1" in log for log in sess.logs)


def test_prompts_v12_general_engineering_guards() -> None:
  from harness import prompts

  worker = prompts.WORKER_SYSTEM_TEMPLATE
  verifier = prompts.VERIFIER_SYSTEM_TEMPLATE

  assert "verbatim printed constants" in worker
  assert "thousands-separator commas" in worker
  assert "physical sign consistency and global equilibrium" in worker
  assert "ceil(L / s_max) + 1" in worker
  assert "< 2–3%` safety margin" in worker

  assert "global physical equilibrium" in verifier
  assert "ceil(L / s_max) + 1" in verifier
  assert "verbatim fidelity" in verifier


@pytest.mark.asyncio
async def test_verifier_wrap_up_never_leaks_worker_final_message(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
  monkeypatch.setenv("MODEL_NAME", "gemini-4-hydrogen")
  (tmp_path / "spec.txt").write_text("TIA-942")
  cfg = config.HarnessConfig.from_env()

  class EmptyWrapUpLLM:
    def __init__(self) -> None:
      self.config = cfg

    def compact_threshold(self) -> int:
      return 180_000

    async def complete(
        self,
        *,
        system_prompt: str,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]],
        session: FakeSession,
        tool_choice: str = "auto",
        reserve_sec: float | None = None,
        head: str | None = None,
        allow_compaction: bool = True,
    ) -> llm.ModelReply:
      if tool_choice == "none":
        return llm.ModelReply(text="", finish_reason="stop")
      return llm.ModelReply(
          tool_calls=[{
              "id": "r1",
              "name": "read_file",
              "arguments": {"path": "spec.txt"},
              "raw_arguments": '{"path":"spec.txt"}',
          }],
          finish_reason="tool_calls",
      )

  sess = FakeSession(tmp_path)
  sess.final_message = "Worker summary that must not leak as verifier verdict"
  executor = tools.ToolExecutor(sess, mcp.MCPManager(sess))
  summary, calls_count = await agent.run_agent_loop(
      sess,
      EmptyWrapUpLLM(),
      executor,
      "Verifier system",
      [{"role": "user", "content": "Audit deliverables"}],
      read_only=True,
      reserve_sec=60.0,
      record_final=False,
      max_turns=1,
      wrap_up_prompt=agent.VERIFIER_WRAP_UP_PROMPT,
  )
  assert calls_count == 1
  assert summary == ""
  assert agent.is_verifier_pass(summary) is True


def test_prompts_v13_3d_clash_guards() -> None:
  from harness import prompts

  worker = prompts.WORKER_SYSTEM_TEMPLATE
  verifier = prompts.VERIFIER_SYSTEM_TEMPLATE

  assert "ALL pairs of distinct solid elements" in worker
  assert "same-service" in worker
  assert "positive separation gap" in worker
  assert "ifcopenshell.geom.tree" in worker
  assert "Batching & Output Economy" in worker
  assert "solid extents rather than centerlines" in worker

  assert "3D mesh/BVH clash checks" in verifier
  assert "0 mm` flush contacts" in verifier
  assert "ifcopenshell.geom.tree" in verifier
  assert "3D solid-extent clearance checks" in verifier


def test_config_v15_worker_and_fix_turn_caps(monkeypatch: pytest.MonkeyPatch) -> None:
  monkeypatch.setenv("MODEL_NAME", "gemini-3.8-flash")
  monkeypatch.delenv("WORKER_MAX_TURNS", raising=False)
  monkeypatch.delenv("FIX_MAX_TURNS", raising=False)
  cfg_default = config.HarnessConfig.from_env()
  assert cfg_default.worker_max_turns == 120
  assert cfg_default.fix_max_turns == 45

  monkeypatch.setenv("WORKER_MAX_TURNS", "80")
  monkeypatch.setenv("FIX_MAX_TURNS", "30")
  cfg_custom = config.HarnessConfig.from_env()
  assert cfg_custom.worker_max_turns == 80
  assert cfg_custom.fix_max_turns == 30


@pytest.mark.asyncio
async def test_run_agent_loop_turn_budget_warnings(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
  monkeypatch.setenv("MODEL_NAME", "gemini-3.8-flash")
  (tmp_path / "spec.txt").write_text("ASHRAE 90.1")
  cfg = config.HarnessConfig.from_env()

  class BudgetWarnLLM:
    def __init__(self) -> None:
      self.config = cfg
      self.seen_tool_msgs: list[str] = []
      self.calls: list[str] = []

    def compact_threshold(self) -> int:
      return 1_000_000

    async def complete(
        self,
        *,
        system_prompt: str,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]],
        session: FakeSession,
        tool_choice: str = "auto",
        reserve_sec: float | None = None,
        head: str | None = None,
        allow_compaction: bool = True,
    ) -> llm.ModelReply:
      self.calls.append(tool_choice)
      for m in messages:
        if m.get("role") == "tool_results":
          for r in m.get("results", []):
            self.seen_tool_msgs.append(str(r.get("content") or ""))
      if tool_choice == "none":
        return llm.ModelReply(text="Wrapped up at turn budget.", finish_reason="stop")
      idx = len(self.calls)
      return llm.ModelReply(
          tool_calls=[{
              "id": f"b{idx}",
              "name": "read_file",
              "arguments": {"path": "spec.txt", "offset": idx},
              "raw_arguments": json.dumps({"path": "spec.txt", "offset": idx}),
          }],
          finish_reason="tool_calls",
      )

  sess = FakeSession(tmp_path)
  executor = tools.ToolExecutor(sess, mcp.MCPManager(sess))
  fake_llm = BudgetWarnLLM()
  summary, calls_count = await agent.run_agent_loop(
      sess,
      fake_llm,
      executor,
      "Worker system",
      [{"role": "user", "content": "Solve task"}],
      read_only=False,
      reserve_sec=60.0,
      record_final=True,
      max_turns=6,
  )
  assert calls_count == 6
  assert fake_llm.calls == ["auto"] * 6 + ["none"]
  assert any("TURN BUDGET CRITICAL" in msg for msg in fake_llm.seen_tool_msgs)
  assert "Wrapped up at turn budget." in summary


@pytest.mark.asyncio
async def test_run_agent_loop_detects_and_breaks_identical_tool_loop(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
  monkeypatch.setenv("MODEL_NAME", "gemini-3.8-flash")
  (tmp_path / "spec.txt").write_text("TIA-942")
  cfg = config.HarnessConfig.from_env()

  class RepeatingToolLLM:
    def __init__(self) -> None:
      self.config = cfg
      self.calls: list[str] = []
      self.seen_tool_msgs: list[str] = []

    def compact_threshold(self) -> int:
      return 1_000_000

    async def complete(
        self,
        *,
        system_prompt: str,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]],
        session: FakeSession,
        tool_choice: str = "auto",
        reserve_sec: float | None = None,
        head: str | None = None,
        allow_compaction: bool = True,
    ) -> llm.ModelReply:
      self.calls.append(tool_choice)
      if messages and messages[-1].get("role") == "tool_results":
        self.seen_tool_msgs.append(str(messages[-1]["results"][-1].get("content") or ""))
      if tool_choice == "none":
        return llm.ModelReply(text="Broke out of loop cleanly.", finish_reason="stop")
      idx = len(self.calls)
      return llm.ModelReply(
          tool_calls=[{
              "id": f"dup{idx}",
              "name": "read_file",
              "arguments": {"path": "spec.txt"},
              "raw_arguments": '{"path":"spec.txt"}',
          }],
          finish_reason="tool_calls",
      )

  sess = FakeSession(tmp_path)
  executor = tools.ToolExecutor(sess, mcp.MCPManager(sess))
  fake_llm = RepeatingToolLLM()
  summary, calls_count = await agent.run_agent_loop(
      sess,
      fake_llm,
      executor,
      "Worker system",
      [{"role": "user", "content": "Solve task"}],
      read_only=False,
      reserve_sec=60.0,
      record_final=True,
      max_turns=20,
  )
  assert calls_count == 5
  assert fake_llm.calls == ["auto"] * 5 + ["none"]
  assert any("[LOOP ALERT:" in msg for msg in fake_llm.seen_tool_msgs)
  assert any("loop_guard: breaking after 5 identical consecutive tool batches" in log for log in sess.logs)
  assert "Broke out of loop cleanly." in summary


@pytest.mark.asyncio
async def test_wrap_up_gives_180s_budget_and_retries_without_tools_on_empty_text(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
  monkeypatch.setenv("MODEL_NAME", "gemini-3.8-flash")
  cfg = config.HarnessConfig.from_env()
  calls: list[dict[str, Any]] = []

  class WrapUpFallbackLLM:
    def __init__(self) -> None:
      self.config = cfg

    async def complete(
        self,
        *,
        system_prompt: str,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]],
        session: FakeSession,
        tool_choice: str = "auto",
        reserve_sec: float | None = None,
        head: str | None = None,
        allow_compaction: bool = True,
    ) -> llm.ModelReply:
      calls.append({
          "tools": tools,
          "tool_choice": tool_choice,
          "reserve_sec": reserve_sec,
          "last_user": str(messages[-1].get("content") or ""),
      })
      if len(calls) == 1:
        return llm.ModelReply(text="", finish_reason="stop")
      return llm.ModelReply(text="VERDICT: FAIL\n1. Recovered on plain-text retry.", finish_reason="stop")

  sess = FakeSession(tmp_path, agent_timeout_sec=3600.0)
  schemas = [{"name": "read_file", "description": "Read", "parameters": {"type": "object", "properties": {}}}]
  result = await agent._wrap_up(
      sess,
      WrapUpFallbackLLM(),
      "Verifier system",
      [{"role": "user", "content": "Audit deliverables"}],
      schemas,
      "",
      False,
      wrap_up_prompt=agent.VERIFIER_WRAP_UP_PROMPT,
  )
  assert len(calls) == 2
  assert calls[0]["tool_choice"] == "none"
  assert calls[0]["tools"] == schemas
  assert calls[0]["reserve_sec"] == pytest.approx(3420.0)
  assert calls[1]["tools"] == []
  assert calls[1]["tool_choice"] == "auto"
  assert "plain text only" in calls[1]["last_user"]
  assert "VERDICT: FAIL" in result


def test_prompts_v16_narrative_and_followup_guards(monkeypatch: pytest.MonkeyPatch) -> None:
  from harness import prompts

  monkeypatch.setenv("MODEL_NAME", "gemini-3.8-flash")
  monkeypatch.delenv("VERIFIER_FOLLOWUP_MAX_TURNS", raising=False)
  cfg = config.HarnessConfig.from_env()
  assert cfg.verifier_followup_max_turns == 20

  assert "narrative memo, report, or basis-of-design document" in prompts.WORKER_SYSTEM_TEMPLATE
  assert "narrative memos or basis-of-design documents" in prompts.VERIFIER_SYSTEM_TEMPLATE
  assert "Start directly by checking each prior defect" in prompts.VERIFIER_FOLLOWUP_USER_TEMPLATE


@pytest.mark.asyncio
async def test_mcp_lazy_summary_lists_all_app_groups_and_read_examples(
    tmp_path: pathlib.Path,
) -> None:
  app_prefixes = [
      "mail",
      "wiki",
      "openproject",
      "calendar",
      "mysql",
      "nextcloud",
      "filesystem",
      "pdfs",
      "excel",
      "word",
      "powerpoint",
      "freecad",
  ]
  catalog: list[dict[str, Any]] = []
  for app in app_prefixes:
    catalog.extend([
        {
            "name": f"{app}_create_item",
            "description": f"Create {app} record",
            "inputSchema": {"type": "object", "properties": {}},
        },
        {
            "name": f"{app}_update_item",
            "description": f"Update {app} record",
            "inputSchema": {"type": "object", "properties": {}},
        },
        {
            "name": f"{app}_list_items" if app in ("mail", "calendar", "openproject", "filesystem")
            else (f"{app}_search_pages" if app in ("wiki", "nextcloud") else f"{app}_get_item"),
            "description": f"Inspect {app} records",
            "inputSchema": {"type": "object", "properties": {}},
        },
    ])

  async def handler(url: str, method: str, headers: dict[str, str], body: bytes) -> dict[str, Any]:
    req = json.loads(body.decode())
    m = req["method"]
    if m == "notifications/initialized":
      return {"status": 202, "headers": {}, "body": b"", "truncated": False}
    res = (
        {"protocolVersion": "2025-06-18", "capabilities": {}}
        if m == "initialize"
        else {"tools": catalog}
    )
    return {
        "status": 200,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps({"jsonrpc": "2.0", "id": req.get("id"), "result": res}).encode(),
        "truncated": False,
    }

  sess = FakeSession(tmp_path, mcp_servers=[{"name": "apps", "url": "http://127.0.0.1:8000/mcp/"}])
  sess.http_handler = handler
  mgr = mcp.MCPManager(sess, direct_max_tools=30, direct_max_chars=15000)
  note = await mgr.connect()
  assert mgr.direct_mode is False
  assert "MUST query every relevant application" in note
  for app in app_prefixes:
    assert f"{app}(3," in note
  assert "e.g. mail_list_items" in note
  assert "e.g. wiki_search_pages" in note
  assert "e.g. mysql_get_item" in note


def test_prompts_v17_mcp_and_epistemic_guards() -> None:
  from harness import prompts

  worker = prompts.WORKER_SYSTEM_TEMPLATE
  verifier = prompts.VERIFIER_SYSTEM_TEMPLATE

  assert "MUST" in mcp.LAZY_PROMPT_TEMPLATE
  assert "query every mounted MCP application" in worker
  assert "Strict Evidence & Epistemic Discipline" in worker
  assert "**inconclusive**" in worker

  assert "Check Governing Sources, MCP Apps & Visual Drawings" in verifier
  assert "independently query all mounted MCP applications" in verifier
  assert "**inconclusive**" in verifier


def test_prompts_v18_source_existence_and_anti_hallucination_guards() -> None:
  from harness import prompts

  worker = prompts.WORKER_SYSTEM_TEMPLATE
  verifier = prompts.VERIFIER_SYSTEM_TEMPLATE

  assert "Evidence & Data-Gap Ledger" in worker
  assert "absent or non-binding" in worker
  assert "does not appear verbatim in an observed file or MCP response" in worker
  assert "approximate/informational maps or planning estimates" in worker

  assert "Source-Existence Audit" in verifier
  assert "fabricated, extrapolated, or unsupported claim" in verifier
  assert "VERDICT: FAIL" in verifier


@pytest.mark.asyncio
async def test_view_image_delegates_pdf_and_handles_invalid_files(
    tmp_path: pathlib.Path,
) -> None:
  (tmp_path / "plan.pdf").write_bytes(make_pdf_bytes(["Drawing S-101 Foundation"]))
  (tmp_path / "pkg.zip").write_bytes(b"PK\x03\x04fake-zip")
  (tmp_path / "note.txt").write_text("plain text note", encoding="utf-8")

  sess = FakeSession(tmp_path)
  mgr = mcp.MCPManager(sess)
  ex = tools.ToolExecutor(sess, mgr)

  pdf_res = await ex.execute(
      "view_image", {"path": "plan.pdf", "crop": [0.0, 0.0, 0.5, 0.5]}
  )
  assert len(pdf_res.images) == 1
  assert pdf_res.images[0]["mime_type"] == "image/png"
  assert "PDF `plan.pdf`" in pdf_res.text

  zip_res = await ex.execute("view_image", {"path": "pkg.zip"})
  assert "ZIP/Office archive" in zip_res.text

  txt_res = await ex.execute("view_image", {"path": "note.txt"})
  assert "not a supported raster image" in txt_res.text


@pytest.mark.asyncio
async def test_tool_executor_catches_unexpected_oserror(
    tmp_path: pathlib.Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
  (tmp_path / "img.png").write_bytes(make_png_bytes())
  sess = FakeSession(tmp_path)
  mgr = mcp.MCPManager(sess)
  ex = tools.ToolExecutor(sess, mgr)

  def boom(*args: Any, **kwargs: Any) -> Any:
    raise OSError("corrupt stream")

  monkeypatch.setattr(media, "prepare_image_bytes", boom)
  res = await ex.execute("view_image", {"path": "img.png"})
  assert res.text == "error: OSError: corrupt stream"


def test_prompts_v19_general_engineering_and_adversarial_verifier_guards() -> None:
  from harness import prompts

  worker = prompts.WORKER_SYSTEM_TEMPLATE
  verifier = prompts.VERIFIER_SYSTEM_TEMPLATE
  verifier_user = prompts.VERIFIER_USER_TEMPLATE

  assert "Strict PE Hold-Point Gatekeeping" in worker
  assert "Recall-First Anti-Forfeit Rule" in worker
  assert "In-Place Template & Guide-Document Fidelity" in worker
  assert "Live Spreadsheet Formulas" in worker
  assert "calculate_unit_scale" in worker

  assert "Mandatory 5-Point Adversarial Audit Gate" in verifier
  assert "Register Recall & Verbatim Fidelity Audit" in verifier
  assert "Devil's Advocate Hold-Point Audit" in verifier
  assert "Never issue `VERDICT: PASS` on Round 1 without actually running independent Python verification scripts" in verifier
  assert "5 adversarial audit gates" in verifier_user


def test_is_verifier_pass_markdown_and_fail_precedence() -> None:
  assert agent.is_verifier_pass("") is True
  assert agent.is_verifier_pass("**VERDICT: PASS**\nAll checks ok.") is True
  assert agent.is_verifier_pass("# Audit Report\n\nVERDICT: FAIL\n1. [CRITICAL_HARD_GATE]") is False
  assert (
      agent.is_verifier_pass(
          "## Review\nDid not pass initial check -> **VERDICT: FAIL**\n(Previous note: VERDICT: PASS)"
      )
      is False
  )
  assert agent.is_verifier_pass("Random prose without verdict") is False


def test_prompts_v20_bvh_clearance_rederivation_and_physical_trace_guards() -> None:
  from harness import prompts

  worker = prompts.WORKER_SYSTEM_TEMPLATE
  verifier = prompts.VERIFIER_SYSTEM_TEMPLATE

  assert "clash_clearance_many" in worker
  assert "OUTER solid face" in worker
  assert "Source-File-to-Register Coverage Table" in worker
  assert "Re-derive every reported demand" in worker
  assert "3D/temporal constructability" in worker

  assert "clash_clearance_many" in verifier
  assert "OUTER solid face" in verifier
  assert "Source-File-to-Register Coverage Table" in verifier
  assert "Re-derive every reported demand" in verifier
  assert "3D/temporal constructability" in verifier


@pytest.mark.asyncio
async def test_compaction_calibration_escalates_and_cooldown_prevents_cache_bust(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
  monkeypatch.setenv("MODEL_NAME", "gemini-4-neon")
  cfg = config.HarnessConfig.from_env()
  sess = FakeSession(tmp_path)
  summarize_calls = 0

  class CalibratedLLM:
    def __init__(self) -> None:
      self.config = cfg

    def compact_threshold(self) -> int:
      return 1000

    async def summarize(self, system_prompt, msgs, s, tools=None) -> str:
      nonlocal summarize_calls
      summarize_calls += 1
      return "Handoff memo: deliverable /app/out.csv generated cleanly."

  # Build 8+ turns whose local text est (~650) underestimates real prompt_tokens (2000),
  # and only 1 trimmable result so Tier 1 leaves projected tokens > 0.70 * 1000.
  history: list[dict[str, Any]] = [{"role": "user", "content": "Initial instruction"}]
  for i in range(5):
    history.append({
        "role": "assistant",
        "text": f"Step {i}",
        "tool_calls": [{"id": f"c{i}", "name": "read_file", "arguments": {}, "raw_arguments": "{}"}],
        "reasoning": "R" * 400,
    })
    history.append({
        "role": "tool_results",
        "results": [{
            "tool_call_id": f"c{i}",
            "name": "read_file",
            "content": "Y" * (900 if i == 0 else 100),
            "images": [],
        }],
    })

  changed, new_est = await context.compact_messages(
      history, CalibratedLLM(), "Sys", sess, cfg, prompt_tokens=2000, force=False
  )
  assert changed is True
  assert summarize_calls == 1
  assert "Engineering Handoff Notes" in history[1]["content"]

  # Now test run_agent_loop compaction cooldown prevents every-turn cache busting.
  compact_attempts = 0

  class HighTokenLoopLLM:
    def __init__(self) -> None:
      self.config = cfg
      self.turn = 0

    def compact_threshold(self) -> int:
      return 100

    async def summarize(self, system_prompt, msgs, s, tools=None) -> str:
      nonlocal compact_attempts
      compact_attempts += 1
      return ""

    async def complete(
        self,
        *,
        system_prompt: str,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]],
        session: FakeSession,
        tool_choice: str = "auto",
        reserve_sec: float | None = None,
        head: str | None = None,
        allow_compaction: bool = True,
    ) -> llm.ModelReply:
      self.turn += 1
      if self.turn <= 4:
        return llm.ModelReply(
            tool_calls=[{
                "id": f"t{self.turn}",
                "name": "bash",
                "arguments": {"command": f"echo step {self.turn}"},
                "raw_arguments": json.dumps({"command": f"echo step {self.turn}"}),
            }],
            finish_reason="tool_calls",
            input_tokens=500,  # stays > compact_threshold(100) every turn
        )
      return llm.ModelReply(text="Done cleanly.", finish_reason="stop", input_tokens=500)

  async def fake_compact(*args, **kwargs):
    nonlocal compact_attempts
    compact_attempts += 1
    return False, 500

  monkeypatch.setattr(agent, "compact_messages", fake_compact)
  ex = tools.ToolExecutor(sess, mcp.MCPManager(sess))
  out, _ = await agent.run_agent_loop(
      sess,
      HighTokenLoopLLM(),
      ex,
      "Sys",
      [{"role": "user", "content": "X" * 800}],
      read_only=False,
      reserve_sec=60.0,
      record_final=True,
  )
  assert out == "Done cleanly."
  # Compacted once on turn 1, then cooled down for turns 2..5 instead of busting cache 5 times.
  assert compact_attempts == 1


@pytest.mark.asyncio
async def test_wrap_up_does_not_pollute_worker_messages_before_fix_round(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
  monkeypatch.setenv("MODEL_NAME", "gemini-3.8-flash")
  (tmp_path / "f.txt").write_text("ok")
  cfg = config.HarnessConfig.from_env()

  class WrapUpCheckLLM:
    def __init__(self) -> None:
      self.config = cfg

    def compact_threshold(self) -> int:
      return 180_000

    async def complete(
        self,
        *,
        system_prompt: str,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]],
        session: FakeSession,
        tool_choice: str = "auto",
        reserve_sec: float | None = None,
        head: str | None = None,
        allow_compaction: bool = True,
    ) -> llm.ModelReply:
      if tool_choice == "none":
        return llm.ModelReply(text="Baseline deliverables written to /app/out.csv.", finish_reason="stop")
      return llm.ModelReply(
          tool_calls=[{
              "id": "r1",
              "name": "read_file",
              "arguments": {"path": "f.txt"},
              "raw_arguments": '{"path":"f.txt"}',
          }],
          finish_reason="tool_calls",
      )

  sess = FakeSession(tmp_path)
  ex = tools.ToolExecutor(sess, mcp.MCPManager(sess))
  worker_messages: list[dict[str, Any]] = [{"role": "user", "content": "Solve engineering task"}]
  summary, calls = await agent.run_agent_loop(
      sess,
      WrapUpCheckLLM(),
      ex,
      "Worker system",
      worker_messages,
      read_only=False,
      reserve_sec=60.0,
      record_final=True,
      max_turns=1,
  )
  assert calls == 1
  assert "Baseline deliverables" in summary
  # Dead wrap-up prompt must NEVER remain inside worker_messages.
  assert all("Stop running tools now" not in str(m.get("content") or "") for m in worker_messages)
  # Clean assistant summary turn appended at tail so Fix Round 1 sees valid role alternation.
  assert worker_messages[-1]["role"] == "assistant"
  assert "Baseline deliverables" in worker_messages[-1]["text"]


def test_is_verifier_pass_ignores_blockquoted_prior_fail() -> None:
  assert agent.is_verifier_pass("VERDICT: PASS\n\nResolved prior issue:\n> VERDICT: FAIL\n> 1. Fixed gap.") is True
  assert agent.is_verifier_pass("VERDICT: FAIL\n> VERDICT: PASS\n1. Still broken.") is False
  assert agent.is_verifier_pass("> VERDICT: PASS") is False


@pytest.mark.asyncio
async def test_mcp_connect_retries_transient_oserror(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
  attempts = 0

  async def no_sleep(_sec: float) -> None:
    return None

  monkeypatch.setattr(mcp.asyncio, "sleep", no_sleep)

  async def flaky_handler(url: str, method: str, headers: dict[str, str], body: bytes) -> dict[str, Any]:
    nonlocal attempts
    req = json.loads(body.decode())
    m = req["method"]
    if m == "initialize":
      attempts += 1
      if attempts < 3:
        raise OSError("temporary socket reset during container warmup")
      res: Any = {"protocolVersion": "2025-06-18", "capabilities": {}}
    elif m == "notifications/initialized":
      return {"status": 202, "headers": {}, "body": b"", "truncated": False}
    else:
      res = {"tools": [{"name": "ping", "description": "Ping server", "inputSchema": {"type": "object", "properties": {}}}]}
    return {
        "status": 200,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps({"jsonrpc": "2.0", "id": req.get("id"), "result": res}).encode(),
        "truncated": False,
    }

  sess = FakeSession(tmp_path, mcp_servers=[{"name": "bim", "url": "http://127.0.0.1:8000/mcp/"}])
  sess.http_handler = flaky_handler
  mgr = mcp.MCPManager(sess)
  note = await mgr.connect()
  assert attempts == 3
  assert "bim__ping" in mgr.tools_by_name
  assert "Task MCP Tools" in note


def test_openai_merges_adjacent_user_messages_and_responses_images(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
  monkeypatch.setenv("MODEL_NAME", "gpt-6")
  cfg = config.HarnessConfig.from_env()
  client = llm.LLMClient(cfg, openai_client=object())
  b64 = base64.b64encode(make_png_bytes(16, 16)).decode()
  canonical = [
      {"role": "user", "content": "Initial question"},
      {"role": "assistant", "text": "", "tool_calls": [{"id": "c1", "name": "view_image", "raw_arguments": "{}"}]},
      {
          "role": "tool_results",
          "results": [{
              "tool_call_id": "c1",
              "name": "view_image",
              "content": "Image loaded",
              "images": [{"base64": b64, "mime_type": "image/png", "label": "p.png"}],
          }],
      },
      {"role": "user", "content": "Follow-up prompt"},
  ]
  oai_msgs = client._to_openai_messages("System", canonical)
  # Tool image turn + following user prompt merged into one valid user turn.
  assert [m["role"] for m in oai_msgs] == ["system", "user", "assistant", "tool", "user"]
  assert any(isinstance(p, dict) and p.get("type") == "image_url" for p in oai_msgs[4]["content"])
  assert any(isinstance(p, dict) and p.get("text") == "Follow-up prompt" for p in oai_msgs[4]["content"])

  resp_items = client._to_responses_input(oai_msgs)
  user_tail = resp_items[-1]["content"]
  assert any(p.get("type") == "input_image" and isinstance(p.get("image_url"), str) for p in user_tail)
  assert any(p.get("type") == "input_text" and p.get("text") == "Follow-up prompt" for p in user_tail)


def test_config_gemini_default_max_output_65536(monkeypatch: pytest.MonkeyPatch) -> None:
  monkeypatch.delenv("MAX_OUTPUT_TOKENS", raising=False)
  assert config.default_max_output_tokens("gemini-4-neon") == 65536
  assert config.default_max_output_tokens("claude-opus-5-5") == 32000

  monkeypatch.setenv("MODEL_NAME", "gemini-4-neon")
  cfg = config.HarnessConfig.from_env()
  assert cfg.max_output_tokens == 65536


def test_prompts_v21_connectivity_dxf_convergence_and_round2_gating() -> None:
  from harness import prompts

  worker = prompts.WORKER_SYSTEM_TEMPLATE
  verifier = prompts.VERIFIER_SYSTEM_TEMPLATE
  followup = prompts.VERIFIER_FOLLOWUP_USER_TEMPLATE

  assert "Single-Connected-Component Topology Check" in worker
  assert "1 single connected component" in worker
  assert "2D/DXF Overlap Audit" in worker
  assert "solver convergence residuals" in worker

  assert "Single-Component Connectivity" in verifier
  assert "1 single connected component per routed service" in verifier
  assert "solver convergence residuals" in verifier
  assert "2D/DXF Overlaps" in verifier

  assert "Follow-up Gating Rule" in followup
  assert "[MISSING_DELIVERABLE]" in followup
  assert "minor formatting or style nitpicks" in followup





