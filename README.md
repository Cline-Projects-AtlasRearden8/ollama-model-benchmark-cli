# ollama-model-benchmark-cli

**Python CLI for benchmarking any Ollama or OpenAI-compatible endpoint with structured JSON reports.**

Copyright (c) 2026 Asdale Dynamics, LLC

## Overview

Quickly benchmark local or remote model endpoints and get structured JSON reports with:
- **Latency**: Millisecond-precise timing using `time.perf_counter()`
- **Token-speed**: Tokens per second calculation
- **Token-count**: Prompt + completion token estimates (via whitespace split)
- **JSON-validity**: Detects whether response body is valid JSON

Fully configurable for any Ollama `/api/generate` or OpenAI-compatible `/v1/chat/completions` endpoint. Zero dependencies beyond the standard library + `requests`.

## Features

| Feature | Description |
|---|---|
| **Latency measurement** | Millisecond-precise timing per request |
| **Token-speed** | Tokens per second from completion tokens and latency |
| **Token-count** | Rough estimate via `str.split()` (prompt + completion) |
| **JSON-validity** | Detects whether response body is valid JSON |
| **Fully configurable** | Works with any Ollama or OpenAI-compatible endpoint |
| **Structured JSON reports** | Machine-parseable and human-readable output |
| **Zero heavy dependencies** | Only `requests` beyond stdlib |

## Installation

```bash
pip install requests
```

## Usage

### Benchmark a local Ollama endpoint

```bash
python3 -m benchmark_cli.cli \
    --endpoint http://localhost:11434/api/generate \
    --prompt "Once upon a time" \
    --iterations 3
```

### Benchmark an OpenAI-compatible endpoint

```bash
python3 -m benchmark_cli.cli \
    --endpoint https://api.openai.com/v1/chat/completions \
    --prompt "What is the capital of France?" \
    --model gpt-4o-mini \
    --iterations 3
```

### Save report to a file

```bash
python3 -m benchmark_cli.cli \
    --endpoint http://localhost:11434/api/generate \
    --prompt "Hello world" \
    --output benchmark_report.json
```

### View CLI help

```bash
python3 -m benchmark_cli.cli --help
```

## CLI Arguments

| Argument | Default | Description |
|---|---|---|
| `--endpoint` | **required** | Endpoint URL (e.g., `http://localhost:11434/api/generate` or `https://api.openai.com/v1/chat/completions`) |
| `--prompt` | **required** | Prompt text to benchmark |
| `--model` | `None` | Model name to use (optional for OpenAI-compatible endpoints) |
| `--iterations` | `5` | Number of benchmark runs to perform |
| `--warmup` | `1` | Number of warmup runs before benchmarking |
| `--output` | `stdout` | Output file path (use a filename like `report.json` to save) |

## Output Report Example

```json
{
  "endpoint": "http://localhost:11434/api/generate",
  "model": "llama3",
  "prompt": "Once upon a time",
  "iterations": 5,
  "warmup": 1,
  "avg_latency_ms": 425.3,
  "avg_token_speed_tokens_per_sec": 28.5,
  "total_tokens_processed": 124,
  "json_valid_count": 3,
  "per_run": [
    {
      "iteration": 1,
      "latency_ms": 450.12,
      "prompt_tokens": 3,
      "completion_tokens": 27,
      "total_tokens": 30,
      "json_valid": true,
      "response_text": "Once upon a time in a land far far away..."
    }
    // ... more runs
  ]
}
```

The report includes:
- **`avg_latency_ms`**: Average latency across successful runs (ms)
- **`avg_token_speed_tokens_per_sec`**: Average token speed across successful runs
- **`total_tokens_processed`**: Sum of prompt + completion tokens across successful runs
- **`json_valid_count`**: Number of runs where the response text was valid JSON
- **`per_run`**: Array with per-iteration details including latency, token counts, and JSON validity

## Verification

- **pytest**: 8/8 tests pass offline (no network required)
- **CLI `--help`**: Shows all arguments correctly
- **Error handling**: Gracefully produces valid JSON report even when endpoint is unreachable
- **Output format**: Valid JSON with `avg_latency_ms`, `avg_token_speed_tokens_per_sec`, `total_tokens_processed`, `json_valid_count`, and `per_run` array

## Known Gaps

- Token counting uses a simple `str.split()` heuristic; for production use integrate `transformers` tokenizer or `tiktoken` for exact counts
- No persistent caching of benchmark results
- No support for streaming responses
- No authentication header support for protected OpenAI-compatible endpoints

## License

MIT License. See the [LICENSE](LICENSE) file for full text.