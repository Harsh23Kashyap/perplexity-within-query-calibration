# Findings: within-query versus pooled calibration of LM perplexity on Infinity-Chat ratings

Source paper: Artificial Hivemind (arXiv 2510.22954v2), Section 4, absolute-rating disagreement. Model Qwen2.5-0.5B-Instruct at revision 7ae5576, CPU fp32. Data: the released absolute ratings (750 items, 50 queries by 15 responses, CC-BY-4.0).

## Primary result (inconclusive)

On the 600-item evaluation cohort (40 queries by 15 responses), D = -0.154, with a 95 percent cluster-bootstrap interval of -0.324 to 0.023 (2000 resamples over the 40 queries). D is the mean within-query Spearman of negative response-only perplexity with mean rating, minus the pooled Spearman of negative full-sequence perplexity with mean rating.

- Pooled Spearman, full-sequence score, 600 items: 0.303.
- Mean within-query Spearman, response-only score, 40 queries: 0.148 (interval 0.069 to 0.225).

The protocol target was D at most -0.10 with the interval excluding 0. The point estimate is past -0.10, but the interval includes 0 and its half-width is 0.174, above the precision floor of 0.15 set before the run. By the sealed protocol the outcome is inconclusive. It does not support H1 and does not reject it.

## Control beside it

Response length, scored with longer responses ranked higher, uses only the response text. On the same 600 items it gives a pooled Spearman of 0.332 and a mean within-query Spearman of 0.062 over the 40 queries. Length alone gives a higher pooled correlation than the paper's perplexity score (0.332 against 0.303) while ranking responses inside a query close to chance. A pooled correlation of this size can arise without within-query ranking.

## Mechanism check

Query identity explains 0.765 of the variance in log full-sequence perplexity on the cohort (protocol floor 0.2). The shared system prompt and query dominate the full-sequence score, so the stated mechanism holds.

## Secondary measures

- Full-sequence score within query: mean Spearman 0.127 over 40 queries, against 0.303 pooled.
- Response-only score pooled: 0.195 on 600 items.
- Top 16 percent highest-entropy items (threshold from all 750): 92 of the 600 cohort items, pooled Spearman 0.109 against 0.303 on all 600. The paper reports 0.142 on 123 of 750 items against 0.352 on all 750. Same direction; at 92 items this gap is not resolved on its own.
- Development slice (150 items, 10 queries, used before the seal): pooled 0.459 against the paper's 0.352, inside the preset band of 0.152 to 0.552.

## Checks on the result

- Separately implemented local validation (no producer imports) recomputed every summary field from the per-item scores and the parquet: D = -0.1544 to 1e-9, both bootstrap intervals identical. 7 of 7 planted corruptions were rejected. 8 of 8 sealed files were unchanged.
- Clean rerun in the same locked environment: 600 of 600 items matched, maximum relative perplexity difference 0.0, every summary field identical, D -0.1544 in both runs.

## What failed

- The precision target: the projected half-width at 40 queries was 0.136; the observed half-width was 0.174. The 10-query development estimate of spread was too optimistic.
- The paper's main ordering (full set versus top 16 percent) was moved to a secondary measure before the seal because about 92 cohort items cannot resolve a gap of 0.21 by more than about two standard errors.

## Limits

- One model (0.5B), CPU fp32 rather than the paper's fp16 GPU, one dataset of 50 English queries. Nothing here covers larger models, reward models or LM judges, which the paper also studies.
- The cohort is 40 queries, the independent unit. Within-query Spearman uses 15 responses per query, chosen by the authors through clustering, so it measures ranking among diverse responses.
- Rows 0 and 2 of the parquet are in the cohort and were scored once inside a unit test before the seal; the values were never printed or stored.
- Novelty was not searched; the closest known work is the source paper.

## Unrun

- Validator on the rerun output: `environment/.venv/bin/python -B validate/validate_ext.py ext-2 results/ext-2-validation.json`. Not needed for the match, since the rerun is bit-identical to the first run.
- Novelty search.
- A larger cohort that could meet the 0.15 precision floor (the released data has 50 queries, 10 of them spent on development).
