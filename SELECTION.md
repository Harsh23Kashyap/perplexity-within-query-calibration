# Paper selection

Speed rule for this package: at most 2 candidates, take the first that passes the feasibility gate. Candidate 1 passed, so candidate 2 was not gated. Checked 2026-12-01.

## Candidate 1: Artificial Hivemind: The Open-Ended Homogeneity of Language Models (and Beyond)

- Venue and year: NeurIPS 2025 Datasets and Benchmarks track (oral), per the arXiv comment. arXiv 2510.22954v2.
- Authors: Liwei Jiang, Yuanjun Chai, Margaret Li, Mickel Liu, Raymond Fok, Nouha Dziri, Yulia Tsvetkov, Maarten Sap, Alon Albalak, Yejin Choi. Maarten Sap is author 8 of 10, affiliation Carnegie Mellon University in the paper's author block (verified in the arXiv LaTeX source).
- Open access: https://arxiv.org/abs/2510.22954v2
- Code: https://github.com/liweijiang/artificial-hivemind (commit ff3b875). No LICENSE file in the repository. The code is read only in private/ and the mechanism will be reimplemented.
- Data: Hugging Face datasets liweijiang/infinite-chats-human-absolute (750 query-response pairs, 23 to 26 ratings each) and liweijiang/infinite-chats-human-pairwise (500 pairs), both tagged CC-BY-4.0. No annotator identifiers in the released rows.
- Result to reproduce: Section 4, Figure 10(b) and the appendix per-model table for absolute-rating disagreement (LaTeX label tab:abs_disagree_breakdown_human_vs_models, PDF page 61). Spearman correlation between negative LM perplexity and mean human rating on all 750 items, then on the top 16, 14, ..., 2 percent highest-entropy items. For Qwen/Qwen2.5-0.5B-Instruct the paper reports 0.352 on the full set and 0.142 at the top 16 percent (n = 123).
- Feasibility gate:
  - Authorship: pass (CMU affiliation in the paper).
  - Access: pass (arXiv, public HF datasets, not gated).
  - Artifact: pass with a caveat. The scoring script is short (97 lines) and uses pip packages (transformers, torch); no license, so reimplemented.
  - Data: pass (released annotation data, CC-BY-4.0, no new participants, no scraping).
  - Compute fit: pass. One forward pass per item with a 0.5B model (Apache-2.0, safetensors) on 750 items. Estimate under 10 minutes per run on a laptop CPU, so a run plus its clean rerun stays under 30 minutes. Not measured yet (unrun).
  - Scale: pass. The paper reports the full per-model table, so the smallest listed model is a direct target, not a scaled-down proxy. The released subset sizes (123, 105, 90, 75, 63, 45, 30, 17 of 750) match the paper exactly in a local check of the entropy split.
- Substance scores:
  - Scientific value 22/30: a clear, checkable claim about evaluator calibration under human disagreement.
  - Centrality 20/25: the calibration study is one of the paper's two main findings.
  - Headroom 15/20: the subsets are small (17 to 123 items), so confidence intervals and alternative disagreement measures are open.
  - Scale invariance 13/15: same model, same data as the paper.
  - Application and fit 8/10: matches his stated AI safety and social intelligence areas.
  - Total 78/100.

## Candidate 2: Rejected Dialects: Biases Against African American Language in Reward Models

- arXiv 2502.12858 (2025), Maarten Sap listed as author 6 of 6 in the screen record.
- Not gated. Candidate 1 passed first, and the speed rule says to stop there. Its authorship, code, data and license were not checked.

## Ethics check

- Data are released annotation ratings and released model responses under CC-BY-4.0. No new participants, no scraping, no attempt to link ratings to annotators (the release has no annotator IDs, only form and question numbers).
- The study only re-scores released text with a small open model. No generation of harmful content.

## Chosen paper

Winner: Artificial Hivemind (arXiv 2510.22954v2). It passed every gate with public data and a CPU-sized primary experiment, and the paper reports the exact per-model target numbers for the 0.5B model.
