# Exposure ledger

What has been seen before the seal, so the evaluation cohort stays untouched.

| Date | What was looked at | Items | Model outputs seen |
|---|---|---|---|
| 2026-12-01 | Human labels and entropy of all 750 items (to check the paper's subset sizes and set the high-entropy thresholds) | 750 of 750 | none |
| 2026-12-01 | Row 0 text and schema | 1 of 750 | none |
| 2026-12-01 | Unit test: perplexity of the first 3 rows (implementation check only; values not inspected or used in any design choice) | 3 of 750 | perplexity values asserted equal to the HF loss, not printed |
| 2026-12-01 | Baseline scoring and correlations on the development slice (10 queries) | 150 of 750 | yes, dev slice only |

Evaluation cohort: the other 40 queries, 600 items. No model score of these items is computed before the seal, except rows 0 and 2: the first test run used rows 0 to 2, and rows 0 and 2 are in the evaluation cohort. Their perplexities were only asserted against the HF loss inside pytest and never printed or stored. The test was then changed to use the first 3 development rows.
