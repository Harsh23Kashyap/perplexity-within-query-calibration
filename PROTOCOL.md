# Protocol: within-query versus pooled calibration of LM perplexity on Infinity-Chat ratings

## Status at registration

UNRUN; locally frozen on 2026-12-01. The baseline ran on the 150-item development slice only. No result on the evaluation cohort exists.

## Question

Does the paper's pooled correlation between negative perplexity and mean human rating (Artificial Hivemind, arXiv 2510.22954v2, Section 4; 0.352 for Qwen2.5-0.5B-Instruct on 750 items) measure how well the model ranks the 15 responses to one query, or mostly how queries differ from each other?

## Hypothesis

H1: on the evaluation cohort, the mean within-query Spearman of negative response-only perplexity with mean rating is lower than the pooled Spearman of the paper's full-sequence score, by at least 0.10.

Mechanism: full-sequence perplexity averages loss over the system prompt and query too, which are shared by all 15 responses to a query. On the development slice, query identity explains 0.73 of the variance in log full-sequence perplexity, so pooled correlation can be carried by between-query differences.

## Data

Released absolute ratings, liweijiang/infinite-chats-human-absolute at ref 845cd7bc, parquet sha256 2b187eda... (750 items, 50 queries by 15 responses, 23 to 26 ratings each, CC-BY-4.0). Mean rating = mean of `human_labels`. Entropy = log2 entropy of the labels over classes 1 to 5.

## Evaluation cohort

Rule fixed now: sort the 50 queries by sha256 of the query text; the first 10 are the development slice (150 items, used before the seal), the other 40 are the evaluation cohort (600 items). All 40 are used; see the Analysis plan for why 40 is the smallest size that clears the precision floor with margin. Rows 0 and 2 of the parquet are in the cohort and were scored once inside a unit test before the seal; the values were never printed or stored (results/exposure-ledger.md).

## Methods

Model Qwen2.5-0.5B-Instruct at revision 7ae5576 (model.safetensors sha256 fdf756fa...), CPU fp32, 8 threads. For each item, format [user query, assistant response] with the model's chat template (as in the paper), one forward pass, per-token NLL.
- Full-sequence perplexity: exp of the mean NLL over all predicted tokens (the paper's score; equal to exp(HF loss), checked in tests).
- Response-only perplexity: exp of the mean NLL over tokens after the assistant prefix (the template output for the user turn with the generation prompt).
- Score = negative perplexity. Correlation = Spearman (scipy), as in the authors' code.
Code: src/hivemind.py, scripts/score_items.py, scripts/analyze.py, scripts/run_extension.py.

## Control

Response length in characters as a scorer (equally informed: it uses only the response text). Reported pooled and within query. On the development slice, length gave a pooled Spearman of 0.505 and a within-query mean of -0.021 (sign as a positive-length scorer), which is why it is the control: it shows how far a pooled correlation can go without within-query ranking.

## Primary endpoint

D = (mean over the 40 queries of within-query Spearman of negative response-only perplexity with mean rating) minus (pooled Spearman of negative full-sequence perplexity with mean rating over the 600 items). Numerical target for H1: D at most -0.10 with the 95 percent cluster-bootstrap interval excluding 0.

## Analysis plan

- Independent unit: the query (40). Responses are clustered within queries.
- Interval: percentile cluster bootstrap over queries, 2000 resamples, seed 20261201.
- Discriminating power (development slice, one calculation): D on 10 queries was -0.331 with interval -0.532 to 0.012, half-width 0.272. Scaling by the square root of 10/n gives a projected half-width of 0.136 at 40 queries. Precision floor: half-width at most 0.15, so that the 0.10 margin and zero can be separated when D is near the dev value. The floor is projected to clear at 33 queries; a 10-query estimate of spread is itself uncertain by roughly a quarter, so all 40 are used as the smallest size with margin.
- Design change made before the seal: the paper's ordering (full set versus top 16 percent highest-entropy items) is not the primary endpoint. At the cohort size about 92 items are in the top 16 percent; with a standard error near 0.10 for that subset and the paper's gap of 0.21, the ordering would be resolved at about two standard errors at best. It is kept as a secondary measure.
- Tie: D inside plus or minus 0.10 and the whole interval inside plus or minus 0.25.
- Reverse: D at least +0.10 with the interval excluding 0.
- Inconclusive: any other outcome, including an interval half-width above 0.15.
- Minimum detectable effect: about 0.19 in absolute D at 80 percent power with a two-sided 0.05 test (2.8 times the projected standard error of 0.069).
- No discordant-pair floor applies (no paired binary outcome). Model scoring is deterministic; the only seed is the bootstrap seed.

## Secondary measures

- Pooled Spearman of full-sequence score on the cohort and on the top 16, 14, ..., 2 percent highest-entropy items (thresholds from all 750), compared with the paper's per-model row.
- Within-query mean for full-sequence perplexity and for length; pooled for response-only perplexity and length.
- Mechanism check: one-way R squared of log full-sequence perplexity on query identity in the cohort. If under 0.2, H1 loses its stated mechanism and the result is reported as such.
- Bootstrap interval for the within-query mean of response-only perplexity.

## Costs

About 38 minutes of CPU scoring (600 items at 3.8 s per item measured on the dev slice) plus about 2 minutes of bootstrap, one heavy slot. No GPU, no paid service, no network after the model is cached.

## Rerun tolerance

A clean rerun with the same lockfile must reproduce every perplexity to a relative 1e-4 and D to 0.005 (same CPU type). Across different CPUs or thread counts, D within 0.01.

## Failure handling

A failed step keeps its receipt and progress log in results/runs/<name>/. Fixes go in AMENDMENT-<n>.md and a new run name; results are never overwritten. If a hash check fails the run stops before scoring. If an item fails tokenization checks, the run stops and the failure is reported, not skipped.

## Validation scope

One model (0.5B), one dataset of 50 English queries, CPU fp32. The result says nothing about larger models, reward models or LM judges, which the paper also studies. The within-query correlation uses 15 responses per query, chosen by the authors through clustering, so it measures ranking among diverse responses, not among near-duplicates.

## Unrun

- The extension itself: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py ext-1`
- Clean rerun of the extension with a second run name.
- Novelty search (not searched at quick depth).
