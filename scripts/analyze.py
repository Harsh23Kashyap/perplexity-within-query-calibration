"""Correlations for one scored split. Writes a new JSON; never overwrites.

Usage: analyze.py <dev|eval> <scores.jsonl> <out.json>
"""
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, "../../toolkit")

import hivemind as hm  # noqa: E402
from prt import integrity  # noqa: E402

N_BOOT = 2000
SEED = 20261201


def query_r2(df, col):
    y = df[col].values
    fitted = df.groupby("qkey")[col].transform("mean").values
    return float(1 - np.sum((y - fitted) ** 2) / np.sum((y - y.mean()) ** 2))


def summarize(df, entropy_all):
    df = df.copy()
    df["neg_full"] = -df["full_ppl"]
    df["neg_resp"] = -df["resp_ppl"]
    df["neg_len"] = -df["resp_chars"]
    df["log_full"] = np.log(df["full_ppl"])

    def diff(b):
        return hm.within_query_mean(b, "neg_resp")[0] - hm.spearman(b["neg_full"], b["mean_rating"])

    out = {"items": int(len(df)), "queries": int(df["qkey"].nunique()),
           "pooled_full": hm.spearman(df["neg_full"], df["mean_rating"]),
           "pooled_resp": hm.spearman(df["neg_resp"], df["mean_rating"]),
           "pooled_len": hm.spearman(df["neg_len"], df["mean_rating"]),
           "query_r2_log_full_ppl": query_r2(df, "log_full")}
    for col in ("neg_full", "neg_resp", "neg_len"):
        m, rhos = hm.within_query_mean(df, col)
        out[f"within_{col}"] = m
        out[f"within_{col}_sd"] = float(np.std(rhos, ddof=1))
    out["primary_diff"] = diff(df)
    out["primary_diff_ci95"] = hm.cluster_bootstrap(df, diff, n_boot=N_BOOT, seed=SEED)
    out["within_neg_resp_ci95"] = hm.cluster_bootstrap(
        df, lambda b: hm.within_query_mean(b, "neg_resp")[0], n_boot=N_BOOT, seed=SEED)
    subsets = {}
    for p in hm.PERCENTS:
        mask = hm.high_entropy_mask(entropy_all, p)[df["row"].values]
        sub = df[mask]
        subsets[str(p)] = {"n": int(len(sub)),
                           "pooled_full": hm.spearman(sub["neg_full"], sub["mean_rating"]) if len(sub) > 2 else None}
    out["high_entropy"] = subsets
    return out


def main(split, scores_path, out_path):
    if split == "eval":
        changed = integrity.check_seal(PKG)
        if changed:
            raise SystemExit(f"seal check failed: {changed}")
    d = hm.load()
    s = pd.read_json(scores_path, lines=True)
    if len(s) != int((d["split"] == split).sum()):
        raise SystemExit("scores file does not cover the split")
    df = s.merge(d[["mean_rating", "entropy"]], left_on="row", right_index=True)
    res = summarize(df, d["entropy"].values)
    res["split"] = split
    with integrity.open_new(out_path) as f:
        json.dump(res, f, indent=1)
        f.write("\n")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:4])
