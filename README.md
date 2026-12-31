# Within-query versus pooled calibration of LM perplexity on Infinity-Chat ratings

[Study website](https://harsh23kashyap.github.io/perplexity-within-query-calibration/)

An independent study built on the paper "Artificial Hivemind: The Open-Ended Homogeneity of Language Models (and Beyond)" (Jiang et al., arXiv 2510.22954v2, NeurIPS 2025 Datasets and Benchmarks). It reproduces one result from Section 4 for one small model, tests a follow-up question, and includes a static site where a reader can inspect each of the 40 evaluation prompts.

## The question

The paper reports a Spearman correlation between negative LM perplexity and mean human rating, pooled over all 750 rated query-response pairs. Pooling mixes two things: how well a model ranks responses to the same query, and how much whole queries differ. This study asks how much of the pooled correlation survives when the correlation is computed inside each query.

## The finding

On the 600-item evaluation cohort (40 queries by 15 responses), with Qwen2.5-0.5B-Instruct at revision 7ae5576 on CPU in fp32:

- Pooled Spearman, full-sequence perplexity score: 0.303 on 600 items.
- Mean within-query Spearman, response-only score: 0.148 over 40 queries (95 percent interval 0.069 to 0.225).
- Primary endpoint D (within-query minus pooled): -0.154, 95 percent cluster-bootstrap interval -0.324 to 0.023 over the 40 queries.

The target set before the run was D at most -0.10 with the interval excluding 0, at a half-width no larger than 0.15. The interval includes 0 and its half-width is 0.174, so the result is inconclusive. It neither supports nor rejects the hypothesis.

Control, beside it: response length alone (longer ranked higher) gives a pooled Spearman of 0.332 on the same 600 items and a mean within-query Spearman of 0.062 over 40 queries. A pooled correlation of this size can arise with near-chance ranking inside queries. Query identity explains 0.765 of the variance in log full-sequence perplexity (floor 0.2).

## What was reproduced, extended and built

- Reproduced (development slice, 150 items, 10 queries, before the seal): pooled Spearman 0.459 against the paper's 0.352 on 750, inside the preset band of 0.152 to 0.552. The perplexity scorer was reimplemented from the paper's description; the authors' code has no license and is not included.
- Extended and measured: the within-query endpoint above, registered in `PROTOCOL.md` and sealed before the run (`results/freeze.json`).
- Secondary: the top 16 percent highest-entropy items in the cohort (92 of 600) give a pooled Spearman of 0.109 against 0.303 on all 600; the paper reports 0.142 on 123 of 750. Same direction, not resolved at 92 items.
- The site (`website/`) shows the question, the paper's result, this result with the length control, and a query bench: pick one of the 40 prompts, see its 15 responses with vote tallies, switch between 3 scorers and export a ranking card that `website/tools/check_export.py` can accept or reject.

## Install and run

Python environment (uv, Python 3.12, pins in `environment/uv.lock`):

```
cd environment && uv sync -p 3.12 --frozen
```

The ratings parquet and the model weights live outside this folder; `environment/README.md` gives the source, revision and sha256 for each and the download command. The cache path is set in `src/hivemind.py` (`ROOT`).

- Tests: `environment/.venv/bin/python -B -m pytest -q tests`
- Extension run (about 10 to 20 minutes on a laptop CPU): `environment/.venv/bin/python -B scripts/run_extension.py <run_name>`
- Validator (separate implementation, no producer imports): `environment/.venv/bin/python -B validate/validate_ext.py <run_name> results/<run_name>-validation.json`
- Rerun comparison: `environment/.venv/bin/python -B validate/compare_rerun.py ext-1 <run_name> "<command used>"`
- Site: `cd website && npm ci && npm run build && npm run check`, preview with `npm run preview` (binds 127.0.0.1)
- Export check: `python3 website/tools/check_export.py <card.json>`

## Evidence labels

- `actual local execution`: the extension run ext-1 (results/runs/ext-1).
- `separately implemented local validation`: validate/validate_ext.py on ext-1, 7 of 7 planted corruptions rejected.
- `clean rerun`: ext-2, 600 of 600 items identical, D -0.1544 in both.
- `locally frozen`: PROTOCOL.md and its code, sealed before ext-1.
- `locally QA checked`: the site, 40 of 40 QA checks on the final build.
- `awaiting deployment`: the site has not been hosted.
- `unrun`: the validator on ext-2, a novelty search, a larger cohort.

## Limits

- One 0.5B model, CPU fp32 rather than the paper's fp16 GPU, one dataset of 50 English queries. Larger models, reward models and LM judges, which the paper also studies, are not covered.
- 40 queries are the independent unit, which is too few for the 0.15 precision floor; the released data has 50 queries and 10 were spent on development.
- The 15 responses per query were chosen by the authors through clustering, so within-query Spearman measures ranking among diverse responses.
- Two cohort rows were scored once inside a unit test before the seal; the values were never printed or stored (`results/exposure-ledger.md`).

## Licenses and credits

Our code is MIT (`LICENSE`). Data and model licenses are in `DATA_AND_LICENSES.md`; credits in `THIRD_PARTY_NOTICES.md`. The ratings are from the Infinity-Chat release by the paper's authors (CC BY 4.0).

This study was done with AI assistance and checked by the author. It is independent work and is not affiliated with or endorsed by the paper's authors or their institutions.
