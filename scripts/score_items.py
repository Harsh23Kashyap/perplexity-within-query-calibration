"""Score items of one split with Qwen2.5-0.5B-Instruct. Writes a new JSONL; never overwrites.

Usage: score_items.py <dev|eval> <out.jsonl>
The eval split is scored only after the seal check passes.
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, "../../toolkit")

import hivemind as hm  # noqa: E402
from prt import integrity  # noqa: E402


def main(split, out_path):
    if split not in ("dev", "eval"):
        raise SystemExit("split must be dev or eval")
    if split == "eval":
        changed = integrity.check_seal(PKG)
        if changed:
            raise SystemExit(f"seal check failed: {changed}")
    if integrity.sha256_file(hm.DATA) != hm.DATA_SHA256:
        raise SystemExit("data sha256 mismatch")
    if integrity.sha256_file(os.path.join(hm.MODEL_DIR, "model.safetensors")) != hm.MODEL_SHA256:
        raise SystemExit("model sha256 mismatch")
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    torch.manual_seed(0)
    torch.set_num_threads(8)
    tok = AutoTokenizer.from_pretrained(hm.MODEL_DIR)
    model = AutoModelForCausalLM.from_pretrained(hm.MODEL_DIR, torch_dtype=torch.float32, use_safetensors=True)
    model.eval()
    d = hm.load()
    d = d[d["split"] == split]
    started = time.time()
    with integrity.open_new(out_path) as f:
        for idx, row in d.iterrows():
            nll, pre = hm.token_nll(model, tok, row["user_query"], row["response"])
            full, resp = hm.ppl_scores(nll, pre)
            rec = {"row": int(idx), "qkey": row["qkey"], "full_ppl": full, "resp_ppl": resp,
                   "n_tokens": int(len(nll) + 1), "prefix_tokens": int(pre),
                   "resp_chars": len(row["response"])}
            f.write(json.dumps(rec) + "\n")
            f.flush()
    print(json.dumps({"split": split, "items": int(len(d)), "seconds": round(time.time() - started, 1)}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
