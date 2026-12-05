# Feasibility

Checked 2026-12-01 on an Apple M4 Pro (14 cores), macOS, CPU only.

## Tools

- uv 0.11.31, CPython 3.12.13.
- Pins (environment/uv.lock, sha256 83d244eb7c5477bdddf89e221181baf1c86b52edf01d0a428b9fb75a3ccb47fc): torch 2.5.1, transformers 4.46.3, safetensors 0.4.5, huggingface_hub 0.26.2, numpy 1.26.4, pandas 2.2.3, pyarrow 18.0.0, scipy 1.14.1, pytest 8.3.3.

## Install commands used

```
cd environment
uv lock -p 3.12
uv sync -p 3.12
```

Model fetched with huggingface_hub.snapshot_download at revision 7ae557604adf67be50417f59c2c2f167def9a775, safetensors and tokenizer files only (command in environment/README.md). Download took about 3 minutes.

## Pinned inputs

- Ratings parquet: sha256 2b187edad8fbca1c059150b5f5b7d625c168dfcefff531d97f1ec64b21ef99b5 (750 rows).
- model.safetensors: sha256 fdf756fa7fcbe7404d5c60e26bff1a0c8b8aa1f72ced49e7dd0210fe288fb7fe (988,097,824 bytes), Apache-2.0.

## Preflight

- pytest: 5 of 5 passed, including the check that our full-sequence perplexity equals exp(HF loss) on 3 items and that the entropy split reproduces the paper's subset sizes (123, 105, 90, 75, 63, 45, 30, 17).
- Dev-slice scoring: 150 items in 564 s, so about 3.8 s per item with 8 threads while other heavy jobs shared the machine.
- Projected evaluation run: 600 items, about 38 minutes of scoring plus about 2 minutes of bootstrap. Fits one heavy slot.
- Disk: .venv 679 MB inside the package; model 0.99 GB in the shared cache.
