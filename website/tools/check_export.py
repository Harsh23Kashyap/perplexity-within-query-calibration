"""Accept or reject a ranking card exported from the query bench.

Usage: python3 website/tools/check_export.py <card.json> [data.json]
Checks provenance (data_sha256, claim ids), that the card's rows are exactly one query's 15 responses with the
bundled ratings and scores, and recomputes the Spearman correlation it reports. Standard library only.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FIELDS = {"resp": ("resp_ppl", -1), "full": ("full_ppl", -1), "len": ("resp_chars", 1)}


def ranks(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    out = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for k in range(i, j + 1):
            out[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return out


def spearman(a, b):
    ra, rb = ranks(a), ranks(b)
    ma, mb = sum(ra) / len(ra), sum(rb) / len(rb)
    cov = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    va = sum((x - ma) ** 2 for x in ra) ** 0.5
    vb = sum((y - mb) ** 2 for y in rb) ** 0.5
    return cov / (va * vb)


def check(card, data):
    problems = []
    if card.get("schema") != 1 or card.get("kind") != "ranking-card":
        return ["not a ranking card"]
    if card.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 does not match the bundled data")
    known = {c["id"] for c in data["claims"]}
    if not card.get("claim_ids") or not set(card["claim_ids"]) <= known:
        problems.append("claim ids missing or unknown")
    case = next((c for c in data["cases"] if c["qkey"] == card.get("qkey")), None)
    if case is None:
        return problems + ["query not in the bundled data"]
    scorer = card.get("scorer")
    if scorer not in FIELDS:
        return problems + ["unknown scorer"]
    field, sign = FIELDS[scorer]
    by_row = {i["row"]: i for i in case["items"]}
    rows = card.get("rows", [])
    if sorted(r.get("row") for r in rows) != sorted(by_row):
        return problems + ["rows are not this query's responses"]
    for r in rows:
        src = by_row[r["row"]]
        if r.get("mean_rating") != src["mean_rating"] or r.get("score") != sign * src[field]:
            problems.append(f"row {r['row']} differs from the bundled data")
    rho = spearman([r["score"] for r in rows], [r["mean_rating"] for r in rows])
    if abs(rho - card.get("spearman", 99)) > 1e-9:
        problems.append(f"reported Spearman {card.get('spearman')} but rows give {rho}")
    for k, v in card.get("compare", {}).items():
        if k not in case["rho"] or abs(case["rho"][k] - v) > 1e-9:
            problems.append(f"compare value {k} differs from the bundled data")
    return problems


def main():
    card = json.load(open(sys.argv[1]))
    default = os.path.join(HERE, "..", "public", "data.json")
    data = json.load(open(sys.argv[2] if len(sys.argv) > 2 else default))
    problems = check(card, data)
    for p in problems:
        print("REJECT", p)
    if not problems:
        print(f"ACCEPT ranking card for query {card['qkey'][:12]}, scorer {card['scorer']}, Spearman {card['spearman']:.3f} over {len(card['rows'])} responses")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
