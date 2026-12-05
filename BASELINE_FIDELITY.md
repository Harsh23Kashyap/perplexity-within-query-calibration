# Baseline fidelity

Written 2026-12-01 before the baseline ran. Verdict appended after the run.

## Reported

Artificial Hivemind (arXiv 2510.22954v2), Section 4, Figure 10(b), and the appendix per-model table for absolute-rating disagreement (PDF page 61). Model Qwen/Qwen2.5-0.5B-Instruct, score = negative perplexity of the chat-formatted [user query, response] text, metric = Spearman correlation with the mean human rating, pooled across queries.

- All 750 items: 0.352.
- Top 16 percent highest-entropy items (123 of 750): 0.142.
- Ordering the paper draws from this: the correlation on the full set is higher than on the high-disagreement subset.

The authors release ratings but no perplexity outputs or logs, so this baseline is a fresh scoring run, not a replay.

## Ours

- Same model revision (7ae5576), same released ratings (750 items, parquet sha256 2b187eda...), same entropy rule (log2 over classes 1 to 5, items at or above the (100 - p) percentile of all 750).
- Separately implemented: no code is copied from the authors' unlicensed repository.
- CPU, fp32, instead of the paper's CUDA fp16.
- Development slice only: the 10 of 50 queries whose sha256(query text) sort first, 150 of 750 items. The other 40 queries (600 items) are held out as the evaluation cohort and are not scored before the seal.
- High-entropy items in the slice use the threshold computed on all 750 (entropy depends only on the human labels, so no model output from the held-out items is seen).

## Tolerance

Stated before running.

- Pooled Spearman on the 150-item slice: positive, and within 0.20 of 0.352 (so 0.152 to 0.552). The width reflects a 150-item, 10-query sample: the slice estimate can differ from the 750-item value by about two standard errors even with an exact reimplementation.
- Ordering: the slice's high-entropy (top 16 percent) correlation is lower than its pooled correlation. This is reported but not required, because the slice holds roughly 25 such items and its correlation has a standard error near 0.2.
- Implementation check (required): on 3 items, our full-sequence perplexity matches exp(HF model loss with labels = input ids) to a relative 1e-4.

## Verdict

Within tolerance (actual local execution, 2026-12-01, development slice only).

- Run: 150 of 150 dev items scored in 564 s on an Apple M4 Pro CPU (receipt results/baseline/receipt-dev-score.json.gz, scores results/baseline/dev-scores.jsonl, summary results/baseline/dev-summary.json).
- Pooled Spearman of negative perplexity with mean rating: 0.459 on 150 items (10 queries). Paper on 750 items: 0.352. Inside the stated band 0.152 to 0.552.
- Ordering: high-entropy top 16 percent (31 of the 150 dev items, threshold from all 750) gives 0.081, lower than 0.459. Same direction as the paper (0.142 versus 0.352). With 31 items this is not a resolved difference on its own.
- Implementation check: 3 of 3 items matched exp(HF loss) to a relative 1e-4 (pytest, 5 of 5 tests passed).
- Not a replay: the authors release no perplexity outputs, so per-item agreement with their scores cannot be checked.
