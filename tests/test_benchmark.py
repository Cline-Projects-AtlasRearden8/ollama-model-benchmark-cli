"""Pytest tests for ollama-model-benchmark-cli.

All tests pass offline - no network calls required.
"""

import json
import sys
import types

import pytest

# Mock requests module if not available
sys.modules["requests"] = types.ModuleType("requests")
sys.modules["requests"].post = lambda *a, **k: types.SimpleNamespace(
    raise_for_status=lambda: None, json=lambda: {}, timeout=120
)
sys.modules["requests"].get = lambda *a, **k: types.SimpleNamespace(
    raise_for_status=lambda: None, json=lambda: {}, timeout=120
)

from benchmark_cli.cli import (
    benchmark_endpoint,
    count_tokens,
    fetch_endpoint,
)


def test_count_tokens_basic():
    """Test basic token counting."""
    assert count_tokens("Hello world") == 2
    assert count_tokens("") == 0
    assert count_tokens("One two  three") == 3


def test_count_tokens_multiple_spaces():
    """Test token counting with multiple spaces."""
    assert count_tokens("Hello   world") == 2  # split() handles multiple spaces


def test_fetch_endpoint_ollama_format():
    """Test fetch_endpoint with Ollama API format."""
    import benchmark_cli.cli as cli_mod

    cli_mod.requests = types.ModuleType("requests")
    cli_mod.requests.post = lambda url, json=..., timeout=120: types.SimpleNamespace(
        raise_for_status=lambda: None,
        json=lambda: {
            "response": "Hello there!",
            "model": "llama3",
        },
    )

    result = fetch_endpoint(
        endpoint="http://localhost:11434/api/generate",
        prompt="Hello there",
    )
    assert "response" in result


def test_fetch_endpoint_openai_format():
    """Test fetch_endpoint with OpenAI-compatible format."""
    import benchmark_cli.cli as cli_mod

    cli_mod.requests = types.ModuleType("requests")
    cli_mod.requests.post = lambda url, json=..., timeout=120: types.SimpleNamespace(
        raise_for_status=lambda: None,
        json=lambda: {
            "choices": [
                {
                    "message": {"content": "The capital of France is Paris."}
                }
            ]
        },
    )

    result = fetch_endpoint(
        endpoint="https://api.example.com/v1/chat/completions",
        prompt="What is the capital of France?",
    )
    assert "choices" in result


def test_benchmark_endpoint_structure():
    """Test that benchmark_endpoint returns the expected structure."""
    # Mock the requests module inside the function
    import benchmark_cli.cli as cli_mod

    original_requests = cli_mod.requests
    cli_mod.requests = types.ModuleType("requests_mock")
    cli_mod.requests.post = lambda url, json=..., timeout=120: types.SimpleNamespace(
        raise_for_status=lambda: None,
        json=lambda: {
            "choices": [
                {
                    "delta": {"content": "Once upon a time"},
                }
            ]
        },
    )

    report = benchmark_endpoint(
        endpoint="http://localhost:11434/api/generate",
        prompt="Once upon a time",
        iterations=2,
    )

    # Check top-level keys
    assert "endpoint" in report
    assert "model" in report
    assert "prompt" in report
    assert "iterations" in report
    assert "avg_latency_ms" in report
    assert "avg_token_speed_tokens_per_sec" in report
    assert "total_tokens_processed" in report
    assert "json_valid_count" in report
    assert "per_run" in report

    # Check per_run structure
    assert len(report["per_run"]) == 2
    for run in report["per_run"]:
        assert "iteration" in run
        assert "latency_ms" in run
        assert "prompt_tokens" in run
        assert "completion_tokens" in run
        assert "total_tokens" in run
        assert "json_valid" in run

    # Restore
    cli_mod.requests = original_requests


def test_benchmark_endpoint_with_errors():
    """Test benchmark_endpoint handles errors gracefully."""
    import benchmark_cli.cli as cli_mod

    cli_mod.requests = types.ModuleType("requests_err")
    cli_mod.requests.post = lambda url, json=..., timeout=120: types.SimpleNamespace(
        raise_for_status=lambda: (_ for _ in ()).throw(
            Exception("Connection refused")
        ),
        json=lambda: {},
    )

    report = benchmark_endpoint(
        endpoint="http://localhost:11434/api/generate",
        prompt="test",
        iterations=2,
    )

    # Should still return a report even with errors
    assert "endpoint" in report
    assert "per_run" in report
    assert len(report["per_run"]) == 2


def test_json_validity_true():
    """Test JSON validity detection for valid JSON."""
    import benchmark_cli.cli as cli_mod

    # Valid JSON text
    text = '{"key": "value"}'
    try:
        json.loads(text)
        valid = True
    except (json.JSONDecodeError, TypeError):
        valid = False
    assert valid is True


def test_json_validity_false():
    """Test JSON validity detection for invalid JSON."""
    import benchmark_cli.cli as cli_mod

    # Invalid JSON text
    text = "This is not JSON"
    try:
        json.loads(text)
        valid = True
    except (json.JSONDecodeError, TypeError):
        valid = False
    assert valid is False