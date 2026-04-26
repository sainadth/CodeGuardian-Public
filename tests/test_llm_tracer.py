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
