#!/usr/bin/env python3
"""Gate 26 of package P6 (ALPS): scores of the variants of held-out parents of the gate 11 sample with the heads of the Lock (three seeds), the wrong-statement control, the parent scores, the one-body ratio (gate 12), and a compact table of the metadata of every variant (for the fitting of the practice baseline).
    python3 gate26_score.py LOCK_HEADS_DIR OUT_DIR
Note added 29 November 2026 (text only): the one-body join near the end of this script filters on '"|v', which matches no line, so cond, unc and ntok are written as missing values; gate26_onebody.py joins them (see gate26_report.md).
"""
import glob, hashlib, json, os, sys
import numpy as np, torch, torch.nn as nn, torch.nn.functional as Fn
C = "/path/to/codetlm_root"; hdir, outd = sys.argv[1:3]; os.makedirs(outd, exist_ok=True)
dev = "cuda" if torch.cuda.is_available() else "cpu"; D, HID, DOUT = 3584, 768, 512
H4 = lambda x: int(hashlib.blake2b(x.encode(), digest_size=4).hexdigest(), 16)
split = json.load(open(C + "/gate6/out_v2/split_v2.json"))
meta = []; arms = {}
for line in open(C + "/gate11/variants/variants_meta.jsonl"):
    r = json.loads(line); meta.append(r); arms.setdefault(r["arm"], len(arms))
print("variants", len(meta), flush=True)
allm = {"role": np.array([m["role"] == "heldout" for m in meta]), "kind": np.array([m["kind"] == "lib" for m in meta]), "pass": np.array([m["pass"] for m in meta]), "arm": np.array([arms[m["arm"]] for m in meta], np.int8),
        "k": np.array([m["k"] for m in meta], np.int16), "n_edits": np.array([m["n_edits"] for m in meta], np.int16), "pos": np.array([m.get("pos", -1) for m in meta], np.int32), "alt": np.array([m.get("alt", -1) for m in meta], np.int32),
        "j": np.array([m["j"] if m["j"] is not None else np.nan for m in meta], np.float32), "full": np.array([m["full"] for m in meta])}
np.savez_compressed(outd + "/meta_all.npz", **allm); print("arms", arms, flush=True)
hel = [m for m in meta if m["role"] == "heldout"]; hkeys = {m["key"]: i for i, m in enumerate(hel)}; print("held-out variants", len(hel), flush=True)
V = np.zeros((len(hel), D), np.float16); got = np.zeros(len(hel), bool)
for fn in sorted(glob.glob(C + "/gate11/feats_variants/keys_*.json")):
    s = fn.split("keys_")[1][:-5]; keys = json.load(open(fn)); idx = [(i, hkeys[k]) for i, k in enumerate(keys) if k in hkeys]
    if idx:
        F = np.load("%s/gate11/feats_variants/feats_%s.npy" % (C, s), mmap_mode="r"); src = np.array([a for a, _ in idx]); dst = np.array([b for _, b in idx])
        V[dst] = np.ascontiguousarray(F[src, 0, 0]); got[dst] = True
print("features found", got.sum(), "of", len(hel), flush=True); assert got.all()
def load(dirpath, want, sel):
    rows = {}; arrs = []
    for fn in sorted(glob.glob(dirpath + "/keys_*.json")):
        s = fn.split("keys_")[1][:-5]; keys = json.load(open(fn)); F = np.load("%s/feats_%s.npy" % (dirpath, s), mmap_mode="r"); idx = [i for i, k in enumerate(keys) if k in want]
        if idx:
            arrs.append(np.ascontiguousarray(F[np.ix_(idx, sel[0], sel[1])])[:, 0, 0])
            for j, i in enumerate(idx): rows[keys[i]] = (len(arrs) - 1, j)
    offs = np.cumsum([0] + [len(a) for a in arrs]); ALL = np.concatenate(arrs); return {k: ALL[offs[a] + j] for k, (a, j) in rows.items()}
