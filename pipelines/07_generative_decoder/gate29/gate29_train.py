#!/usr/bin/env python3
"""Gate 29, step 3 (ALPS GPU, one process per seed): trains decoder A on the passing programs of the training problems with teacher-forced cross-entropy; keeps the epoch with the lowest validation cross-entropy; writes the state dict and its sha256 before any generation.
Definitions: docs/packages/P7_generation/DEFINITIONS_DECODER_A.md.
    python3 gate29_train.py PREP_DIR FEATS_DIR OUT_DIR SEED"""
import glob, hashlib, json, math, os, sys, time
import numpy as np, torch, torch.nn.functional as Fn
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from gate29_model import DecoderA, DIN
prep, fd, out, seed = sys.argv[1:4] + [int(sys.argv[4])]; os.makedirs(out, exist_ok=True); dev = "cuda"; EPOCHS, BS, LR, WD, WARM = 10, 64, 3e-4, 0.01, 500
meta = json.load(open(prep + "/prog_meta.json")); ids = np.load(prep + "/prog_ids.npy"); off = np.load(prep + "/prog_offsets.npy"); uids = meta["uid"]; is_val = np.array(meta["is_val"]); N = len(uids)
index = {}; chunks = []; base = 0
for fn in sorted(glob.glob(fd + "/index_*.json")):
    s = fn.split("index_")[1][:-5]; ix = json.load(open(fn)); F = np.load("%s/feats_%s.npy" % (fd, s), mmap_mode="r"); need = [u for u in ix if u in set(uids)]
    for u in need:
        o, l = ix[u]; chunks.append(torch.from_numpy(np.ascontiguousarray(F[o:o + l]))); index[u] = (base, l); base += l
Fg = torch.cat(chunks).to(dev); del chunks; print("features of", len(index), "problems,", base, "tokens", flush=True)
sample = Fg[torch.randint(0, len(Fg), (200000,), device=dev)].float(); mu, sd = sample.mean(0), sample.std(0).clamp(min=1e-3); del sample
torch.manual_seed(seed); rng = np.random.default_rng(seed); model = DecoderA(mu, sd).to(dev); print("parameters %.2f M" % (sum(p.numel() for p in model.parameters()) / 1e6), flush=True)
opt = torch.optim.AdamW(model.parameters(), lr=LR, weight_decay=WD, betas=(0.9, 0.98)); tr = np.nonzero(~is_val)[0]; va = np.nonzero(is_val)[0]; steps_total = EPOCHS * math.ceil(len(tr) / BS); step = 0
def batch(idx):
    seqs = [torch.from_numpy(ids[off[i]:off[i + 1]].astype(np.int64)) for i in idx]; T = max(len(s) for s in seqs); x = torch.zeros(len(idx), T, dtype=torch.long)
    for r, s in enumerate(seqs): x[r, :len(s)] = s
    mems = [Fg[index[uids[i]][0]:index[uids[i]][0] + index[uids[i]][1]] for i in idx]; M = max(len(m) for m in mems); f = torch.zeros(len(idx), M, DIN, dtype=torch.float16, device=dev)
    for r, m in enumerate(mems): f[r, :len(m)] = m
    return x.to(dev), f, torch.tensor([len(m) for m in mems], device=dev)
def evaluate():
    model.eval(); tot = 0.0; n = 0
    with torch.no_grad(), torch.autocast("cuda", dtype=torch.bfloat16):
        for a in range(0, len(va), 128):
            x, f, ml = batch(va[a:a + 128]); lg = model(x[:, :-1], f, ml).float(); y = x[:, 1:]; m = y != 0; tot += Fn.cross_entropy(lg[m], y[m], reduction="sum").item(); n += m.sum().item()
    model.train(); return tot / n
if os.environ.get('SMOKE'): tr, va, EPOCHS = tr[:1024], va[:128], 1; steps_total = math.ceil(len(tr) / BS)
best = (1e9, None, 0); t0 = time.time()
for ep in range(1, EPOCHS + 1):
    perm = rng.permutation(tr); tl = 0.0; nb = 0
    for a in range(0, len(perm), BS):
        lr = LR * min(1.0, (step + 1) / WARM) * (0.1 + 0.9 * 0.5 * (1 + math.cos(math.pi * step / steps_total)));  [g.__setitem__("lr", lr) for g in opt.param_groups]
        x, f, ml = batch(perm[a:a + BS])
        with torch.autocast("cuda", dtype=torch.bfloat16): lg = model(x[:, :-1], f, ml)
        y = x[:, 1:]; m = y != 0; loss = Fn.cross_entropy(lg.float()[m], y[m]); opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0); opt.step(); tl += loss.item(); nb += 1; step += 1
    v = evaluate(); print("seed %d epoch %d train CE %.4f validation CE %.4f (perplexity %.2f) %.0f s" % (seed, ep, tl / nb, v, math.exp(v), time.time() - t0), flush=True)
    if v < best[0]: best = (v, {k: t.detach().cpu().clone() for k, t in model.state_dict().items()}, ep)
fn = "%s/decoderA_s%d.pt" % (out, seed); torch.save({"state": best[1], "epoch": best[2], "val_ce": best[0], "seed": seed}, fn)
h = hashlib.sha256(open(fn, "rb").read()).hexdigest(); open("%s/HASH_s%d.txt" % (out, seed), "w").write("%s  decoderA_s%d.pt\n" % (h, seed)); print("kept epoch", best[2], "validation CE %.4f" % best[0], "sha256", h, flush=True)
