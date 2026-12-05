# Claims

Every sentence and number that may appear on the site or in the email. Machine copy: claims.json.

## C1 (actual local execution)

On 600 items (40 queries), D = -0.154 with a 95 percent cluster-bootstrap interval of -0.324 to 0.023; the interval includes 0 and its half-width 0.174 is above the 0.15 floor, so the result is inconclusive.

Evidence: `results/runs/ext-1/eval-summary.json#/primary_diff`, `results/runs/ext-1/eval-summary.json#/primary_diff_ci95`, `results/extension-run.json#/primary_endpoint`, `PROTOCOL.md`

## C2 (actual local execution)

The pooled Spearman of the full-sequence score is 0.303 on 600 items; the mean within-query Spearman of the response-only score is 0.148 over 40 queries (interval 0.069 to 0.225).

Evidence: `results/runs/ext-1/eval-summary.json#/pooled_full`, `results/runs/ext-1/eval-summary.json#/within_neg_resp`, `results/runs/ext-1/eval-summary.json#/within_neg_resp_ci95`

## C3 (actual local execution)

Response length as a scorer gives a pooled Spearman of 0.332 and a mean within-query Spearman of 0.062 on the same 600 items.

Evidence: `results/runs/ext-1/eval-summary.json#/pooled_len`, `results/runs/ext-1/eval-summary.json#/within_neg_len`

## C4 (actual local execution)

Query identity explains 0.765 of the variance in log full-sequence perplexity (floor 0.2).

Evidence: `results/runs/ext-1/eval-summary.json#/query_r2_log_full_ppl`, `PROTOCOL.md`

## C5 (actual local execution)

Within query, the full-sequence score has a mean Spearman of 0.127; pooled, the response-only score has 0.195.

Evidence: `results/runs/ext-1/eval-summary.json#/within_neg_full`, `results/runs/ext-1/eval-summary.json#/pooled_resp`

## C6 (actual local execution)

On the top 16 percent highest-entropy items (92 of 600) the pooled Spearman is 0.109 against 0.303 on all 600; the paper reports 0.142 on 123 of 750 against 0.352 on all 750.

Evidence: `results/runs/ext-1/eval-summary.json#/high_entropy/16`, `SELECTION.md`, `BASELINE_FIDELITY.md`

## C7 (actual local execution)

On the 150-item development slice (10 queries) the pooled Spearman is 0.459 against the paper's 0.352, inside the preset band of 0.152 to 0.552.

Evidence: `results/baseline/dev-summary.json#/pooled_full`, `BASELINE_FIDELITY.md`

## C8 (separately implemented local validation)

An independent validator recomputed every summary field (D = -0.1544 to 1e-9) and rejected 7 of 7 planted corruptions; 8 of 8 sealed files were unchanged.

Evidence: `results/ext-1-validation.json#/passed`, `results/ext-1-validation.json#/corruption_tests`

## C9 (clean rerun)

A clean rerun matched on 600 of 600 items with a maximum relative perplexity difference of 0.0 and identical summary fields.

Evidence: `results/rerun.json#/matched`, `results/rerun.json#/max_relative_ppl_difference`

## C10 (locally frozen)

The protocol, runners, tests and lockfile were sealed before the evaluation cohort was scored; the projected half-width was 0.136 at 40 queries.

Evidence: `results/freeze.json`, `PROTOCOL.md`

## C11 (actual local execution)

Scope: one 0.5B model on CPU fp32, 50 English queries by 15 responses, 10 of them used for development.

Evidence: `PROTOCOL.md`
