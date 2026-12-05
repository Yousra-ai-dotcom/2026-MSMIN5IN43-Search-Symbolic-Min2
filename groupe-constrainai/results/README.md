# Benchmark result exports

Place real benchmark exports in this directory as `.csv`, `.json`, or `.jsonl` files. The analysis notebook accepts JSON records with the shared `BenchmarkResult` shape (`case_id`, `task`, `method`, nested `generation` and `validation`) or equivalent flat fields. Useful metric names include `syntax_valid`, `constraints_valid`, `semantic_score`, `latency_ms`, `prompt_tokens`, `completion_tokens`, `attempts`, and `error`.

Unavailable measurements should be encoded as JSON `null` or left blank in CSV. Do not write demonstration or simulated generations here as experimental results. There are currently no result files, so the benchmark has not produced measurements yet.
