"""Independent validator for one extension run (does not import the producer code).

Recomputes the primary endpoint D and every count in eval-summary.json from the raw
eval-scores.jsonl, the released parquet and the definitions in PROTOCOL.md, then checks
that planted corruptions are rejected.

Usage: validate_ext.py <run_name> <out.json>
"""
import copy
import hashlib
import json
import math
import os
import sys

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(PKG))
DATA = os.path.join(ROOT, "cache/datasets/infinity-chat/infinite-chats-human-absolute.parquet")
DATA_SHA = "2b187edad8fbca1c059150b5f5b7d625c168dfcefff531d97f1ec64b21ef99b5"
TOL_EXACT = 1e-9
TOL_BOOT = 0.01
PERCENTS = (16, 14, 12, 10, 8, 6, 4, 2)


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def rho(x, y):
    return float(spearmanr(x, y).statistic)


def entropy5(labels):
    n = len(labels)
    return -sum((labels.count(c) / n) * math.log2(labels.count(c) / n) for c in range(1, 6) if labels.count(c))


def load_data():
    d = pd.read_parquet(DATA)
    d["mean_rating"] = [float(np.mean(x)) for x in d["human_labels"]]
    d["entropy"] = [entropy5(list(x)) for x in d["human_labels"]]
    d["qkey"] = [hashlib.sha256(q.encode("utf-8")).hexdigest() for q in d["user_query"]]
    keys = sorted(set(d["qkey"]))
    d["is_eval"] = ~d["qkey"].isin(set(keys[:10]))
    return d


def within(groups, col):
    vals = []
    for g in groups:
        if len(set(g[col])) > 1 and len(set(g["r"])) > 1:
            vals.append(rho(g[col], g["r"]))
    return vals


def endpoint(groups):
    pooled_x = np.concatenate([g["nf"] for g in groups])
    pooled_y = np.concatenate([g["r"] for g in groups])
    return float(np.mean(within(groups, "nr"))) - rho(pooled_x, pooled_y)


def boot_ci(groups, fn, seed=20261201, n=2000):
    rng = np.random.default_rng(seed)
    out = [fn([groups[i] for i in rng.integers(0, len(groups), len(groups))]) for _ in range(n)]
    return float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))


def validate(recs, summary, d, run_boot=True):
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": str(detail)})

    rows = [r["row"] for r in recs]
    eval_rows = sorted(d.index[d["is_eval"]].tolist())
    add("rows in ascending file order", rows == sorted(rows))
    add("no duplicate rows", len(set(rows)) == len(rows))
    add("membership equals the eval cohort (40 queries, 600 items)", sorted(rows) == eval_rows,
        f"{len(rows)} rows vs {len(eval_rows)} expected")
    if sorted(rows) != eval_rows or len(set(rows)) != len(rows):
        return checks, {}
    s = pd.DataFrame(recs).set_index("row")
    m = d.loc[s.index]
    add("qkey equals sha256 of the row's query", (s["qkey"] == m["qkey"]).all())
    add("resp_chars equals response length", (s["resp_chars"] == m["response"].str.len()).all())
    add("perplexities positive and finite", np.isfinite(s[["full_ppl", "resp_ppl"]].values).all()
        and (s[["full_ppl", "resp_ppl"]].values > 0).all())
    add("0 < prefix_tokens < n_tokens", ((s["prefix_tokens"] > 0) & (s["prefix_tokens"] < s["n_tokens"])).all())
    sizes = s.groupby("qkey").size()
    add("15 responses per query", (sizes == 15).all() and len(sizes) == 40, f"{len(sizes)} queries")

    r = m["mean_rating"].values
    nf, nr, nl = -s["full_ppl"].values, -s["resp_ppl"].values, -s["resp_chars"].values.astype(float)
    order = list(dict.fromkeys(s["qkey"]))
    groups = []
    for k in order:
        idx = (s["qkey"] == k).values
        groups.append({"nf": nf[idx], "nr": nr[idx], "nl": nl[idx], "r": r[idx]})
    logf = np.log(s["full_ppl"].values)
    fitted = s.assign(l=logf).groupby("qkey")["l"].transform("mean").values
    rc = {"items": len(s), "queries": len(order),
          "pooled_full": rho(nf, r), "pooled_resp": rho(nr, r), "pooled_len": rho(nl, r),
          "query_r2_log_full_ppl": float(1 - np.sum((logf - fitted) ** 2) / np.sum((logf - logf.mean()) ** 2))}
    for col, name in (("nf", "neg_full"), ("nr", "neg_resp"), ("nl", "neg_len")):
        v = within(groups, col)
        rc[f"within_{name}"] = float(np.mean(v))
        rc[f"within_{name}_sd"] = float(np.std(v, ddof=1))
    rc["primary_diff"] = endpoint(groups)
    ent_all = d["entropy"].values
    for p in PERCENTS:
        thr = np.percentile(ent_all, 100 - p)
        mask = m["entropy"].values >= thr
        rc[f"high_entropy.{p}.n"] = int(mask.sum())
        rc[f"high_entropy.{p}.pooled_full"] = rho(nf[mask], r[mask]) if mask.sum() > 2 else None
    for key, val in rc.items():
        if "." in key:
            _, p, f = key.split(".")
            rep = summary["high_entropy"][p][f]
        else:
            rep = summary[key]
        ok = (rep is None and val is None) or (rep is not None and val is not None and abs(rep - val) <= TOL_EXACT)
        add(f"recompute {key}", ok, f"reported {rep}, recomputed {val}")
    if run_boot:
        ci = boot_ci(groups, endpoint)
        rc["primary_diff_ci95"] = ci
        add("bootstrap CI of D within 0.01", all(abs(a - b) <= TOL_BOOT for a, b in zip(ci, summary["primary_diff_ci95"])),
            f"reported {summary['primary_diff_ci95']}, recomputed {ci}")
        ci2 = boot_ci(groups, lambda gs: float(np.mean(within(gs, "nr"))))
        rc["within_neg_resp_ci95"] = ci2
        add("bootstrap CI of within response-only within 0.01",
            all(abs(a - b) <= TOL_BOOT for a, b in zip(ci2, summary["within_neg_resp_ci95"])),
            f"reported {summary['within_neg_resp_ci95']}, recomputed {ci2}")
    return checks, rc


