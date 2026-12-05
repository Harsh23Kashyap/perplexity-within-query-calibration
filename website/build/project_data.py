"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed.

Run with the package venv (it reads the released parquet with pandas):
../environment/.venv/bin/python build/project_data.py
"""
import hashlib
import json
import os

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
PARQUET = os.path.abspath(os.path.join(PKG, "..", "..", "cache", "datasets", "infinity-chat", "infinite-chats-human-absolute.parquet"))
RUN = "results/runs/ext-1"
EXCERPT = 420

# Each scorer ranks a response higher when its value is higher, matching the summary's sign conventions.
SCORERS = {
    "resp": ("response-only perplexity, lower ranked higher", lambda r: -r["resp_ppl"]),
    "full": ("full-sequence perplexity, lower ranked higher", lambda r: -r["full_ppl"]),
    "len": ("response length, longer ranked higher", lambda r: float(r["resp_chars"])),
}


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
        assert sha256(PARQUET) == rec["data"]["parquet_sha256"], "parquet changed after validation"

    summary = json.load(open(os.path.join(PKG, RUN, "eval-summary.json")))
    rows = [json.loads(line) for line in open(os.path.join(PKG, RUN, "eval-scores.jsonl"))]
    table = pd.read_parquet(PARQUET)

    by_query = {}
    for r in rows:
        src = table.iloc[r["row"]]
        labels = [int(x) for x in src["human_labels"]]
        by_query.setdefault(r["qkey"], {"query": src["user_query"], "items": []})["items"].append({
            "row": r["row"],
            "excerpt": src["response"][:EXCERPT],
            "truncated": len(src["response"]) > EXCERPT,
            "mean_rating": float(np.mean(labels)),
            "votes": [labels.count(k) for k in range(1, 6)],
            "resp_ppl": r["resp_ppl"],
            "full_ppl": r["full_ppl"],
            "resp_chars": r["resp_chars"],
        })

    cases = []
    for qkey, q in sorted(by_query.items()):
        ratings = [i["mean_rating"] for i in q["items"]]
        rho = {k: float(spearmanr([f(i) for i in q["items"]], ratings).statistic) for k, (_, f) in SCORERS.items()}
        cases.append({"qkey": qkey, "query": q["query"], "rho": rho, "items": q["items"]})

    # The per-query values must reproduce the validated means exactly, or the bench would show different numbers.
    for k, field, sign in (("resp", "within_neg_resp", 1), ("full", "within_neg_full", 1), ("len", "within_neg_len", -1)):
        assert abs(np.mean([c["rho"][k] for c in cases]) - sign * summary[field]) < 1e-9, f"{k} mean differs from {field}"

    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
        "run": RUN,
        "parquet_sha256": sha256(PARQUET),
        "scorers": {k: label for k, (label, _) in SCORERS.items()},
        "cases": cases,
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), len(cases), "cases")


if __name__ == "__main__":
    main()
