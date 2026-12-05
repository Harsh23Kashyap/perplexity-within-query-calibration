# Ideas

## Candidates

1. Within-query versus pooled correlation. Compute Spearman inside each query (15 responses), average over queries, and compare with the paper's pooled number on the same items. Tests whether the score ranks responses to one query or mostly separates queries.
2. Response-only perplexity. Mask the system prompt, query and template tokens so that only the assistant turn is scored. Tests whether query tokens carry the pooled signal.
3. Length control. Compare against negative response length as a scorer, and report the partial correlation of perplexity with rating given length.
4. Cluster-bootstrap intervals for every row of the paper's per-model table at 0.5B, resampling queries, to see which steps of the full to top 2 percent decline are resolved.

## Novelty check

Not searched (quick depth). Closest paper already met in the reading: Artificial Hivemind itself (arXiv 2510.22954v2), whose Section 4 and Table 20 report pooled correlations under several disagreement-based subset rules but no within-query correlation, no response-only masking and no intervals. No other paper was checked, so novelty is not claimed.

## Chosen hypothesis

Candidates 1 and 2 combined, with candidate 3 as the control.

Mechanism: the paper's perplexity averages loss over all tokens, including the shared system prompt and query, which are identical for the 15 responses to one query. That shared part shifts every response of a query by a similar amount, so pooled correlation can pick up query-level differences in rating. Masking to the response and correlating within query removes that path.

Hypothesis H1: on the 40 held-out queries, the mean within-query Spearman of negative response-only perplexity with mean human rating is lower than the pooled Spearman of the paper's full-sequence score on the same 600 items, by at least 0.10.

Outcomes that can be told apart:
- H1 supported: the within-query mean is at least 0.10 below the pooled value and the bootstrap interval of the difference excludes 0.
- Tie: the difference lies inside plus or minus 0.10 and its interval does too.
- Reverse: the within-query mean exceeds the pooled value by at least 0.10.
- Inconclusive: the interval of the difference is wider than the gaps above.

Mechanism check: the share of variance in log full-sequence perplexity explained by query identity (one-way R squared). If it is small (under 0.2), the query path cannot carry much of the pooled correlation and H1 loses its reason.
