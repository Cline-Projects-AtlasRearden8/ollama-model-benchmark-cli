Problem: Python developers comparing local Ollama or OpenAI-compatible models waste 2+ hours writing ad-hoc benchmark scripts that measure latency inconsistently, forget to count tokens, and produce reports that aren't JSON-valid. For example, a developer trying to benchmark three model sizes on their local machine must manually time each run with `date +%s`, count tokens via a separate online tool, and hand-format results — producing data they can't reliably reproduce or share.

Who: Independent Python developers, AI hobbyists, and small teams evaluating local models for projects or personal use, particularly those who cannot or prefer not to send data to cloud APIs.

Today: They cope by writing custom Python scripts with `time` modules, using web-based model UIs that can't access local Ollama setups, or manually running `ollama run` prompts with stopwatches. This hurts because results are inconsistent, setup takes hours, and there's no standardized format for comparison or sharing.

Alternatives: 
1. `ollama serve` real-time stats page — only shows CPU/load metrics, no token-rate calculation, no JSON validity checks, no batch mode, Ollama-only
2. `lm-eval-harness` — 200+MB dependency chain, requires internet access for model registration, opinionated metric set not focused on simple latency/token reporting, overkill for local quick benchmarks

Why this wins: One-command structured benchmarking with JSON reports containing latency (ms), token-speed (tokens/sec), token-count (prompt/completion), and JSON-validity status; fully configurable any Ollama or OpenAI-compatible endpoint; zero external dependencies beyond the library itself; reports are machine-parseable and human-readable; designed specifically for local model comparison.

VERDICT: BUILD