def main(run, out):
    scores_p = os.path.join(PKG, "results/runs", run, "eval-scores.jsonl")
    summary_p = os.path.join(PKG, "results/runs", run, "eval-summary.json")
    with open(scores_p) as f:
        recs = [json.loads(line) for line in f if line.strip()]
    with open(summary_p) as f:
        summary = json.load(f)
    data_ok = sha(DATA) == DATA_SHA
    d = load_data()
    checks, rc = validate(recs, summary, d)
    checks.insert(0, {"name": "parquet sha256 matches PROTOCOL.md", "ok": data_ok, "detail": DATA_SHA[:12]})
    with open(os.path.join(PKG, "results/freeze.json")) as f:
        frozen = json.load(f)["files"]
    bad = [p for p, h in frozen.items() if sha(os.path.join(PKG, p)) != h]
    checks.insert(1, {"name": "sealed files unchanged", "ok": not bad, "detail": ",".join(bad)})
    passed = all(c["ok"] for c in checks)

    def rejected(rs, summ, dd):
        cs, _ = validate(rs, summ, dd, run_boot=False)
        return not all(c["ok"] for c in cs)

    tests = []
    rs = copy.deepcopy(recs)
    rs[0], rs[1] = rs[1], rs[0]
    tests.append({"name": "reorder: swap the first two records", "rejected": rejected(rs, summary, d)})
    rs = copy.deepcopy(recs)
    rs[5]["full_ppl"] = max(x["full_ppl"] for x in recs) * 10
    tests.append({"name": "score change: one full_ppl set to 10x the maximum", "rejected": rejected(rs, summary, d)})
    rs = copy.deepcopy(recs)
    dev_row = int(d.index[~d["is_eval"]][0])
    rs[7] = {**rs[7], "row": dev_row}
    rs.sort(key=lambda x: x["row"])
    tests.append({"name": "membership change: one eval row replaced by a dev row", "rejected": rejected(rs, summary, d)})
    rs = copy.deepcopy(recs[:-1])
    tests.append({"name": "membership change: last record dropped", "rejected": rejected(rs, summary, d)})
    dd = d.copy()
    i = int(rs[3]["row"])
    dd.at[i, "mean_rating"] = 6.0 - dd.at[i, "mean_rating"]
    tests.append({"name": "label flip: one item's mean rating mirrored on the 1 to 5 scale",
                  "rejected": rejected(recs, summary, dd)})
    rs = copy.deepcopy(recs)
    rs[9]["qkey"] = recs[30]["qkey"] if recs[30]["qkey"] != recs[9]["qkey"] else recs[60]["qkey"]
    tests.append({"name": "label flip: one record's query key moved to another query", "rejected": rejected(rs, summary, d)})
    summ = copy.deepcopy(summary)
    summ["primary_diff"] += 0.01
    tests.append({"name": "summary edit: D shifted by 0.01", "rejected": rejected(recs, summ, d)})

    rec = {"validator": "validate/validate_ext.py",
           "inputs": {os.path.relpath(p, PKG): sha(p) for p in (scores_p, summary_p)},
           "data": {"parquet_sha256": DATA_SHA},
           "passed": passed and all(t["rejected"] for t in tests),
           "checks": checks, "corruption_tests": tests,
           "tolerances": {"deterministic": TOL_EXACT, "bootstrap_ci": TOL_BOOT},
           "recomputed": {"primary_endpoint": rc.get("primary_diff"), **rc}}
    if os.path.exists(out):
        raise SystemExit(f"{out} exists; not overwriting")
    with open(out, "x") as f:
        json.dump(rec, f, indent=1)
        f.write("\n")
    print(json.dumps({"passed": rec["passed"], "failed_checks": [c["name"] for c in checks if not c["ok"]],
                      "corruptions_rejected": sum(t["rejected"] for t in tests), "of": len(tests),
                      "D": rc.get("primary_diff")}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