pids = sorted({m["pid"] for m in hel}); hu = sorted({m["uid"] for m in hel}); cl = {u: split[u]["cluster"] for u in hu}
held_all = sorted(u for u, s in split.items() if s["role"] == "heldout"); wrong = {u: min((v for v in held_all if split[v]["cluster"] != cl[u]), key=lambda v: H4("p5wrong|%s|%s" % (u, v))) for u in hu}
need_q = set(hu) | set(wrong.values()); Pf = load(C + "/gate8/feats_programs", set(pids), ([0], [2])); Qf = load(C + "/gate8/feats_problems", need_q, ([0], [2]))
print("parents", len(Pf), "of", len(pids), "problems", len(Qf), "of", len(need_q), flush=True); assert len(Pf) == len(pids) and len(Qf) == len(need_q)
class Head(nn.Module):
    def __init__(s):
        super().__init__(); s.register_buffer("mu", torch.zeros(D)); s.register_buffer("sd", torch.ones(D))
        s.net = nn.Sequential(nn.Linear(D, HID), nn.GELU(), nn.Dropout(0.1), nn.Linear(HID, DOUT))
    def forward(s, x): return Fn.normalize(s.net((x.float() - s.mu) / s.sd), dim=-1)
qlist = sorted(need_q); qix = {u: i for i, u in enumerate(qlist)}; pix = {p: i for i, p in enumerate(pids)}
Qm = torch.tensor(np.stack([Qf[u] for u in qlist])).to(dev); Pm = torch.tensor(np.stack([Pf[p] for p in pids])).to(dev)
U_ix = np.array([qix[m["uid"]] for m in hel]); W_ix = np.array([qix[wrong[m["uid"]]] for m in hel]); P_ix = np.array([pix[m["pid"]] for m in hel])
res = {"key": np.array([m["key"] for m in hel]), "pid": np.array([m["pid"] for m in hel]), "uid": np.array([m["uid"] for m in hel]), "cluster": np.array([str(cl[m["uid"]]) for m in hel]), "kind": allm["kind"][allm["role"]], "pass": allm["pass"][allm["role"]],
       "arm": allm["arm"][allm["role"]], "k": allm["k"][allm["role"]], "n_edits": allm["n_edits"][allm["role"]], "pos": allm["pos"][allm["role"]], "alt": allm["alt"][allm["role"]], "j": allm["j"][allm["role"]], "full": allm["full"][allm["role"]]}
Vt = torch.tensor(V)
for seed in (0, 1, 2):
    d = torch.load("%s/heads_full_s%d_e3.pt" % (hdir, seed), map_location="cpu")["mods"]; hq, hp = Head(), Head(); hq.load_state_dict(d["hq"]); hp.load_state_dict(d["hp"]); hq, hp = hq.to(dev).eval(), hp.to(dev).eval()
    with torch.no_grad():
        eq = hq(Qm); epar = hp(Pm).half()
        sc = np.zeros(len(hel), np.float32); wr = np.zeros(len(hel), np.float32); pa = np.zeros(len(hel), np.float32)
        for a in range(0, len(hel), 50000):
            b = slice(a, a + 50000); ev = hp(Vt[b].to(dev)).half().float(); q = eq[torch.tensor(U_ix[b], device=dev)].float()
            sc[b] = (q * ev).sum(1).cpu().numpy(); pa[b] = (q * epar[torch.tensor(P_ix[b], device=dev)].float()).sum(1).cpu().numpy()
            if seed == 0: wr[b] = (eq[torch.tensor(W_ix[b], device=dev)].float() * ev).sum(1).cpu().numpy()
    res["tlm_s%d" % seed] = sc; res["parent_s%d" % seed] = pa
    if seed == 0: res["tlm_s0_wrong"] = wr
    print("seed", seed, "mean %.4f parent mean %.4f" % (sc.mean(), pa.mean()), flush=True)
ob = {}
for fn in sorted(glob.glob(C + "/gate12/scores/scores_*.jsonl")):
    for line in open(fn):
        if '"|v' not in line: continue
        r = json.loads(line)
        if r["key"] in hkeys: ob[r["key"]] = (r["cond"], r["unc"], r["n"])
print("one-body found", len(ob), "of", len(hel), flush=True)
res["cond"] = np.array([ob.get(m["key"], (np.nan,) * 3)[0] for m in hel], np.float32); res["unc"] = np.array([ob.get(m["key"], (np.nan,) * 3)[1] for m in hel], np.float32); res["ntok"] = np.array([ob.get(m["key"], (np.nan,) * 3)[2] for m in hel], np.float32)
np.savez_compressed(outd + "/variants_held_scores.npz", **res); print("written")
