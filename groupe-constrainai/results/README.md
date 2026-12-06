# Benchmark result exports

Store each real experiment in its own dated subdirectory. A completed run contains `manifest.json` (run ID, task, suite, times, configuration and source hashes), `prompts.jsonl`, `generations.jsonl` (one raw record per actual attempt) and `evaluations.json` (post-generation metrics). Never combine smoke and full-suite rows or overwrite an earlier run. The notebook reads each folder independently and selects no more than one run per task by default; pin exact run IDs in its `EXPERIMENT_IDS` setting for a reproducible comparison.

Unavailable measurements should be JSON `null`. Do not write demonstration or simulated generations here as experimental results. The repository currently contains actual DSL experiments; JSON experiments are pending access to the configured local llama.cpp server and Q4_K_M model.
