# Gap

## Demonstrated

Artificial Hivemind (arXiv 2510.22954v2), Section 4: on 750 (query, response) pairs, 50 open-ended queries with 15 responses each and 23 to 26 human ratings per pair on a 1 to 5 scale, model scores track the mean human rating less well when annotators disagree. For LM perplexity scorers the aggregate Spearman falls from .361 on all 750 items to .170 on the top 16 percent highest-entropy items (123 of 750). For Qwen2.5-0.5B-Instruct the per-model table gives 0.352 and 0.142. Assumptions: the correlation is pooled across all queries, the score is perplexity of the whole chat-formatted text (system prompt, query and response), and no confidence intervals are reported.

## Reproducible here

The released ratings are public (CC-BY-4.0) and the 0.5B model runs on a laptop CPU. The entropy split of the released data gives the paper's subset sizes exactly (123, 105, 90, 75, 63, 45, 30, 17). Scoring all 750 items with one forward pass each is a short CPU job. Reproduced here: the perplexity score and its pooled correlation, on a 150-item development slice before the seal.

## Weakness

1. The correlation is pooled over 50 queries. The perplexity covers the query and template tokens as well as the response, so part of the score varies only between queries. A pooled correlation can then reflect which queries get higher ratings, not which of the 15 responses to one query is better. The paper does not report a within-query correlation.
2. No uncertainty is reported. At 123 items the standard error of a Spearman near 0.15 is about 0.09, and the 50 queries are a clustered sample, so the gap between full and high-entropy subsets may not be resolved.
3. Response length is not controlled. Perplexity of free text often tracks length and style.

## Prior work

Not searched at quick depth. Inside the paper, Section 4 reports pooled correlations only, and Table 20 compares other disagreement-based subset rules, not within-query analysis or query-token masking. Whether later work does either was not checked (unrun).

## Outcomes

- Useful: the within-query correlation of negative response-only perplexity with mean rating is estimated with a 95 percent cluster-bootstrap interval of half-width at most 0.12, so it can be told apart from both zero and the pooled value.
- Tie: the within-query and pooled correlations differ by less than 0.10 with intervals that overlap; the paper's pooled number then stands as a fair summary of within-query ranking.
- Failure: the interval is too wide to tell any of the outcomes apart, or the perplexity reimplementation does not meet its fidelity tolerance.
