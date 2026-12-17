#!/usr/bin/env python3
"""Gate 19 of package P5, step 4 (on the Mac): assemble the scores of the pools. Reads pools.json, scores_tlm.npz (TLM scores of the pools, the non-cognate decoys, the shuffled decoys and the wrong-statement control, three seeds), the one-body scores of gate 12 (passing and wrong-answer programs,
`scores.jsonl.gz` of the A2 bundle) and of gate 19 (the programs of kind `other`, the decoys and the shuffled decoys). Writes pools_scores.npz with, aligned to pools.json (problems x 112 programs, problems x 20 decoys, problems): the TLM scores of three seeds, the one-body scores
llr (cond - unc), cond and per-token cond, the correct mask, and checks that nothing is missing.
    python3 gate19_finalise.py POOLS_JSON SCORES_TLM_NPZ GATE12_SCORES_GZ ONEBODY_DIR OUT_NPZ"""
import glob, gzip, json, sys
import numpy as np
pools_f, tlm_f, g12_f, ob_dir, out = sys.argv[1:6]
pools = json.load(open(pools_f)); decoys = json.load(open(pools_f.replace("pools.json", "decoys.json"))); tlm = np.load(tlm_f, allow_pickle=True)
assert list(tlm["uids"]) == [p["uid"] for p in pools]
ob = {}
for l in gzip.open(g12_f, "rt"):
    r = json.loads(l)
    if r["kind"] in ("pass", "wa"): ob[r["key"]] = (r["cond"], r["unc"], r["n"])
for fn in glob.glob(ob_dir + "/scores_*.jsonl"):
    for l in open(fn):
        r = json.loads(l); ob[r["key"]] = (r["cond"], r["unc"], r["n"])
n = len(pools); miss = 0
def get(k):
    global miss
    v = ob.get(k)
    if v is None: miss += 1; return (np.nan, np.nan, np.nan)
    return v
cond = np.zeros((n, 112), np.float32); unc = np.zeros((n, 112), np.float32); nt = np.zeros((n, 112), np.float32); correct = np.zeros((n, 112), bool)
dcond = np.zeros((n, 20), np.float32); dunc = np.zeros((n, 20), np.float32); dn = np.zeros((n, 20), np.float32); scond = np.zeros(n, np.float32); sunc = np.zeros(n, np.float32); sn = np.zeros(n, np.float32)
for i, p in enumerate(pools):
    for j, k in enumerate(p["keys"]):
        cond[i, j], unc[i, j], nt[i, j] = get(k); correct[i, j] = set(p["verdict"][j]) == {"p"}
    for j, k in enumerate(decoys[p["uid"]]): dcond[i, j], dunc[i, j], dn[i, j] = get("D|%s|%s" % (p["uid"], k))
    scond[i], sunc[i], sn[i] = get("S|" + p["uid"]) if ("S|" + p["uid"]) in ob else (np.nan, np.nan, np.nan)
print("missing one-body scores in pools and decoys:", miss, "(shuffled decoys missing: %d)" % int(np.isnan(scond).sum()))
res = {"uids": tlm["uids"], "correct": correct, "cond": cond, "llr": cond - unc, "pertoken": cond / nt, "decoy_cond": dcond, "decoy_llr": dcond - dunc, "decoy_pertoken": dcond / dn, "shuf_cond": scond, "shuf_llr": scond - sunc, "shuf_pertoken": scond / sn, "wrong_uids": tlm["wrong_uids"]}
for s in (0, 1, 2):
    for k in ("pool", "decoy", "shuf", "wrong"): res["%s_s%d" % (k, s)] = tlm["%s_s%d" % (k, s)]
np.savez_compressed(out, **res)
# sanity: within-problem AUC of each score (correct against failing), mean over problems that have both
def auc(sc):
    a = []
    for i in range(n):
        c, f = correct[i], ~correct[i]
        if c.any() and f.any() and not np.isnan(sc[i]).any():
            x, y = sc[i][c], sc[i][f]; a.append(((x[:, None] > y[None, :]).mean() + 0.5 * (x[:, None] == y[None, :]).mean()))
    return float(np.mean(a))
print("problems", n, "correct programs", int(correct.sum()), "of", correct.size)
for nm, sc in (("tlm seed 0", tlm["pool_s0"]), ("tlm seed 1", tlm["pool_s1"]), ("tlm seed 2", tlm["pool_s2"]), ("one-body llr", cond - unc), ("one-body cond", cond), ("one-body per token", cond / nt), ("tlm, wrong statement", tlm["wrong_s0"])):
    print("within-problem AUC, %s: %.4f" % (nm, auc(sc)))
