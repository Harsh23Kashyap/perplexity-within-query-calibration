# tests

`test_hivemind.py` covers entropy values, split and subset sizes, perplexity masking, the within-query mean and bootstrap, and (when the model is cached) that the full-sequence perplexity matches the Hugging Face loss. Run: `environment/.venv/bin/python -B -m pytest -q tests`. It needs the ratings parquet in the shared cache.
