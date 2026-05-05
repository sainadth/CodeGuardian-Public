# LLM Call Tracing Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add per-call tracing for every LLM `generate()` invocation, writing structured JSONL audit logs with job correlation, purpose labels, token counts, latency, and truncated prompts/responses.

**Architecture:** A `TracedLLMClient` wrapper delegates to the real `GroqClient` and logs each call to `logs/llm_calls.jsonl` (JSON Lines). A `ContextVar` carries `job_id` automatically through the call stack without threading it through every function. All 7 call sites get a `purpose=` label. Three call sites that currently call the non-existent `analyze_code()` method are fixed to use `generate()` — they are currently silently broken.

**Tech Stack:** Python stdlib only (`contextvars`, `json`, `time`, `pathlib`, `datetime`). `pytest` + `monkeypatch` for tests. No new dependencies.

---

## File Map

| Action | File | Responsibility |
|---|---|---|
| Create | `llm/llm_tracer.py` | `TracedLLMClient`, `set_trace_job_id`, `ContextVar` |
| Modify | `llm/llm_interface.py` | Add `purpose: str = ""` to abstract `generate()` |
| Modify | `llm/groq_client.py` | Add `purpose` kwarg + `_last_token_usage` dict |
| Fix + label | `agents/orchestrator_agent.py` | `analyze_code` → `generate`, add purpose |
| Fix + label | `agents/verification_agent.py` | `analyze_code` → `generate`, add purpose |
| Fix + label | `agents/review_agent.py` | `analyze_code` → `generate`, add purpose |
| Label | `agents/security_agent.py` | Add purpose to 3 `generate()` calls |
| Label | `llm/explanation_engine.py` | Add purpose to 4 `generate()` calls |
| Modify | `core/analysis_runner.py` | Wrap `GroqClient` in `TracedLLMClient`, set job_id |
| Create | `tests/test_llm_tracer.py` | Unit tests for `TracedLLMClient` |

---

### Task 1: Write tests for TracedLLMClient

**Files:**
- Create: `tests/test_llm_tracer.py`

- [ ] **Step 1: Create the test file**

```python
# tests/test_llm_tracer.py
import json
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))


class _StubLLM:
    def __init__(self, response="ok"):
        self._response = response
        self._last_token_usage = {"prompt_tokens": 10, "completion_tokens": 5}

    def generate(self, prompt, max_tokens=500, temperature=0.3, purpose="", **kwargs):
        return self._response

    def is_available(self):
        return True

    def get_provider_name(self):
        return "stub/model"


class _FailingLLM(_StubLLM):
    def generate(self, *args, **kwargs):
        raise RuntimeError("API down")


def _read_entries(log_path):
    return [json.loads(line) for line in log_path.read_text().splitlines() if line.strip()]


def test_tracer_writes_one_entry_per_call(tmp_path, monkeypatch):
    from llm import llm_tracer
    monkeypatch.setattr(llm_tracer, "_LOG_FILE", tmp_path / "llm_calls.jsonl")

    client = llm_tracer.TracedLLMClient(_StubLLM())
    client.generate("hello world", purpose="test_call")

    entries = _read_entries(tmp_path / "llm_calls.jsonl")
    assert len(entries) == 1


def test_tracer_entry_has_required_fields(tmp_path, monkeypatch):
    from llm import llm_tracer
    monkeypatch.setattr(llm_tracer, "_LOG_FILE", tmp_path / "llm_calls.jsonl")
    llm_tracer.set_trace_job_id("job-xyz")

    client = llm_tracer.TracedLLMClient(_StubLLM())
    client.generate("test prompt", purpose="explain_issue")

    entry = _read_entries(tmp_path / "llm_calls.jsonl")[0]
    assert entry["job_id"] == "job-xyz"
    assert entry["purpose"] == "explain_issue"
    assert entry["model"] == "stub/model"
    assert entry["tokens_prompt"] == 10
    assert entry["tokens_completion"] == 5
    assert entry["prompt_chars"] == len("test prompt")
    assert "timestamp" in entry
    assert "latency_ms" in entry


def test_tracer_passes_return_value(tmp_path, monkeypatch):
    from llm import llm_tracer
    monkeypatch.setattr(llm_tracer, "_LOG_FILE", tmp_path / "llm_calls.jsonl")

    client = llm_tracer.TracedLLMClient(_StubLLM(response="expected output"))
    result = client.generate("prompt")
    assert result == "expected output"


def test_tracer_reraises_llm_errors(tmp_path, monkeypatch):
    from llm import llm_tracer
    monkeypatch.setattr(llm_tracer, "_LOG_FILE", tmp_path / "llm_calls.jsonl")

    client = llm_tracer.TracedLLMClient(_FailingLLM())
    with pytest.raises(RuntimeError, match="API down"):
        client.generate("prompt")


def test_tracer_survives_unwritable_log(monkeypatch):
    from llm import llm_tracer
    monkeypatch.setattr(llm_tracer, "_LOG_FILE", Path("/no/such/dir/llm_calls.jsonl"))

    client = llm_tracer.TracedLLMClient(_StubLLM())
    result = client.generate("prompt")
    assert result == "ok"


def test_prompt_truncation(tmp_path, monkeypatch):
    from llm import llm_tracer
    monkeypatch.setattr(llm_tracer, "_LOG_FILE", tmp_path / "llm_calls.jsonl")

    long_prompt = "A" * 600
    client = llm_tracer.TracedLLMClient(_StubLLM())
    client.generate(long_prompt)

    entry = _read_entries(tmp_path / "llm_calls.jsonl")[0]
    assert len(entry["prompt_head"]) == 300
    assert len(entry["prompt_tail"]) == 100
    assert entry["prompt_chars"] == 600
```

