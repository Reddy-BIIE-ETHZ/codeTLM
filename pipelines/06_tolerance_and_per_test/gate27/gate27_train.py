#!/usr/bin/env python3
"""Gate 27 of package P6, step 3 (ALPS GPU): the per-test head. Definitions: docs/packages/P6_offtarget/DEFINITIONS_LEVEL2B.md.
Trains the variant tower and the test tower on the partial single-token variants of training-side parents (three seeds), keeps the epoch with the best validation AUC, writes the frozen state dicts and their sha256 BEFORE any held-out score is computed, then scores every held-out single-token variant against its tests and against the tests of another problem (control).
    python3 gate27_train.py HEADS_DIR OUT_NPZ"""
import glob, hashlib, json, os, sys, time
import numpy as np, torch, torch.nn as nn, torch.nn.functional as Fn
def rankdata(x):
    o = np.argsort(x, kind="stable"); r = np.empty(len(x)); r[o] = np.arange(1, len(x) + 1); return r
C = "/path/to/codetlm_root"; G = C + "/gate27"; hdir, out_npz = sys.argv[1:3]; os.makedirs(hdir, exist_ok=True)
dev = "cuda"; D, HID, DOUT = 3584, 768, 512; EPOCHS, BS, LR, WD = 8, 128, 3e-4, 0.01
H4 = lambda x: int(hashlib.blake2b(x.encode(), digest_size=4).hexdigest(), 16)
L = np.load(G + "/data/labels.npz"); tm = json.load(open(G + "/data/testmeta.json")); split = json.load(open(C + "/gate6/out_v2/split_v2.json"))
keys, role, lab, nt, uid, clus = L["key"], L["role"], L["labels"], L["ntest"].astype(int), L["uid"], L["cluster"]
partial = (lab == 0).any(1) & (lab == 1).any(1)
valc = {c for c in set(clus[~role]) if H4("p6val|" + c) % 20 == 0}
is_val = (~role) & partial & np.isin(clus, list(valc)); is_tr = (~role) & partial & ~is_val; is_held = role
print("variants", len(keys), "train partial", is_tr.sum(), "validation", is_val.sum(), "held-out", is_held.sum(), flush=True)
rows = np.nonzero(is_tr | is_val | is_held)[0]; rix = {int(r): j for j, r in enumerate(rows)}; kset = {keys[r]: j for j, r in enumerate(rows)}
V = np.zeros((len(rows), D), np.float16); got = np.zeros(len(rows), bool)
for fn in sorted(glob.glob(C + "/gate11/feats_variants/keys_*.json")):
    s = fn.split("keys_")[1][:-5]; kk = json.load(open(fn)); idx = [(i, kset[k]) for i, k in enumerate(kk) if k in kset]
    if idx:
        F = np.load("%s/gate11/feats_variants/feats_%s.npy" % (C, s), mmap_mode="r"); src = np.array([a for a, _ in idx]); dst = np.array([b for _, b in idx]); V[dst] = np.ascontiguousarray(F[src, 0, 0]); got[dst] = True
print("variant features", got.sum(), "of", len(rows), flush=True); assert got.all()
tkeys = []; tarr = []
for fn in sorted(glob.glob(G + "/feats_tests/keys_*.json")):
    s = fn.split("keys_")[1][:-5]; kk = json.load(open(fn)); F = np.load("%s/feats_tests/feats_%s.npy" % (G, s), mmap_mode="r"); tkeys += kk; tarr.append(np.ascontiguousarray(F[:, 0, 0]))
Tn = np.concatenate(tarr); N = len(Tn); tix = {k: i for i, k in enumerate(tkeys)}; print("test features", N, flush=True)
Tg = torch.zeros((N + 1, D), dtype=torch.float16, device=dev); Tg[:N] = torch.tensor(Tn).to(dev); del Tn, tarr
def test_index(u, n, wrong=None):
    row = np.full(60, N, np.int64); src = u if wrong is None else wrong; m = len(tm[src])
    for i in range(n): row[i] = tix["%s|test|%d" % (src, i if wrong is None else i % m)]
    return row
TI = np.stack([test_index(uid[r], nt[r]) for r in rows]); TIg = torch.tensor(TI).to(dev)
held_u = sorted({u for u in uid[is_held]}); cl = lambda u: split[u]["cluster"]; pool = [v for v in held_u if v in tm]
wrongp = {u: min((v for v in pool if cl(v) != cl(u)), key=lambda v: H4("p5wrong|%s|%s" % (u, v))) for u in held_u}
Vg = torch.tensor(V).to(dev); Lg = torch.tensor(lab[rows]).to(dev); del V
tr_j = np.array([rix[int(r)] for r in np.nonzero(is_tr)[0]]); va_j = np.array([rix[int(r)] for r in np.nonzero(is_val)[0]]); he_j = np.array([rix[int(r)] for r in np.nonzero(is_held)[0]])
class Tower(nn.Module):
    def __init__(s, mu, sd):
        super().__init__(); s.register_buffer("mu", mu); s.register_buffer("sd", sd); s.net = nn.Sequential(nn.Linear(D, HID), nn.GELU(), nn.Dropout(0.1), nn.Linear(HID, DOUT))
    def forward(s, x): return Fn.normalize(s.net((x.float() - s.mu) / s.sd), dim=-1)
