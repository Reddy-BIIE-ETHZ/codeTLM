#!/usr/bin/env python3
"""Gate 25 of package P6 (ALPS, CPU or GPU): the TLM scores of the pairs of the neighbour panel (gate 7), with the heads of the Lock (three seeds, epoch 3), computed as in gate 19, plus the parent-shuffle control.
Reads gate7/verdicts/*.jsonl and the split of v2; writes OUT_NPZ with, per pair: parent and target uid, role, rank, cos, share passed s, number of tests, sides, parent cluster, TLM scores of the three seeds and the control score of seed 0.
    python3 gate25_score.py LOCK_HEADS_DIR OUT_NPZ"""
import glob, hashlib, json, sys
import numpy as np, torch, torch.nn as nn, torch.nn.functional as Fn
C = "/path/to/codetlm_root"; hdir, out = sys.argv[1:3]
dev = "cuda" if torch.cuda.is_available() else "cpu"; D, HID, DOUT = 3584, 768, 512
split = json.load(open(C + "/gate6/out_v2/split_v2.json")); H4 = lambda x: int(hashlib.blake2b(x.encode(), digest_size=4).hexdigest(), 16)
rows = []
for fn in sorted(glob.glob(C + "/gate7/verdicts/g7_verdicts_*.jsonl")):
    for line in open(fn):
        r = json.loads(line); v = r["v"]; rows.append((r["pid"], r["target"], 0 if r["role"] == "near" else 1, r["rank"], r["cos"], v.count("p") / len(v), len(v)))
print("pairs", len(rows), flush=True)
pids = sorted({r[0] for r in rows}); tids = sorted({r[1] for r in rows}); par_u = lambda p: p.split("|")[0]
def load(dirpath, want, sel):
    rows_ = {}; arrs = []
    for fn in sorted(glob.glob(dirpath + "/keys_*.json")):
        s = fn.split("keys_")[1][:-5]; keys = json.load(open(fn)); F = np.load("%s/feats_%s.npy" % (dirpath, s), mmap_mode="r")
        idx = [i for i, k in enumerate(keys) if k in want]
        if idx:
            arrs.append(np.ascontiguousarray(F[np.ix_(idx, sel[0], sel[1])])[:, 0, 0])
            for j, i in enumerate(idx): rows_[keys[i]] = (len(arrs) - 1, j)
    offs = np.cumsum([0] + [len(a) for a in arrs]); ALL = np.concatenate(arrs)
    return {k: ALL[offs[a] + j] for k, (a, j) in rows_.items()}
SEL = ([0], [2])
Pf = load(C + "/gate8/feats_programs", set(pids), SEL); Qf = load(C + "/gate8/feats_problems", set(tids), SEL)
print("features: parents", len(Pf), "of", len(pids), "targets", len(Qf), "of", len(tids), flush=True); assert len(Pf) == len(pids) and len(Qf) == len(tids)
class Head(nn.Module):
    def __init__(s):
        super().__init__(); s.register_buffer("mu", torch.zeros(D)); s.register_buffer("sd", torch.ones(D))
        s.net = nn.Sequential(nn.Linear(D, HID), nn.GELU(), nn.Dropout(0.1), nn.Linear(HID, DOUT))
    def forward(s, x): return Fn.normalize(s.net((x.float() - s.mu) / s.sd), dim=-1)
pix = {p: i for i, p in enumerate(pids)}; tix = {t: i for i, t in enumerate(tids)}
Pm = torch.tensor(np.stack([Pf[p] for p in pids])).to(dev); Qm = torch.tensor(np.stack([Qf[t] for t in tids])).to(dev)
# the control: for every parent another held-out parent in another cluster, smallest blake2b-4 of p6par|parent|other (parents of the held-out side only; training parents keep their own)
held = [p for p in pids if split[par_u(p)]["role"] == "heldout"]; cl = lambda p: split[par_u(p)]["cluster"]
other = {p: min((q for q in held if cl(q) != cl(p)), key=lambda q: H4("p6par|%s|%s" % (p, q))) for p in held}
P_ix = np.array([pix[r[0]] for r in rows]); T_ix = np.array([tix[r[1]] for r in rows]); C_ix = np.array([pix[other[r[0]]] if r[0] in other else pix[r[0]] for r in rows])
res = {"parent": np.array([r[0] for r in rows]), "target": np.array([r[1] for r in rows]), "role": np.array([r[2] for r in rows], np.int8), "rank": np.array([r[3] for r in rows], np.int16), "cos": np.array([r[4] for r in rows], np.float32),
       "s": np.array([r[5] for r in rows], np.float32), "ntests": np.array([r[6] for r in rows], np.int16),
       "parent_held": np.array([split[par_u(r[0])]["role"] == "heldout" for r in rows]), "target_held": np.array([split[r[1]]["role"] == "heldout" if r[1] in split else False for r in rows]), "parent_cluster": np.array([str(split[par_u(r[0])]["cluster"]) for r in rows])}
for seed in (0, 1, 2):
    d = torch.load("%s/heads_full_s%d_e3.pt" % (hdir, seed), map_location="cpu")["mods"]
    hq, hp = Head(), Head(); hq.load_state_dict(d["hq"]); hp.load_state_dict(d["hp"]); hq, hp = hq.to(dev).eval(), hp.to(dev).eval()
    with torch.no_grad():
        eq = hq(Qm); ea = torch.cat([hp(Pm[i:i + 16384]).half() for i in range(0, len(Pm), 16384)])
        sc = np.zeros(len(rows), np.float32); sh = np.zeros(len(rows), np.float32)
        for a in range(0, len(rows), 200000):
            b = slice(a, a + 200000); t = eq[torch.tensor(T_ix[b], device=dev)].float()
            sc[b] = (t * ea[torch.tensor(P_ix[b], device=dev)].float()).sum(1).cpu().numpy()
            if seed == 0: sh[b] = (t * ea[torch.tensor(C_ix[b], device=dev)].float()).sum(1).cpu().numpy()
    res["tlm_s%d" % seed] = sc
    if seed == 0: res["tlm_s0_wrongparent"] = sh
    print("seed", seed, "mean %.4f" % sc.mean(), flush=True)
np.savez_compressed(out, **res); print("written", out)
