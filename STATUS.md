# Status: ollama-model-benchmark-cli

## What was built

A Python CLI tool for benchmarking any Ollama or OpenAI-compatible endpoint with structured JSON reports.

### Core features implemented

- **Latency measurement**: Millisecond-precise timing using `time.perf_counter()`
- **Token-speed**: Tokens per second calculation from completion tokens and latency
- **Token-count**: Rough estimate via `str.split()` (prompt + completion)
- **JSON-validity**: Detects whether response body is valid JSON
- **Fully configurable endpoints**: Works with Ollama `/api/generate` and OpenAI-compatible `/v1/chat/completions` APIs
- **Structured JSON reports**: Machine-parseable and human-readable output with per-run details
- **CLI arguments**: `--endpoint`, `--prompt`, `--model`, `--iterations`, `--warmup`, `--output`

### Files created

| File | Description |
|---|---|
| `idea.md` | Quality gate Step 0: problem specification with VERDICT: BUILD |
| `LICENSE` | MIT License with `Copyright (c) 2026 Asdale Dynamics, LLC` |
| `README.md` | Usage section with copy-paste commands; CLI argument table |
| `benchmark_cli/__init__.py` | Package init with `__version__ = "1.0.0"` |
| `benchmark_cli/cli.py` | Main CLI entry point and benchmark logic |
| `tests/test_benchmark.py` | 8 pytest tests that pass offline (no network required) |
| `.gitignore` | Standard Python gitignore |

### How to run

```bash
# 1. Install dependencies
pip install requests

# 2. Benchmark a local Ollama endpoint
python3 -m benchmark_cli.cli \
    --endpoint http://localhost:11434/api/generate \
    --prompt "Once upon a time" \
    --iterations 3

# 3. Benchmark an OpenAI-compatible endpoint
python3 -m benchmark_cli.cli \
    --endpoint https://api.openai.com/v1/chat/completions \
    --prompt "What is capital of France?" \
    --model gpt-4o-mini \
    --iterations 3

# 4. Save report to a file
python3 -m benchmark_cli.cli \
    --endpoint http://localhost:11434/api/generate \
    --prompt "Hello world" \
    --output benchmark_report.json
```

### Verification results

- **pytest**: 8/8 tests pass offline
  - `test_count_tokens_basic`
  - `test_count_tokens_multiple_spaces`
  - `test_fetch_endpoint_ollama_format`
  - `test_fetch_endpoint_openai_format`
  - `test_benchmark_endpoint_structure`
  - `test_benchmark_endpoint_with_errors`
  - `test_json_validity_true`
  - `test_json_validity_false`
- **CLI `--help`**: Shows all arguments correctly
- **Error handling**: Gracefully produces valid JSON report even when endpoint is unreachable
- **Output format**: Valid JSON with `avg_latency_ms`, `avg_token_speed_tokens_per_sec`, `total_tokens_processed`, `json_valid_count`, and `per_run` array

### Known gaps

- Token counting uses a simple `str.split()` heuristic; for production use integrate `transformers` tokenizer or `tiktoken` for exact counts
- No persistent caching of benchmark results
- No support for streaming responses
- No authentication header support for protected OpenAI-compatible endpoints (add `--api-key` flag if needed)