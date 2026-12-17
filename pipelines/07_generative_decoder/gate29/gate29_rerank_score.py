#!/usr/bin/env python3
"""Gate 29, step 6b (ALPS GPU): TLM scores (Lock heads, three seeds) of the unique generated programs against the statement of their problem, mapped back to the 1,000 samples.
    python3 gate29_rerank_score.py FEATS_DIR MAP_JSON LOCK_HEADS_DIR OUT_NPZ"""
import glob, json, sys
import numpy as np, torch, torch.nn as nn, torch.nn.functional as Fn
C = "/path/to/codetlm_root"; fd, mp_, hdir, out = sys.argv[1:5]; dev = "cuda"; D, HID, DOUT = 3584, 768, 512
maps = json.load(open(mp_)); uids = sorted(maps); P = {}; 
for fn in sorted(glob.glob(fd + "/keys_*.json")):
    s = fn.split("keys_")[1][:-5]; keys = json.load(open(fn)); F = np.load("%s/feats_%s.npy" % (fd, s), mmap_mode="r"); arr = np.ascontiguousarray(F[:, 0, 0])
    for i, k in enumerate(keys): P[k] = arr[i]
Q = {}
for fn in sorted(glob.glob(C + "/gate8/feats_problems/keys_*.json")):
    s = fn.split("keys_")[1][:-5]; keys = json.load(open(fn)); F = np.load("%s/gate8/feats_problems/feats_%s.npy" % (C, s), mmap_mode="r"); idx = [(i, k) for i, k in enumerate(keys) if k in maps]
    for i, k in idx: Q[k] = np.ascontiguousarray(F[i, 0, 2])
print("programs", len(P), "problems", len(Q), "of", len(uids), flush=True); assert len(Q) == len(uids)
class Head(nn.Module):
    def __init__(s):
        super().__init__(); s.register_buffer("mu", torch.zeros(D)); s.register_buffer("sd", torch.ones(D)); s.net = nn.Sequential(nn.Linear(D, HID), nn.GELU(), nn.Dropout(0.1), nn.Linear(HID, DOUT))
    def forward(s, x): return Fn.normalize(s.net((x.float() - s.mu) / s.sd), dim=-1)
res = {"uids": np.array(uids)}
for seed in (0, 1, 2):
    d = torch.load("%s/heads_full_s%d_e3.pt" % (hdir, seed), map_location="cpu")["mods"]; hq, hp = Head(), Head(); hq.load_state_dict(d["hq"]); hp.load_state_dict(d["hp"]); hq, hp = hq.to(dev).eval(), hp.to(dev).eval(); S = np.zeros((len(uids), 1000), np.float32)
    with torch.no_grad():
        for i, u in enumerate(uids):
            m = maps[u]; nu = max(m) + 1; X = torch.tensor(np.stack([P["%s|gen|%d" % (u, j)] for j in range(nu)])).to(dev); sc = (hq(torch.tensor(Q[u])[None].to(dev)).float() * hp(X).float()).sum(1).cpu().numpy(); S[i, :len(m)] = sc[m]
    res["score_s%d" % seed] = S; print("seed", seed, "mean %.4f" % S.mean(), flush=True)
np.savez_compressed(out, **res); print("written", out)
