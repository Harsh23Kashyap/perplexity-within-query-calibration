# Data and licenses

| Item | Source | Revision | License | How it is used here |
|---|---|---|---|---|
| Infinity-Chat absolute ratings (750 query-response pairs, 23 to 26 ratings each) | https://huggingface.co/datasets/liweijiang/infinite-chats-human-absolute | 845cd7bc6a8854dbee1c5cb227ca85576fdaf47f | CC BY 4.0 (dataset tag) | Scored and analyzed; not bundled. Response excerpts (up to 420 characters) and vote counts for the 40 evaluation prompts are in `website/public/data.json`, with attribution. |
| Infinity-Chat pairwise ratings | https://huggingface.co/datasets/liweijiang/infinite-chats-human-pairwise | e852eba42ac23a4cfa0f8e16ae264883ae11c361 | CC BY 4.0 (dataset tag) | Inspected only. |
| Qwen2.5-0.5B-Instruct | https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct | 7ae557604adf67be50417f59c2c2f167def9a775 | Apache License 2.0 | Used to compute perplexity; weights are not bundled. |
| Artificial Hivemind paper | https://arxiv.org/abs/2510.22954v2 | v2 | arXiv license of the authors' choice | Cited; not redistributed. |
| Authors' analysis code | https://github.com/liweijiang/artificial-hivemind | ff3b875 | No license file | Read only on the author's laptop; nothing copied. The scorer in `src/` is a separate implementation. |
| Our code, scripts, tests, validators and site | this repository | | MIT (`LICENSE`) | |

The released rows carry no annotator identifiers. Per-item scores in `results/` are derived from the CC BY 4.0 data and keep that attribution.