mu_v = Vg[tr_j].float().mean(0); sd_v = Vg[tr_j].float().std(0).clamp(min=1e-3)
tr_tests = torch.unique(TIg[torch.tensor(tr_j, device=dev)].flatten()); tr_tests = tr_tests[tr_tests < N]; mu_t = Tg[tr_tests].float().mean(0); sd_t = Tg[tr_tests].float().std(0).clamp(min=1e-3)
class Model(nn.Module):
    def __init__(s):
        super().__init__(); s.hv = Tower(mu_v.clone(), sd_v.clone()); s.ht = Tower(mu_t.clone(), sd_t.clone()); s.log_t = nn.Parameter(torch.tensor(2.3)); s.bias = nn.Parameter(torch.tensor(0.0))
    def logits(s, v, t_idx):
        ev = s.hv(v); et = s.ht(Tg[t_idx.flatten()]).view(t_idx.shape[0], 60, -1); return s.log_t.exp() * (ev.unsqueeze(1) * et).sum(-1) + s.bias
def run_logits(m, js, ti_override=None, bs=512):
    m.eval(); outl = []
    with torch.no_grad():
        for a in range(0, len(js), bs):
            b = torch.tensor(js[a:a + bs], device=dev); ti = TIg[b] if ti_override is None else ti_override[a:a + bs]; outl.append(m.logits(Vg[b], ti).float().cpu().numpy())
    return np.concatenate(outl)
def val_auc(m):
    lg = run_logits(m, va_j); y = lab[rows[va_j]] if False else Lg[torch.tensor(va_j, device=dev)].cpu().numpy(); a = []
    for i in range(len(lg)):
        v = y[i] != 2; r = rankdata(lg[i][v]); f = y[i][v] == 1; n1 = f.sum()
        if 0 < n1 < len(f): a.append((r[f].sum() - n1 * (n1 + 1) / 2) / (n1 * (len(f) - n1)))
    return float(np.mean(a))
log = {}
for seed in (0, 1, 2):
    torch.manual_seed(seed); rng = np.random.default_rng(seed); m = Model().to(dev); opt = torch.optim.AdamW(m.parameters(), lr=LR, weight_decay=WD); best = (-1, None, 0); t0 = time.time()
    for ep in range(1, EPOCHS + 1):
        m.train(); perm = rng.permutation(tr_j); tl = 0; nb = 0
        for a in range(0, len(perm), BS):
            b = torch.tensor(perm[a:a + BS], device=dev); y = Lg[b]; mask = (y != 2).float(); lg = m.logits(Vg[b], TIg[b])
            loss = (Fn.binary_cross_entropy_with_logits(lg, (y == 1).float(), reduction="none") * mask).sum() / mask.sum(); opt.zero_grad(); loss.backward(); opt.step(); tl += loss.item(); nb += 1
        va = val_auc(m); print("seed %d epoch %d train loss %.4f validation AUC %.4f (%.0f s)" % (seed, ep, tl / nb, va, time.time() - t0), flush=True)
        if va > best[0]: best = (va, {k: v.detach().cpu().clone() for k, v in m.state_dict().items()}, ep)
    torch.save({"state": best[1], "epoch": best[2], "val_auc": best[0], "seed": seed}, "%s/heads_pertest_s%d.pt" % (hdir, seed)); log[seed] = (best[2], best[0]); print("seed", seed, "kept epoch", best[2], "validation AUC %.4f" % best[0], flush=True)
with open(G + "/HASHES_HEADS.txt", "w") as f:
    for seed in (0, 1, 2): f.write("%s  heads_pertest_s%d.pt\n" % (hashlib.sha256(open("%s/heads_pertest_s%d.pt" % (hdir, seed), "rb").read()).hexdigest(), seed))
print("heads hashed before any held-out score:", open(G + "/HASHES_HEADS.txt").read(), flush=True)
res = {"key": keys[is_held], "labels": lab[is_held], "ntest": nt[is_held], "uid": uid[is_held], "pid": L["pid"][is_held], "cluster": clus[is_held], "passed": L["passed"][is_held]}
ctrl_ti = torch.tensor(np.stack([test_index(uid[r], nt[r], wrongp[uid[r]]) for r in np.nonzero(is_held)[0]])).to(dev)
for seed in (0, 1, 2):
    d = torch.load("%s/heads_pertest_s%d.pt" % (hdir, seed), map_location="cpu"); m = Model().to(dev); m.load_state_dict(d["state"]); res["logits_s%d" % seed] = run_logits(m, he_j).astype(np.float16)
    if seed == 0: res["ctrl_s0"] = run_logits(m, he_j, ctrl_ti).astype(np.float16)
res["val_log"] = np.array([[s, log[s][0], log[s][1]] for s in log]); np.savez_compressed(out_npz, **res); print("written", out_npz)
