"""Compare a clean rerun with the original run by the PROTOCOL.md rerun tolerance.

Every perplexity to a relative 1e-4, D to 0.005 (same CPU); integer fields and counts exact;
other summary statistics to 0.005. Writes results/rerun.json once; never overwrites.

Usage: compare_rerun.py <original_run> <rerun_name> <command used>
"""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REL_PPL = 1e-4
ABS_D = 0.005


def flat(obj, prefix=""):
    out = {}
    if isinstance(obj, dict):
        for k, v in obj.items():
            out.update(flat(v, f"{prefix}{k}."))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            out.update(flat(v, f"{prefix}{i}."))
    else:
        out[prefix[:-1]] = obj
    return out


def load(run):
    base = os.path.join(PKG, "results/runs", run)
    with open(os.path.join(base, "eval-scores.jsonl")) as f:
        recs = {json.loads(x)["row"]: json.loads(x) for x in f if x.strip()}
    with open(os.path.join(base, "eval-summary.json")) as f:
        return recs, json.load(f)


def main(a, b, command):
    ra, sa = load(a)
    rb, sb = load(b)
    diffs = []
    if sorted(ra) != sorted(rb):
        diffs.append({"field": "rows", "detail": "row sets differ"})
    worst = 0.0
    for row in sorted(set(ra) & set(rb)):
        for k in ("full_ppl", "resp_ppl"):
            rel = abs(ra[row][k] - rb[row][k]) / abs(ra[row][k])
            worst = max(worst, rel)
            if rel > REL_PPL:
                diffs.append({"field": f"scores.{row}.{k}", "a": ra[row][k], "b": rb[row][k], "rel": rel})
        for k in ("qkey", "n_tokens", "prefix_tokens", "resp_chars"):
            if ra[row][k] != rb[row][k]:
                diffs.append({"field": f"scores.{row}.{k}", "a": ra[row][k], "b": rb[row][k]})
    fa, fb = flat(sa), flat(sb)
    worst_summary = 0.0
    for k in sorted(set(fa) | set(fb)):
        va, vb = fa.get(k), fb.get(k)
        if isinstance(va, float) and isinstance(vb, float):
            dlt = abs(va - vb)
            worst_summary = max(worst_summary, dlt)
            if dlt > ABS_D:
                diffs.append({"field": f"summary.{k}", "a": va, "b": vb, "abs": dlt})
        elif va != vb:
            diffs.append({"field": f"summary.{k}", "a": va, "b": vb})
    rec = {"label": "clean rerun",
           "environment": ("same locked environment (environment/uv.lock, existing .venv, no new build); "
                           "PYTHONDONTWRITEBYTECODE=1 and python -B, HF_HUB_OFFLINE=1, TRANSFORMERS_OFFLINE=1, "
                           "TORCHINDUCTOR_CACHE_DIR=/dev/null; new run directory; same CPU"),
           "original_run": f"results/runs/{a}", "rerun": f"results/runs/{b}",
           "commands": [command, f"environment/.venv/bin/python -B validate/compare_rerun.py {a} {b} <command>"],
           "compared": ["eval-scores.jsonl: full_ppl, resp_ppl (per row)", "eval-scores.jsonl: qkey, n_tokens, prefix_tokens, resp_chars",
                        "eval-summary.json: every field, including primary_diff (D), its interval, the length control and high-entropy counts"],
           "excluded_fields": ["timings", "receipts", "progress.jsonl", "heavy-wrapper.log"],
           "tolerances": {"perplexity_relative": REL_PPL, "D_absolute": ABS_D, "other_summary_floats_absolute": ABS_D,
                          "integers_and_strings": "exact"},
           "items_compared": len(set(ra) & set(rb)),
           "max_relative_ppl_difference": worst, "max_abs_summary_difference": worst_summary,
           "D": {"original": sa["primary_diff"], "rerun": sb["primary_diff"]},
           "matched": not diffs, "differences": diffs[:50], "n_differences": len(diffs)}
    out = os.path.join(PKG, "results/rerun.json")
    with open(out, "x") as f:
        json.dump(rec, f, indent=1)
        f.write("\n")
    print(json.dumps({k: rec[k] for k in ("matched", "n_differences", "items_compared", "max_relative_ppl_difference",
                                           "max_abs_summary_difference", "D")}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
