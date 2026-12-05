# Environment setup

Python 3.12 managed by uv (0.11.31 used here). From this folder:

```
uv sync -p 3.12 --frozen
```

This installs the pins in `uv.lock` (torch 2.5.1, transformers 4.46.3, safetensors 0.4.5, huggingface_hub 0.26.2, numpy 1.26.4, pandas 2.2.3, pyarrow 18.0.0, scipy 1.14.1, pytest 8.3.3) into `.venv`.

Inputs (kept outside the package, in the shared cache):

| Input | Source | Revision | File | sha256 |
|---|---|---|---|---|
| Ratings | https://huggingface.co/datasets/liweijiang/infinite-chats-human-absolute | 845cd7bc6a8854dbee1c5cb227ca85576fdaf47f | parquet, 750 rows | 2b187edad8fbca1c059150b5f5b7d625c168dfcefff531d97f1ec64b21ef99b5 |
| Model | https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct | 7ae557604adf67be50417f59c2c2f167def9a775 | model.safetensors (988,097,824 bytes) | fdf756fa7fcbe7404d5c60e26bff1a0c8b8aa1f72ced49e7dd0210fe288fb7fe |

Model download (needs network):

```
.venv/bin/python -c "from huggingface_hub import snapshot_download; snapshot_download('Qwen/Qwen2.5-0.5B-Instruct', revision='7ae557604adf67be50417f59c2c2f167def9a775', local_dir='<cache>/models/Qwen/Qwen2.5-0.5B-Instruct-7ae5576', allow_patterns=['*.json','*.safetensors','*.txt','LICENSE'])"
```

Paths to the cache are set in `src/hivemind.py` (ROOT). The scorer checks both sha256 values before it runs. No `trust_remote_code`, safetensors only, no credentials needed.

Tests: `.venv/bin/python -m pytest -q ../tests`.
