# scripts

- `run_extension.py <run_name>`: the sealed extension run. Checks the seal, scores the evaluation cohort, then analyzes it, writing `results/runs/<run_name>/`. Refuses an existing run directory.
- `score_items.py <dev|eval> <out.jsonl>`: perplexity scores for one split.
- `analyze.py <dev|eval> <scores.jsonl> <out.json>`: correlations, D and its interval for one scored split.

Run them with `environment/.venv/bin/python -B`. Scoring loads Qwen2.5-0.5B-Instruct and takes 10 to 20 minutes on a laptop CPU.
