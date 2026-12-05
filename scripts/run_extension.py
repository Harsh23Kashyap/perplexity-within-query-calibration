"""Sealed extension run on the evaluation cohort. Run through prt heavy. Refuses to run on a broken seal or an existing run dir.

Usage: run_extension.py <run_name>
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, "../../toolkit")
from prt import integrity  # noqa: E402

PY = os.path.join(PKG, "environment", ".venv", "bin", "python")


def main(name):
    changed = integrity.check_seal(PKG)
    if changed:
        raise SystemExit(f"seal check failed: {changed}")
    run = os.path.join(PKG, "results", "runs", name)
    os.makedirs(run, exist_ok=False)
    progress = os.path.join(run, "progress.jsonl")
    scores = os.path.join(run, "eval-scores.jsonl")
    summary = os.path.join(run, "eval-summary.json")
    inputs = [os.path.join(PKG, p) for p in ("scripts/score_items.py", "scripts/analyze.py", "src/hivemind.py")]
    steps = [("score", [PY, inputs[0], "eval", scores], 7200),
             ("analyze", [PY, inputs[1], "eval", scores, summary], 1800)]
    for step, cmd, timeout in steps:
        integrity.append_progress(progress, {"step": step, "start": time.time()})
        r = integrity.run_with_receipt(cmd, os.path.join(run, f"receipt-{step}.json.gz"), cwd=PKG,
                                       timeout=timeout, inputs=inputs)
        integrity.append_progress(progress, {"step": step, "end": time.time(), "returncode": r["returncode"],
                                             "seconds": r["seconds"]})
        if r["returncode"] != 0:
            raise SystemExit(f"{step} failed; receipt kept in {run}")
    print(json.dumps({"run": name, "ok": True}))


if __name__ == "__main__":
    main(sys.argv[1])
