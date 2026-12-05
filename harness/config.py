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

"""Runtime configuration and model-routing parameters for the PLE harness."""

from __future__ import annotations

from dataclasses import dataclass
import os

MAX_EFFORT_MODELS = ("claude", "glm", "gpt-6", "deepseek-v4")
HIGH_EFFORT_MODELS = ("gemini", "gpt-oss")
RESPONSES_MODELS = ("gpt-6",)
RETRY_WAITS = (5, 15, 30, 60, 120, 120)
RATE_LIMIT_WAITS = (5, 10, 20, 30, 45, 60, 60, 90, 90, 120, 120, 120, 180, 180)


def _env_bool(name: str, default: bool) -> bool:
  """Parses a boolean environment variable."""
  raw = os.environ.get(name)
  if raw is None or not raw.strip():
    return default
  return raw.strip().lower() in ("1", "true", "yes", "on")


def _env_int(name: str, default: int) -> int:
  """Parses an integer environment variable with fallback."""
  raw = os.environ.get(name)
  if raw is None or not raw.strip():
    return default
  return int(raw.strip())


def default_max_output_tokens(model_name: str) -> int:
  """Returns default max output token limit (`65536` for Gemini models)."""
  return 65536 if "gemini" in model_name.lower() else 32000


def default_openai_effort(model_name: str, override: str | None = None) -> str | None:
  """Returns the appropriate OpenAI `reasoning_effort` value for `model_name`."""
  if override:
    return override
  lower = model_name.lower()
  if any(key in lower for key in MAX_EFFORT_MODELS):
    return "max"
  if any(key in lower for key in HIGH_EFFORT_MODELS):
    return "high"
  return None


@dataclass(frozen=True)
class HarnessConfig:
  """Immutable harness settings loaded from environment variables."""

  model_name: str
  model_api: str
  provider: str
  openai_base_url: str | None
  openai_api_key: str
  anthropic_base_url: str | None
  anthropic_api_key: str
  reasoning_effort_override: str | None
  openai_effort: str | None
  max_output_tokens: int
  compact_at_tokens: int
  enable_verifier: bool
  max_verify_rounds: int
  min_verify_turns: int
  verifier_max_turns: int
  verifier_followup_max_turns: int
  finish_margin_sec: int
  direct_mcp_max_tools: int
  direct_mcp_max_chars: int
  tool_result_chars: int
  keep_recent_results: int
  keep_recent_image_turns: int
  max_concurrent_tools: int
  request_timeout_sec: float
  use_responses_api: bool
  worker_max_turns: int = 120
  fix_max_turns: int = 45

  @classmethod
  def from_env(cls) -> "HarnessConfig":
    """Constructs a `HarnessConfig` from the current process environment."""
    model_name = os.environ.get("MODEL_NAME", "").strip()
    model_api = os.environ.get("MODEL_API", "").strip()
    openai_base_url = (
        os.environ.get("MODEL_BASE_URL")
        or os.environ.get("OPENAI_BASE_URL")
        or None
    )
    openai_api_key = (
        os.environ.get("MODEL_API_KEY")
        or os.environ.get("OPENAI_API_KEY")
        or "none"
    )
    anthropic_base_url = os.environ.get("ANTHROPIC_BASE_URL") or None
    anthropic_api_key = (
        os.environ.get("ANTHROPIC_API_KEY")
        or openai_api_key
    )
    is_claude = "claude" in model_name.lower()
    provider = (
        "anthropic"
        if is_claude and anthropic_base_url
        else "openai"
    )
    effort_override = (os.environ.get("REASONING_EFFORT") or "").strip() or None
    return cls(
        model_name=model_name,
        model_api=model_api,
        provider=provider,
        openai_base_url=openai_base_url,
        openai_api_key=openai_api_key,
        anthropic_base_url=anthropic_base_url,
        anthropic_api_key=anthropic_api_key,
        reasoning_effort_override=effort_override,
        openai_effort=default_openai_effort(model_name, effort_override),
        max_output_tokens=_env_int(
            "MAX_OUTPUT_TOKENS", default_max_output_tokens(model_name)
        ),
        compact_at_tokens=_env_int("COMPACT_AT_TOKENS", 180000),
        enable_verifier=_env_bool("ENABLE_VERIFIER", True),
        max_verify_rounds=_env_int("MAX_VERIFY_ROUNDS", 2),
        min_verify_turns=_env_int("MIN_VERIFY_TURNS", 4),
        verifier_max_turns=_env_int("VERIFIER_MAX_TURNS", 30),
        verifier_followup_max_turns=_env_int("VERIFIER_FOLLOWUP_MAX_TURNS", 20),
        finish_margin_sec=_env_int("FINISH_MARGIN_SEC", 180),
        direct_mcp_max_tools=_env_int("DIRECT_MCP_MAX_TOOLS", 30),
        direct_mcp_max_chars=_env_int("DIRECT_MCP_MAX_CHARS", 15000),
        tool_result_chars=_env_int("TOOL_RESULT_CHARS", 28000),
        keep_recent_results=_env_int("KEEP_RECENT_RESULTS", 10),
        keep_recent_image_turns=_env_int("KEEP_RECENT_IMAGE_TURNS", 4),
        max_concurrent_tools=_env_int("MAX_CONCURRENT_TOOLS", 6),
        request_timeout_sec=float(_env_int("REQUEST_TIMEOUT_SEC", 1800)),
        use_responses_api=model_name.lower().startswith(RESPONSES_MODELS),
        worker_max_turns=_env_int("WORKER_MAX_TURNS", 120),
        fix_max_turns=_env_int("FIX_MAX_TURNS", 45),
    )
