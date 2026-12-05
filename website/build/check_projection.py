"""Compare every field in dist/data.json back to claims.json, the validated run and the released parquet. Exit 1 on any difference.

Run with the package venv: ../environment/.venv/bin/python build/check_projection.py
"""
import hashlib
import json
import os
import sys

import pandas as pd
from scipy.stats import spearmanr

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")
PARQUET = os.path.abspath(os.path.join(PKG, "..", "..", "cache", "datasets", "infinity-chat", "infinite-chats-human-absolute.parquet"))
SIGN = {"resp": ("resp_ppl", -1), "full": ("full_ppl", -1), "len": ("resp_chars", 1)}


def main():
    data = json.load(open(DIST))
    problems = []
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    if {c["id"] for c in data["claims"]} != set(claims):
        problems.append("claim ids differ from claims.json")
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src or src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the body")
    rows = {json.loads(l)["row"]: json.loads(l) for l in open(os.path.join(PKG, data["run"], "eval-scores.jsonl"))}
    table = pd.read_parquet(PARQUET)
    seen = set()
    for case in data["cases"]:
        for it in case["items"]:
            seen.add(it["row"])
            r, src = rows.get(it["row"]), table.iloc[it["row"]]
            labels = [int(x) for x in src["human_labels"]]
            if r is None or r["qkey"] != case["qkey"]:
                problems.append(f"row {it['row']} not in the run under {case['qkey'][:8]}")
                continue
            if (it["resp_ppl"], it["full_ppl"], it["resp_chars"]) != (r["resp_ppl"], r["full_ppl"], r["resp_chars"]):
                problems.append(f"row {it['row']} scores differ from the run")
            if it["votes"] != [labels.count(k) for k in range(1, 6)] or abs(it["mean_rating"] - sum(labels) / len(labels)) > 1e-12:
                problems.append(f"row {it['row']} ratings differ from the parquet")
            if src["user_query"] != case["query"] or not src["response"].startswith(it["excerpt"]):
                problems.append(f"row {it['row']} text differs from the parquet")
        ratings = [i["mean_rating"] for i in case["items"]]
        for k, (field, sign) in SIGN.items():
            rho = spearmanr([sign * i[field] for i in case["items"]], ratings).statistic
            if abs(rho - case["rho"][k]) > 1e-12:
                problems.append(f"{case['qkey'][:8]} {k} Spearman differs")
    if seen != set(rows):
        problems.append(f"cases cover {len(seen)} rows, run has {len(rows)}")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS", f"({len(data['cases'])} cases, {len(seen)} rows)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
