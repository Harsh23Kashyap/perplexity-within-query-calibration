# Substance

## What an expert learns

For Qwen2.5-0.5B-Instruct on the released Infinity-Chat absolute ratings, query identity explains 0.765 of the variance in log full-sequence perplexity, and response length alone reaches a pooled Spearman of 0.332 while ranking within queries at 0.062, so the paper's pooled correlation (0.303 here on 600 items) is not clean evidence of within-query ranking; the direct test, D = -0.154 (interval -0.324 to 0.023, 40 queries), is inconclusive.

## Strongest objection

The primary test is underpowered: with only 40 independent queries the interval half-width is 0.174, above the 0.15 floor, so the data cannot separate a real gap from no gap. The comparison also mixes two changes at once (pooled versus within-query, and full-sequence versus response-only scoring); the within-query mean of the full-sequence score (0.127) is close to the response-only one (0.148), which suggests the pooling, not the scoring span, carries most of D, but that split was not a registered endpoint.

## Auditor verdict

Accept. The primary test is inconclusive and the package says so wherever it reports it (FINDINGS.md, the site's first screen, the email). What an expert can use is the mechanism check (query identity explains 0.765 of log full-sequence perplexity variance on 600 items) beside the length control (0.332 pooled, 0.062 within queries): together they show the pooled correlation is weak evidence of within-query ranking. All 11 claims trace to run ext-1, which a separate validator recomputed and a clean rerun matched exactly. Not thin: a registered test, a control, a validator that rejected 7 of 7 planted corruptions, and a rerun, with the limits (one 0.5B model, 40 queries) stated beside the numbers.
