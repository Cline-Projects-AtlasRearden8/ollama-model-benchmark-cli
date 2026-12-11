"""CLI entry point for ollama-model-benchmark."""

import argparse
import json
import sys
import time
from typing import Any, Dict, List, Optional

try:
    import requests
except ImportError:
    print("ERROR: 'requests' library is required. Install with: pip install requests", file=sys.stderr)
    sys.exit(1)


def fetch_endpoint(
    endpoint: str,
    prompt: str,
    model: Optional[str] = None,
    stream: bool = False,
) -> Dict[str, Any]:
    """Send a prompt to an Ollama or OpenAI-compatible endpoint and return the response."""
    # Ollama API: POST /api/generate
    if endpoint.rstrip().endswith("/api/generate") or "/api/generate" in endpoint:
        url = endpoint.rstrip("/")
        payload = {"prompt": prompt, "stream": stream}
        if model:
            payload["model"] = model
        response = requests.post(url, json=payload, timeout=120)
        response.raise_for_status()
        return response.json()

    # OpenAI-compatible API: POST /v1/chat/completions
    url = endpoint.rstrip("/") + "/v1/chat/completions"
    messages = [{"role": "user", "content": prompt}]
    payload = {"model": model or "default", "messages": messages, "stream": stream}
    response = requests.post(url, json=payload, timeout=120)
    response.raise_for_status()
    return response.json()


def count_tokens(text: str) -> int:
    """Approximate token count by splitting on whitespace and punctuation."""
    return len(text.split())


def benchmark_endpoint(
    endpoint: str,
    prompt: str,
    model: Optional[str] = None,
    iterations: int = 5,
    warmup: int = 1,
) -> Dict[str, Any]:
    """Run a benchmark against an endpoint and return structured results."""
    results: List[Dict[str, Any]] = []

    # Warmup runs
    for _ in range(warmup):
        try:
            fetch_endpoint(endpoint, prompt, model=model, stream=False)
        except Exception:
            pass

    # Benchmark runs
    for i in range(iterations):
        start_time = time.perf_counter()
        try:
            response_data = fetch_endpoint(endpoint, prompt, model=model, stream=False)
            end_time = time.perf_counter()

            latency_ms = (end_time - start_time) * 1000

            # Extract response text depending on API format
            text = ""
            if "choices" in response_data and len(response_data["choices"]) > 0:
                choice = response_data["choices"][0]
                if "delta" in choice:
                    text = choice["delta"].get("content", "")
                elif "message" in choice:
                    text = choice["message"].get("content", "")
                else:
                    text = str(choice.get("text", ""))
            else:
                text = json.dumps(response_data)

            prompt_tokens = count_tokens(prompt)
            completion_tokens = count_tokens(text)
            total_tokens = prompt_tokens + completion_tokens

            # Check JSON validity of the response text
            try:
                json.loads(text)
                json_valid = True
            except (json.JSONDecodeError, TypeError):
                json_valid = False

            results.append(
                {
                    "iteration": i + 1,
                    "latency_ms": round(latency_ms, 2),
                    "prompt_tokens": prompt_tokens,
                    "completion_tokens": completion_tokens,
                    "total_tokens": total_tokens,
                    "json_valid": json_valid,
                    "response_text": text[:200] if len(text) > 200 else text,
                }
            )
        except Exception as e:
            results.append(
                {
                    "iteration": i + 1,
                    "latency_ms": None,
                    "prompt_tokens": None,
                    "completion_tokens": None,
                    "total_tokens": None,
                    "json_valid": False,
                    "error": str(e),
                    "response_text": None,
                }
            )

    # Compute aggregates
    successful_runs = [r for r in results if r.get("latency_ms") is not None]
    if successful_runs:
        avg_latency = sum(r["latency_ms"] for r in successful_runs) / len(successful_runs)
        avg_token_speed = (
            sum(r["completion_tokens"] for r in successful_runs) / sum(r["latency_ms"] for r in successful_runs) * 1000
            if any(r["latency_ms"] for r in successful_runs)
            else None
        )
        valid_count = sum(1 for r in results if r.get("json_valid"))
    else:
        avg_latency = None
        avg_token_speed = None
        valid_count = 0

    return {
        "endpoint": endpoint,
        "model": model or "unknown",
        "prompt": prompt[:50] + ("..." if len(prompt) > 50 else ""),
        "iterations": iterations,
        "warmup": warmup,
        "avg_latency_ms": round(avg_latency, 2) if avg_latency else None,
        "avg_token_speed_tokens_per_sec": round(avg_token_speed, 2) if avg_token_speed else None,
        "total_tokens_processed": sum(r["total_tokens"] or 0 for r in successful_runs),
        "json_valid_count": valid_count,
        "per_run": results,
    }


def main(argv: Optional[List[str]] = None) -> int:
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Benchmark Ollama and OpenAI-compatible model endpoints.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--endpoint",
        required=True,
        help="Endpoint URL (e.g., http://localhost:11434/api/generate or https://api.openai.com/v1/chat/completions)",
    )
    parser.add_argument(
        "--prompt", required=True, help="Prompt text to benchmark"
    )
    parser.add_argument(
        "--model",
        default=None,
        help="Model name to use (optional for OpenAI-compatible endpoints)",
    )
    parser.add_argument(
        "--iterations",
        type=int,
        default=5,
        help="Number of benchmark iterations to run (default: 5)",
    )
    parser.add_argument(
        "--warmup",
        type=int,
        default=1,
        help="Number of warmup runs (default: 1)",
    )
    parser.add_argument(
        "--output",
        default="stdout",
        help="Output file path (default: stdout, use 'file.json' to save)",
    )

    args = parser.parse_args(argv)

    report = benchmark_endpoint(
        endpoint=args.endpoint,
        prompt=args.prompt,
        model=args.model,
        iterations=args.iterations,
        warmup=args.warmup,
    )

    # Output the report
    output_text = json.dumps(report, indent=2)

    if args.output == "stdout" or args.output is None:
        print(output_text)
    else:
        with open(args.output, "w") as f:
            f.write(output_text)
        print(f"Report written to {args.output}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
