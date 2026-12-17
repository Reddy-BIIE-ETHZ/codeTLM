#!/usr/bin/env python3
"""Gate 18 of package P4, part 1: the cost of every cell, from the logs (CPU only, no GPU-hours).
Cost of a cell = feature extraction of what the cell trains on + training of the heads. The held-out exam (statements and programs outside the training set of the cell) is a fixed cost shared by every cell and is reported once.
  extraction  tokens of the cell's training statements and programs (the selection rules of gate15_subsets.py: passing programs by the hash of the program key up to the cap, failing programs likewise, the 10% withheld programs of gate 10 excluded)
              x GPU-seconds per token of the encoder, measured in the extraction logs (gate 17 for 1.5B and 32B, cut after layer 18 and 41; gate 8 for 7B, all 28 layers, scaled by 19/28 to the cut after layer 18, which is an estimate)
  heads       t_train_s of the per-run json files (gate 16 for the 7B, gate 17 for 1.5B and 32B), mean over seeds; one GPU of a node whose four GPUs each ran one process
Tokens per program come from the ntok files of the extraction of gate 17 (the Qwen2.5-Coder tokenizer is the same for the three sizes; at most 1,024 tokens per text).
    python3 gate18_cost.py BUNDLE_DIR CELLS_JSON NTOK_DIR LOG_DIR GATE16_DIR GATE17_DIRS_15 GATE17_DIR_32 OUT_DIR"""
import collections, csv, glob, gzip, hashlib, json, os, re, sys
import numpy as np
B, cellsf, ntokd, logd, g16, h15, h32, OUT = sys.argv[1:9]; os.makedirs(OUT, exist_ok=True)
H4 = lambda s: int(hashlib.blake2b(s.encode(), digest_size=4).hexdigest(), 16)
split = json.load(open(B + "/split/split_v2.json")); role = {u: s["role"] for u, s in split.items()}
CELLS = json.load(open(cellsf)); rungs = CELLS["rungs"]
tokp, tokq = {}, {}
for kind, d in (("programs", tokp), ("problems", tokq)):
    for fn in sorted(glob.glob("%s/%s/keys_*.json" % (ntokd, kind))):
        s = fn.split("keys_")[1][:-5]; ks = json.load(open(fn)); nt = json.load(open("%s/%s/ntok_%s.json" % (ntokd, kind, s)))
        assert len(ks) == len(nt); d.update(zip(ks, nt))
print("tokens known: programs", len(tokp), "statements", len(tokq), flush=True)
pos, neg = collections.defaultdict(list), collections.defaultdict(list)
for r in csv.DictReader(gzip.open(B + "/tables/programs.csv.gz", "rt")):
    u = r["uid"]
    if role.get(u) != "train": continue
    key = "%s|%s|%d" % (u, r["lineage"], int(r["draw"]))
    if H4("holdprog|" + key) % 10 == 0: continue
    (pos if set(r["verdict"]) == {"p"} else neg)[u].append(key)
for d in (pos, neg):
    for u in d: d[u].sort(key=lambda k: H4("p4prog|" + k))
missing = 0
def tok_cell(probs, K, C):
    global missing
    t = 0; n = 0
    for u in probs:
        t += tokq.get(u, 0); n += 1
        ks = (pos[u] if K is None else pos[u][:K]) + (neg[u] if C is None else neg[u][:C])
        for k in ks:
            if k in tokp: t += tokp[k]
            else: missing += 1
    return t
# rates
def rate(pattern, scale=1.0):
    sec = tok = 0
    for l in open(pattern):
        m = re.search(r"finished (\d+) records, (\d+) tokens in (\d+) s", l)
        if m: tok += int(m.group(2)); sec += int(m.group(3))
    return sec / tok * scale, sec, tok
R = {}
for name, f, sc in (("1.5B", logd + "/g17_extract_finished_15.txt", 1.0), ("32B", logd + "/g17_extract_finished_32.txt", 1.0), ("7B", logd + "/g8_extract_finished.txt", 19 / 28)):
    if not os.path.exists(f): continue
    r, sec, tok = rate(f, sc); R[name] = r; print(name, "GPU-s per token %.3e (%d GPU-s over %d tokens; scale %.3f)" % (r, sec, tok, sc))
R["7B_unscaled"] = rate(logd + "/g8_extract_finished.txt", 1.0)[0]
# head training time
def head_t(dirpath, cell):
    ts = []
    for fn in glob.glob("%s/cell_%s_s*_steps.json" % (dirpath, cell)):
        j = json.load(open(fn)); ts.append(j["t_train_s"])
    return float(np.mean(ts)) if ts else np.nan
rows = []; tot_all = None
for c in CELLS["cells"]:
    cid = c["id"]; probs = rungs[c["rung"]]; K = c.get("kpos"); C = c.get("cneg")
    tk = tok_cell(probs, K, C); rows.append((cid, c["axis"], c["rung"], K, C, c["problems"], c["pairs_pos"], tk, head_t(g16 + "/main", cid)))
endpoint_tokens = [r for r in rows if r[0] == "endpoint"][0][7]
all_tokens = sum(tokp.values()) + sum(tokq.values())
print("endpoint tokens", endpoint_tokens, "all extracted tokens", all_tokens, "missing keys", missing)
exam_tokens = all_tokens - endpoint_tokens
with open(OUT + "/cell_costs.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["cell", "axis", "rung", "kpos", "cneg", "problems", "pairs_pos", "train_tokens", "head_s_7B", "extract_s_1.5B", "extract_s_7B", "extract_s_32B", "total_s_7B"])
    for (cid, ax, rg, K, C, n, pp, tk, ht) in rows:
        w.writerow([cid, ax, rg, K, C, n, pp, tk, "%.2f" % ht, "%.1f" % (tk * R.get("1.5B", np.nan)), "%.1f" % (tk * R["7B"]), "%.1f" % (tk * R.get("32B", np.nan)), "%.1f" % (tk * R["7B"] + ht)])
json.dump({"rates_gpu_s_per_token": R, "exam_and_withheld_tokens": exam_tokens, "endpoint_tokens": endpoint_tokens, "all_tokens": all_tokens,
           "exam_extract_s": {k: exam_tokens * v for k, v in R.items()}}, open(OUT + "/cost_model.json", "w"), indent=1)
print(open(OUT + "/cell_costs.csv").read()[:3000])
