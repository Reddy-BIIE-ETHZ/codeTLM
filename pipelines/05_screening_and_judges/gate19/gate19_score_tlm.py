#!/usr/bin/env python3
"""Gate 19 of package P5, step 3: the TLM scores of the pools, the decoys and the shuffled decoys with the heads of the Lock (full model, three seeds, epoch 3), computed as in P3-SA-14:
the statement and program features (Qwen2.5-Coder-7B, layer 18, mean pooling without the first token; gate 8 shards, and gate 17 style extraction for the shuffled decoys), standardised by the statistics stored in the heads, a two-layer network 3584 to 768 to 512 with GELU, a normalisation,
the program vector held in float16, and the score of a pair is the dot product of the two normalised vectors.
    python3 gate19_score_tlm.py G19_DIR LOCK_HEADS_DIR OUT_NPZ"""
import glob, hashlib, json, os, sys
import numpy as np, torch, torch.nn as nn, torch.nn.functional as Fn
C = "/path/to/codetlm_root"; g19, hdir, out = sys.argv[1:4]
dev = "cuda" if torch.cuda.is_available() else "cpu"; D, HID, DOUT = 3584, 768, 512
pools = json.load(open(g19 + "/pools.json")); decoys = json.load(open(g19 + "/decoys.json"))
uids = [p["uid"] for p in pools]
H4 = lambda x: int(hashlib.blake2b(x.encode(), digest_size=4).hexdigest(), 16)
cluster = {p["uid"]: p["cluster"] for p in pools}
# the problem whose statement replaces the true one in the control: another cluster, the smallest blake2b-4 of p5wrong|uid|other uid
wrong = [min((v for v in uids if cluster[v] != cluster[u]), key=lambda v: H4("p5wrong|%s|%s" % (u, v))) for u in uids]
wix = np.array([uids.index(v) for v in wrong])
pkeys = {k for p in pools for k in p["keys"]}
def load(dirpath, want, sel):
    rows = {}; arrs = []
    for fn in sorted(glob.glob(dirpath + "/keys_*.json")):
        s = fn.split("keys_")[1][:-5]; keys = json.load(open(fn)); F = np.load("%s/feats_%s.npy" % (dirpath, s), mmap_mode="r")
        idx = [i for i, k in enumerate(keys) if k in want]
        if idx:
            arrs.append(np.ascontiguousarray(F[np.ix_(idx, sel[0], sel[1])])[:, 0, 0])
            for j, i in enumerate(idx): rows[keys[i]] = (len(arrs) - 1, j)
    offs = np.cumsum([0] + [len(a) for a in arrs]); ALL = np.concatenate(arrs)
    return {k: ALL[offs[a] + j] for k, (a, j) in rows.items()}
SEL = ([0], [2])                       # mean pooling, layer 18 (LAYERS 10, 14, 18, 22 of gate 8)
Pf = load(C + "/gate8/feats_programs", pkeys, SEL); Qf = load(C + "/gate8/feats_problems", set(uids), SEL)
Sf = load(g19 + "/feats_shuf", {"%s|shuf|0" % u for u in uids}, ([0], [0]))
print("features: programs", len(Pf), "of", len(pkeys), "problems", len(Qf), "shuffled", len(Sf), flush=True)
assert len(Pf) == len(pkeys) and len(Qf) == len(uids)
class Head(nn.Module):
    def __init__(s):
        super().__init__(); s.register_buffer("mu", torch.zeros(D)); s.register_buffer("sd", torch.ones(D))
        s.net = nn.Sequential(nn.Linear(D, HID), nn.GELU(), nn.Dropout(0.1), nn.Linear(HID, DOUT))
    def forward(s, x): return Fn.normalize(s.net((x.float() - s.mu) / s.sd), dim=-1)
Q = torch.tensor(np.stack([Qf[u] for u in uids])).to(dev)
allk = sorted(pkeys); kix = {k: i for i, k in enumerate(allk)}; P = torch.tensor(np.stack([Pf[k] for k in allk])).to(dev)
Sfeat = np.full((len(uids), D), np.nan, dtype=np.float16)
for i, u in enumerate(uids):
    k = "%s|shuf|0" % u
    if k in Sf: Sfeat[i] = Sf[k]
res = {"uids": np.array(uids), "wrong_uids": np.array(wrong)}
for seed in (0, 1, 2):
    d = torch.load("%s/heads_full_s%d_e3.pt" % (hdir, seed), map_location="cpu")["mods"]
    hq, hp = Head(), Head(); hq.load_state_dict(d["hq"]); hp.load_state_dict(d["hp"]); hq, hp = hq.to(dev).eval(), hp.to(dev).eval()
    with torch.no_grad():
        eq = hq(Q); ea = torch.cat([hp(P[i:i + 65536]).half() for i in range(0, len(P), 65536)])
        wr = np.zeros((len(uids), 112), dtype=np.float32); pool = np.zeros((len(uids), 112), dtype=np.float32); dec = np.zeros((len(uids), 20), dtype=np.float32); shf = np.full(len(uids), np.nan, dtype=np.float32)
        for i, p in enumerate(pools):
            ci = torch.tensor([kix[k] for k in p["keys"]], device=dev); pool[i] = (eq[i].float() * ea[ci].float()).sum(1).cpu().numpy(); wr[i] = (eq[int(wix[i])].float() * ea[ci].float()).sum(1).cpu().numpy()
            cj = torch.tensor([kix[k] for k in decoys[p["uid"]]], device=dev); dec[i, :len(cj)] = (eq[i].float() * ea[cj].float()).sum(1).cpu().numpy()
        ok = ~np.isnan(Sfeat[:, 0])
        if ok.any():
            es = hp(torch.tensor(Sfeat[ok]).to(dev)).half(); shf[ok] = (eq[torch.tensor(np.nonzero(ok)[0], device=dev)].float() * es.float()).sum(1).cpu().numpy()
    res["wrong_s%d" % seed] = wr; res["pool_s%d" % seed] = pool; res["decoy_s%d" % seed] = dec; res["shuf_s%d" % seed] = shf
    print("seed", seed, "pool mean %.4f" % pool.mean(), "decoy mean %.4f" % dec.mean(), flush=True)
np.savez_compressed(out, **res); print("written", out)
