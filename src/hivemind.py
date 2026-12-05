"""Perplexity scoring and disagreement splits for the Infinity-Chat absolute ratings (separate reimplementation)."""
import hashlib
import math

import numpy as np
import pandas as pd
from scipy import stats

ROOT = "../.."
DATA = f"{ROOT}/cache/datasets/infinity-chat/infinite-chats-human-absolute.parquet"
DATA_SHA256 = "2b187edad8fbca1c059150b5f5b7d625c168dfcefff531d97f1ec64b21ef99b5"
MODEL_DIR = f"{ROOT}/cache/models/Qwen/Qwen2.5-0.5B-Instruct-7ae5576"
MODEL_SHA256 = "fdf756fa7fcbe7404d5c60e26bff1a0c8b8aa1f72ced49e7dd0210fe288fb7fe"
PERCENTS = (16, 14, 12, 10, 8, 6, 4, 2)
DEV_QUERIES = 10


def label_entropy(labels, classes=(1, 2, 3, 4, 5)):
    labels = list(labels)
    h = 0.0
    for c in classes:
        p = labels.count(c) / len(labels)
        if p > 0:
            h -= p * math.log2(p)
    return h


def query_key(q):
    return hashlib.sha256(q.encode("utf-8")).hexdigest()


def load():
    d = pd.read_parquet(DATA)
    d["mean_rating"] = d["human_labels"].apply(lambda x: float(np.mean(x)))
    d["entropy"] = d["human_labels"].apply(label_entropy)
    d["qkey"] = d["user_query"].apply(query_key)
    order = sorted(d["qkey"].unique())
    dev = set(order[:DEV_QUERIES])
    d["split"] = np.where(d["qkey"].isin(dev), "dev", "eval")
    return d


def high_entropy_mask(entropy_all, p):
    """Paper rule: entropy at or above the (100 - p) percentile of all 750 items."""
    thr = np.percentile(entropy_all, 100 - p)
    return entropy_all >= thr


def token_nll(model, tokenizer, query, response):
    """Per-token NLL of the chat-formatted [user, assistant] text, and where the assistant turn starts."""
    import torch
    full = tokenizer.apply_chat_template(
        [{"role": "user", "content": query}, {"role": "assistant", "content": response}], tokenize=False)
    prefix = tokenizer.apply_chat_template([{"role": "user", "content": query}], tokenize=False,
                                           add_generation_prompt=True)
    ids = tokenizer(full, return_tensors="pt").input_ids
    pre = tokenizer(prefix, return_tensors="pt").input_ids
    if not full.startswith(prefix) or not torch.equal(ids[0, :pre.shape[1]], pre[0]):
        raise ValueError("assistant prefix does not tokenize as a prefix of the full text")
    with torch.no_grad():
        logits = model(ids).logits[0, :-1].float()
    nll = torch.nn.functional.cross_entropy(logits, ids[0, 1:], reduction="none")
    return nll.numpy(), pre.shape[1]


def ppl_scores(nll, prefix_len):
    """Full-sequence perplexity (the paper's, equal to the HF loss over all shifted tokens) and response-only."""
    full = math.exp(float(np.mean(nll)))
    resp = math.exp(float(np.mean(nll[prefix_len - 1:])))
    return full, resp


def spearman(x, y):
    r = stats.spearmanr(x, y).statistic
    return float(r)


def within_query_mean(df, score_col, rating_col="mean_rating"):
    rhos = []
    for _, g in df.groupby("qkey"):
        if g[score_col].nunique() > 1 and g[rating_col].nunique() > 1:
            rhos.append(spearman(g[score_col], g[rating_col]))
    return float(np.mean(rhos)), rhos


def cluster_bootstrap(df, fn, n_boot=2000, seed=0):
    """Percentile CI resampling whole queries with replacement."""
    rng = np.random.default_rng(seed)
    keys = df["qkey"].unique()
    groups = {k: g for k, g in df.groupby("qkey")}
    out = []
    for _ in range(n_boot):
        pick = rng.choice(keys, size=len(keys), replace=True)
        b = pd.concat([groups[k].assign(qkey=f"{k}-{i}") for i, k in enumerate(pick)])
        out.append(fn(b))
    return float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))