- [ ] **Step 2: Run tests — expect ImportError (module doesn't exist yet)**

```
pytest tests/test_llm_tracer.py -v
```

Expected: all tests FAIL with `ModuleNotFoundError: No module named 'llm.llm_tracer'`

---

### Task 2: Create `llm/llm_tracer.py`

**Files:**
- Create: `llm/llm_tracer.py`

- [ ] **Step 1: Write the module**

```python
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
```

- [ ] **Step 2: Run tests — expect all pass**

```
pytest tests/test_llm_tracer.py -v
```

Expected: 7 tests PASS

- [ ] **Step 3: Commit**

```bash
git add llm/llm_tracer.py tests/test_llm_tracer.py
git commit -m "feat(llm): add TracedLLMClient wrapper with JSONL audit logging"
```

---

### Task 3: Add `purpose` kwarg and `_last_token_usage` to GroqClient

**Files:**
- Modify: `llm/llm_interface.py`
- Modify: `llm/groq_client.py`

- [ ] **Step 1: Update `llm/llm_interface.py` — add `purpose` to abstract signature**

In `llm/llm_interface.py`, change:

```python
    @abstractmethod
    def generate(
        self, 
        prompt: str, 
        max_tokens: int = 500,
        temperature: float = 0.3,
        **kwargs
    ) -> str:
```

to:

```python
    @abstractmethod
    def generate(
        self,
        prompt: str,
        max_tokens: int = 500,
        temperature: float = 0.3,
        purpose: str = "",
        **kwargs
    ) -> str:
```

- [ ] **Step 2: Update `llm/groq_client.py` — add `_last_token_usage` to `__init__`**

In `__init__`, after `self.client = Groq(api_key=self.api_key)`, add:

```python
        self._last_token_usage: dict = {}
```

- [ ] **Step 3: Update `llm/groq_client.py` — add `purpose` kwarg and capture token usage in `generate()`**

Change the `generate()` signature from:

```python
    def generate(
        self, 
        prompt: str, 
        max_tokens: int = 500,
        temperature: float = 0.3,
        **kwargs
    ) -> str:
```

to:

```python
    def generate(
        self,
        prompt: str,
        max_tokens: int = 500,
        temperature: float = 0.3,
        purpose: str = "",
        **kwargs
    ) -> str:
```

Then, immediately after `response = self.client.chat.completions.create(...)` succeeds (before `return`), add:

```python
            try:
                self._last_token_usage = {
                    "prompt_tokens": response.usage.prompt_tokens,
                    "completion_tokens": response.usage.completion_tokens,
                }
            except Exception:
                self._last_token_usage = {}
            
            return response.choices[0].message.content
```

The full updated `generate()` body should be:

```python
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert code security and quality analyst."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=max_tokens,
                temperature=temperature,
                **kwargs
            )
            try:
                self._last_token_usage = {
                    "prompt_tokens": response.usage.prompt_tokens,
                    "completion_tokens": response.usage.completion_tokens,
                }
            except Exception:
                self._last_token_usage = {}
            return response.choices[0].message.content
            
        except Exception as e:
            raise LLMError(f"Groq API call failed: {e}") from e
```

- [ ] **Step 4: Run existing tracer tests to confirm nothing broke**

```
pytest tests/test_llm_tracer.py -v
```

Expected: 7 tests PASS

- [ ] **Step 5: Commit**

```bash
git add llm/llm_interface.py llm/groq_client.py
git commit -m "feat(llm): add purpose kwarg and _last_token_usage to GroqClient"
```

---

### Task 4: Fix broken `analyze_code` calls and add purpose labels

Three agents call `self.llm_client.analyze_code()` which does not exist on `GroqClient`. These calls currently raise `AttributeError` silently (caught by the surrounding `try/except`), so the LLM path is dead in orchestrator, verification, and review agents.

**Files:**
- Modify: `agents/orchestrator_agent.py`
- Modify: `agents/verification_agent.py`
- Modify: `agents/review_agent.py`

- [ ] **Step 1: Fix `agents/orchestrator_agent.py` — `_llm_debate` method**

In `_llm_debate`, change:

```python
            response = self.llm_client.analyze_code(
                code="",
                language="json",
                prompt=prompt,
            )
```

to:

```python
            response = self.llm_client.generate(
                prompt, max_tokens=200, purpose="orchestrator_debate"
            )
```

- [ ] **Step 2: Fix `agents/verification_agent.py` — `_llm_verify` method**

In `_llm_verify`, change:

```python
            response = self.llm_client.analyze_code(
                code="", language="json", prompt=prompt
            )
```

to:

```python
            response = self.llm_client.generate(
                prompt, max_tokens=200, purpose="verify_issue"
            )
```

- [ ] **Step 3: Fix `agents/review_agent.py` — `_llm_review` method**

In `_llm_review`, change:

```python
        response = self.llm_client.analyze_code(code="", language="json", prompt=prompt)
```

to:

```python
        response = self.llm_client.generate(prompt, max_tokens=800, purpose="review_generate")
```

- [ ] **Step 4: Commit**

```bash
git add agents/orchestrator_agent.py agents/verification_agent.py agents/review_agent.py
git commit -m "fix(agents): replace non-existent analyze_code() with generate() in orchestrator, verification, review agents"
```

---

### Task 5: Add purpose labels to security_agent and explanation_engine

**Files:**
- Modify: `agents/security_agent.py`
- Modify: `llm/explanation_engine.py`

- [ ] **Step 1: Label 3 calls in `agents/security_agent.py`**

These are direct `self.llm_client.generate()` calls. Add `purpose=` to each:

Call 1 — in the explain method (around line 138):
```python
        return self.llm_client.generate(prompt, max_tokens=300, purpose="security_explain")
```

Call 2 — in the fix method (around line 145):
```python
        resp = self.llm_client.generate(prompt, max_tokens=200, purpose="security_fix")
```

Call 3 — in the severity method (around line 164):
```python
        resp = self.llm_client.generate(prompt, max_tokens=100, purpose="security_severity")
```

- [ ] **Step 2: Label 4 calls in `llm/explanation_engine.py`**

`explain_issue` (line 27):
```python
        return self.llm.generate(prompt, max_tokens=400, purpose="explain_issue")
```

`suggest_fix` (line 32):
```python
        return self.llm.generate(prompt, max_tokens=200, purpose="suggest_fix").strip()
```

`suggest_code_fix` (line 37):
```python
        return self._extract_code(self.llm.generate(prompt, max_tokens=300, purpose="suggest_code_fix"))
```

`assess_contextual_severity` (line 74):
```python
        response = self.llm.generate(prompt, max_tokens=150, purpose="assess_severity")
```

- [ ] **Step 3: Run tracer tests**

```
pytest tests/test_llm_tracer.py -v
```

Expected: 7 tests PASS

- [ ] **Step 4: Commit**

```bash
git add agents/security_agent.py llm/explanation_engine.py
git commit -m "feat(llm): add purpose labels to all generate() call sites"
```

---

### Task 6: Wire `TracedLLMClient` into `analysis_runner.py`

**Files:**
- Modify: `core/analysis_runner.py`

- [ ] **Step 1: Add imports at the top of `core/analysis_runner.py`**

After the existing `from llm.groq_client import GroqClient` line, add:

```python
from llm.llm_tracer import TracedLLMClient, set_trace_job_id
```

- [ ] **Step 2: Wrap GroqClient construction in `_step_analysis`**

Find this block (around line 287–294):

```python
        try:
            self.llm_client = (
                GroqClient(api_key=self.groq_api_key)
                if self.groq_api_key else GroqClient()
            )
        except Exception as e:
            print(f"  LLM unavailable, continuing with static analysis only: {e}")
            self.llm_client = None
```

Replace with:

```python
        try:
            raw_client = (
                GroqClient(api_key=self.groq_api_key)
                if self.groq_api_key else GroqClient()
            )
            self.llm_client = TracedLLMClient(raw_client)
            set_trace_job_id(self.job_id)
        except Exception as e:
            print(f"  LLM unavailable, continuing with static analysis only: {e}")
            self.llm_client = None
```

- [ ] **Step 3: Run tracer tests**

```
pytest tests/test_llm_tracer.py -v
```

Expected: 7 tests PASS

- [ ] **Step 4: Commit**

```bash
git add core/analysis_runner.py
git commit -m "feat(runner): wrap GroqClient in TracedLLMClient, set job_id ContextVar per job"
```

---

## Verification

After all tasks:

```bash
pytest tests/test_llm_tracer.py -v
```

Expected: 7 tests PASS, 0 failures.

To manually verify tracing works end-to-end, run a real analysis job and then:

```bash
tail -5 logs/llm_calls.jsonl | python -m json.tool
```

Each entry should show `job_id`, `purpose`, `latency_ms`, `tokens_prompt`, `tokens_completion`, `prompt_head`, `response_head`.
