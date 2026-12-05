## Benchmark analysis

Open `benchmark_analysis.ipynb` from this directory after installing `requirements.txt`, or launch Jupyter from `groupe-constrainai/`. The notebook discovers experiment subdirectories in `results/` containing `manifest.json` and `evaluations.json`. It selects at most one run per task, preferring a complete `full` suite, and displays the selected run IDs. Set `EXPERIMENT_IDS` in the setup cell to pin exact runs and avoid mixing experiment versions.

The repository currently has real DSL results but no JSON or Z3 benchmark results. Missing task/method measurements remain missing; the notebook does not fabricate example values.
