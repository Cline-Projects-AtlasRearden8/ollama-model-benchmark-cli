# ollama-model-benchmark-cli

Python CLI for benchmarking any Ollama or OpenAI-compatible endpoint.

## Features

- **Latency measurement**: Millisecond-precise timing per request
- **Token-speed**: Tokens per second calculation
- **Token-count**: Prompt and completion token estimates
- **JSON-validity**: Checks if response body is valid JSON
- **Fully configurable**: Works with any Ollama or OpenAI-compatible endpoint
- **Structured JSON reports**: Machine-parseable and human-readable output
- **Zero dependencies beyond stdlib + requests**: No heavy frameworks

## Usage

Copy-paste these commands to get started:

```bash
# Install dependencies
pip install requests

# Benchmark a local Ollama endpoint
python -m benchmark_cli.cli \
    --endpoint http://localhost:11434/api/generate \
    --prompt "Once upon a time" \
    --iterations 3

# Benchmark an OpenAI-compatible endpoint
python -m benchmark_cli.cli \
    --endpoint https://api.openai.com/v1/chat/completions \
    --prompt "What is capital of France?" \
    --model gpt-4o-mini \
    --iterations 3

# Save report to file
python -m benchmark_cli.cli \
    --endpoint http://localhost:11434/api/generate \
    --prompt "Hello world" \
    --output benchmark_report.json
```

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

## CLI Arguments

| Argument | Default | Description |
|---|---|---|
| `--endpoint` | required | Endpoint URL |
| `--prompt` | required | Prompt text to benchmark |
| `--model` | None | Model name |
| `--iterations` | 5 | Number of benchmark runs |
| `--warmup` | 1 | Warmup runs before benchmarking |
| `--output` | stdout | Output file path (use filename to save) |