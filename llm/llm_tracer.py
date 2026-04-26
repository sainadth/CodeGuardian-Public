# llm/llm_tracer.py
import json
import time
from contextvars import ContextVar
from datetime import datetime, timezone
from pathlib import Path

_job_id_var: ContextVar[str] = ContextVar("llm_job_id", default="")
_LOG_FILE = Path("logs") / "llm_calls.jsonl"


def set_trace_job_id(job_id: str) -> None:
    _job_id_var.set(job_id)


class TracedLLMClient:
    def __init__(self, inner):
        self._inner = inner

    def generate(
        self,
        prompt: str,
        max_tokens: int = 500,
        temperature: float = 0.3,
        purpose: str = "",
        **kwargs,
    ) -> str:
        t0 = time.perf_counter()
        result = ""
        try:
            result = self._inner.generate(
                prompt, max_tokens=max_tokens, temperature=temperature, **kwargs
            )
            return result
        finally:
            latency_ms = int((time.perf_counter() - t0) * 1000)
            self._log(prompt, result, purpose, latency_ms)

    def _log(self, prompt: str, response: str, purpose: str, latency_ms: int) -> None:
        try:
            _LOG_FILE.parent.mkdir(exist_ok=True)
            usage = getattr(self._inner, "_last_token_usage", {})
            entry = {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "job_id": _job_id_var.get(),
                "purpose": purpose,
                "model": self.get_provider_name(),
                "latency_ms": latency_ms,
                "tokens_prompt": usage.get("prompt_tokens"),
                "tokens_completion": usage.get("completion_tokens"),
                "prompt_chars": len(prompt),
                "prompt_head": prompt[:300],
                "prompt_tail": prompt[-100:] if len(prompt) > 400 else "",
                "response_head": response[:500],
            }
            with open(_LOG_FILE, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry) + "\n")
        except Exception:
            pass

    def is_available(self) -> bool:
        return self._inner.is_available()

    def get_provider_name(self) -> str:
        return self._inner.get_provider_name()
