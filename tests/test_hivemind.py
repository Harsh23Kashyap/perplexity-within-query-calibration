import math
import os
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
import hivemind as hm  # noqa: E402


def test_entropy_values():
    assert hm.label_entropy([3] * 25) == 0.0
    assert math.isclose(hm.label_entropy([1, 2, 3, 4, 5]), math.log2(5))
    assert math.isclose(hm.label_entropy([4, 4, 5, 5]), 1.0)


def test_split_and_subset_sizes():
    d = hm.load()
    assert len(d) == 750 and d["qkey"].nunique() == 50
    assert (d["split"] == "dev").sum() == 150
    sizes = [int(hm.high_entropy_mask(d["entropy"].values, p).sum()) for p in hm.PERCENTS]
    assert sizes == [123, 105, 90, 75, 63, 45, 30, 17]


def test_ppl_scores_masking():
    nll = np.array([1.0, 1.0, 3.0, 3.0])
    full, resp = hm.ppl_scores(nll, prefix_len=3)
    assert math.isclose(full, math.exp(2.0))
    assert math.isclose(resp, math.exp(3.0))


def test_within_query_mean_and_bootstrap():
    df = pd.DataFrame({"qkey": ["a"] * 4 + ["b"] * 4, "s": [1, 2, 3, 4, 4, 3, 2, 1],
                       "mean_rating": [1, 2, 3, 4, 1, 2, 3, 4]})
    m, rhos = hm.within_query_mean(df, "s")
    assert rhos == [1.0, -1.0] and m == 0.0
    lo, hi = hm.cluster_bootstrap(df, lambda b: hm.within_query_mean(b, "s")[0], n_boot=200)
    assert -1.0 <= lo <= hi <= 1.0


@pytest.mark.skipif(not os.path.exists(os.path.join(hm.MODEL_DIR, "model.safetensors")), reason="model not cached")
def test_full_ppl_matches_hf_loss():
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    tok = AutoTokenizer.from_pretrained(hm.MODEL_DIR)
    model = AutoModelForCausalLM.from_pretrained(hm.MODEL_DIR, torch_dtype=torch.float32, use_safetensors=True)
    model.eval()
    d = hm.load()
    for _, row in d[d["split"] == "dev"].head(3).iterrows():
        nll, pre = hm.token_nll(model, tok, row["user_query"], row["response"])
        full, _ = hm.ppl_scores(nll, pre)
        text = tok.apply_chat_template([{"role": "user", "content": row["user_query"]},
                                        {"role": "assistant", "content": row["response"]}], tokenize=False)
        ids = tok(text, return_tensors="pt").input_ids
        with torch.no_grad():
            ref = math.exp(model(ids, labels=ids).loss.item())
        assert abs(full - ref) / ref < 1e-4
