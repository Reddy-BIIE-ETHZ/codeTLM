#!/usr/bin/env python3
"""Gates 9 and 10, the heads: layer and pooling re-test, then training and evaluation on the locked split v2.

Features are the frozen Qwen2.5-Coder-7B states of gate 8. Each side has a feedforward head (3584 -> 768 -> 512, GELU, dropout 0.1) on standardised features; the score is the cosine of the two 512-vectors
divided by a learned temperature (initial 0.07); the loss is symmetric InfoNCE with a set of positives in the problem-to-program direction.
A batch holds B problems from B different clusters; each contributes up to M passing programs (the positive set) and up to NEG failing programs of the same problem (hard negatives). Programs of one problem are never
candidates for another problem that a program of it passes (gate 7 pairs, in either direction): these are hidden positives and are masked.
    python3 gate9_heads.py retest  META_DIR OUT_DIR       layer and pooling re-test on an inner split of the training problems
    python3 gate9_heads.py retest2 META_DIR OUT_DIR [EPOCHS]    gate 9b: layer, learning rate and epoch chosen on the pairwise accuracy (environment LAYERS2, LRS, SEEDS)
    python3 gate9_heads.py final   META_DIR OUT_DIR LAYER POOL EPOCHS    three seeds on the training split, evaluation in and out of distribution (EPOCHS = schedule length; environment PRIMARY_EPOCH, SENS_EPOCHS)
META_DIR holds: split_v2.json, verdicts (gate2), programs (gate 8 shards), problems (gate 8), gate7 verdicts, uids and the gate 6 embeddings. Paths are fixed below.
"""
import collections, glob, hashlib, json, math, os, random, sys, time
import numpy as np
import torch, torch.nn as nn, torch.nn.functional as Fn

C = "/path/to/codetlm_root"
mode, out = sys.argv[1], sys.argv[3]
os.makedirs(out, exist_ok=True)
LAYERS = [10, 14, 18, 22]
D, HID, DOUT = 3584, 768, 512
B, M, NEG, LR, WD = 128, 4, 16, 5e-4, 0.01
POOL_N, REPEATS, BOOT = 512, 5, 1000
H = lambda s: int(hashlib.blake2b(s.encode(), digest_size=4).hexdigest(), 16)
dev = "cuda"
EXCL_HELDPROG = os.environ.get("EXCL_HELDPROG") == "1"     # gate 9c: leave the programs withheld by gate 10 (the in-distribution test) out of the inner training masks of the selection stage

# ------------------------------------------------------------------ data
split = json.load(open(C + "/gate6/out_v2/split_v2.json"))
role = {u: s["role"] for u, s in split.items()}; cluster = {u: s["cluster"] for u, s in split.items()}
prog = []                                   # (key, problem, passing, lineage)
ps = collections.Counter()
for fn in sorted(glob.glob(C + "/gate2/verdicts/verdicts_*.jsonl")):
    for line in open(fn):
        r = json.loads(line); ok = set(r["v"]) == {"p"}
        prog.append(("%s|%s|%d" % (r["uid"], r["lineage"], r["draw"]), r["uid"], ok, r["lineage"])); ps[r["uid"]] += ok
prog = [p for p in prog if ps[p[1]] > 0]    # problems with at least one passing program
print("programs of problems with a pass", len(prog), "problems", len({p[1] for p in prog}), flush=True)
# hidden positives: pairs of problems linked by a passing cross-problem program (gate 7), either direction
hidden = collections.defaultdict(set)
for fn in sorted(glob.glob(C + "/gate7/verdicts/g7_verdicts_*.jsonl")):
    for line in open(fn):
        r = json.loads(line); a = r["pid"].split("|")[0]
        if r["target"] != a and set(r["v"]) == {"p"}:
            hidden[a].add(r["target"]); hidden[r["target"]].add(a)
# features
def load_feats(kind, keyset, dirpath):
    rows = {}; arrs = []
    for fn in sorted(glob.glob(dirpath + "/keys_*.json")):
        s = fn.split("keys_")[1][:-5]
        keys = json.load(open(fn)); F = np.load("%s/feats_%s.npy" % (dirpath, s), mmap_mode="r")
        sel = [i for i, k in enumerate(keys) if k in keyset]
        if sel:
            arrs.append(np.ascontiguousarray(F[np.ix_(sel, SEL[0], SEL[1])] if SEL else F[sel]))     # only the wanted poolings and layers are read from the shards
            for j, i in enumerate(sel): rows[keys[i]] = (len(arrs) - 1, j)
    return rows, arrs
SEL = None      # (poolings, layer indices) to read; None reads everything (mode retest)
if mode == "final":
    SEL = ([int(sys.argv[5])], [LAYERS.index(int(sys.argv[4]))])
elif mode == "retest2":
    SEL = ([0], [LAYERS.index(int(x)) for x in os.environ.get("LAYERS2", "14,18,22").split(",")])
t0 = time.time()
pkeys = {p[0] for p in prog}
prow, parr = load_feats("programs", pkeys, C + "/gate8/feats_programs")
qrow, qarr = load_feats("problems", set(role), C + "/gate8/feats_problems")
print("features loaded: programs", len(prow), "problems", len(qrow), "%.0f s" % (time.time() - t0), flush=True)
prog = [p for p in prog if p[0] in prow]
P_ALL = np.concatenate(parr) if len(parr) > 1 else parr[0]
offs = np.cumsum([0] + [len(a) for a in parr])
pidx = np.array([offs[prow[p[0]][0]] + prow[p[0]][1] for p in prog])
Q_ALL = np.concatenate(qarr) if len(qarr) > 1 else qarr[0]
qoffs = np.cumsum([0] + [len(a) for a in qarr])
qlist = sorted(qrow); qidx = {u: qoffs[qrow[u][0]] + qrow[u][1] for u in qlist}
del parr, qarr
pk = [p[0] for p in prog]; pprob = [p[1] for p in prog]; ppass = np.array([p[2] for p in prog]); plin = [p[3] for p in prog]
by_prob = collections.defaultdict(lambda: ([], []))
for i, p in enumerate(prog):
    by_prob[p[1]][0 if p[2] else 1].append(i)
heldprog = np.array([H("holdprog|" + k) % 10 == 0 for k in pk])    # 10% of programs never trained on (in-distribution evaluation)

def feats(pool, layer):
    """(programs, problems) feature matrices on the GPU for one layer and pooling (0 = mean, 1 = last token)."""
    li = LAYERS.index(layer)
    if SEL: pool, li = SEL[0].index(pool), SEL[1].index(li)
    Pm = torch.tensor(P_ALL[pidx, pool, li]).to(dev)
    Qm = torch.tensor(Q_ALL[np.array([qidx[u] for u in qlist]), pool, li]).to(dev)
    return Pm, Qm

class Head(nn.Module):
    def __init__(s, mu, sd):
        super().__init__(); s.register_buffer("mu", mu); s.register_buffer("sd", sd)
        s.net = nn.Sequential(nn.Linear(D, HID), nn.GELU(), nn.Dropout(0.1), nn.Linear(HID, DOUT))
    def forward(s, x): return Fn.normalize(s.net(((x.float() - s.mu) / s.sd)), dim=-1)

def nparams(m): return sum(p.numel() for p in m.parameters() if p.requires_grad)

def make_batches(probs, rng):
    """Batches of problems from distinct clusters, greedy fill over a shuffled order."""
    order = probs[:]; rng.shuffle(order); batches, cur, cl = [], [], set()
    rest = order
    while rest:
        nxt = []
        for u in rest:
            if cluster[u] in cl or len(cur) == B: nxt.append(u)
            else: cur.append(u); cl.add(cluster[u])
        if cur: batches.append(cur)
        cur, cl = [], set(); rest = nxt
        if len(nxt) == len(order): break
    return [b for b in batches if len(b) >= 8]

def train(train_probs, train_mask, Pm, Qm, epochs, seed, log_every=None, val=None):
    """train_mask: boolean over programs that may be used. val: function(hp, ha) -> dict, evaluated every epoch when given."""
    rng = random.Random(seed); torch.manual_seed(seed)
    use = torch.tensor(train_mask, device=dev)
    qi = {u: i for i, u in enumerate(qlist)}
    mu_p = Pm[use].float().mean(0); sd_p = Pm[use].float().std(0) + 1e-6
    tq = torch.tensor([qi[u] for u in train_probs], device=dev)
    mu_q = Qm[tq].float().mean(0); sd_q = Qm[tq].float().std(0) + 1e-6
    hq, hp = Head(mu_q, sd_q).to(dev), Head(mu_p, sd_p).to(dev)
    logt = nn.Parameter(torch.tensor(math.log(0.07), device=dev))
    opt = torch.optim.AdamW(list(hq.parameters()) + list(hp.parameters()) + [logt], lr=LR, weight_decay=WD)
    pos = {u: [i for i in by_prob[u][0] if train_mask[i]] for u in train_probs}
    neg = {u: [i for i in by_prob[u][1] if train_mask[i]] for u in train_probs}
    probs = [u for u in train_probs if pos[u]]
    steps = epochs * len(make_batches(probs, random.Random(0))); step = 0; curve = []
    for ep in range(epochs):
        hq.train(); hp.train(); tot = 0; nb = 0
        for bt in make_batches(probs, rng):
            cand, cprob, cpass = [], [], []
            for j, u in enumerate(bt):
                a = rng.sample(pos[u], min(M, len(pos[u]))); n = rng.sample(neg[u], min(NEG, len(neg[u])))
                cand += a + n; cprob += [j] * (len(a) + len(n)); cpass += [True] * len(a) + [False] * len(n)
            cand = torch.tensor(cand, device=dev); cprob = torch.tensor(cprob, device=dev); cpass = torch.tensor(cpass, device=dev)
            Bn = len(bt)
            hid = torch.zeros(Bn, Bn, dtype=torch.bool, device=dev)
            for i, u in enumerate(bt):
                for j, v in enumerate(bt):
                    if i != j and v in hidden[u]: hid[i, j] = True
            q = hq(Qm[torch.tensor([qi[u] for u in bt], device=dev)]); a = hp(Pm[cand])
            tau = logt.exp().clamp(min=0.01)
            S = q @ a.T / tau                                           # (B, N)
            own = cprob.unsqueeze(0) == torch.arange(Bn, device=dev).unsqueeze(1)    # candidate belongs to problem i
            masked = hid[:, cprob]                                      # candidate belongs to a problem hidden for i
            Sm = S.masked_fill(masked, -1e9)
            posm = own & cpass.unsqueeze(0)
            l_pa = -(torch.logsumexp(S.masked_fill(~posm, -1e9), 1) - torch.logsumexp(Sm, 1)).mean()
            anchors = torch.nonzero(cpass).squeeze(1)
            Sa = (S[:, anchors]).T                                      # (anchors, B)
            Sa = Sa.masked_fill(hid[cprob[anchors]], -1e9)
            l_ap = Fn.cross_entropy(Sa, cprob[anchors])
            loss = 0.5 * (l_pa + l_ap)
            lr = LR * min(1.0, (step + 1) / (0.05 * steps)) * 0.5 * (1 + math.cos(math.pi * step / steps))
            for g in opt.param_groups: g["lr"] = lr
            opt.zero_grad(); loss.backward(); opt.step(); step += 1; tot += loss.item(); nb += 1
        if val is not None:
            hq.eval(); hp.eval()
            global _TAU; _TAU = float(logt.exp())
            with torch.no_grad(): r = val(hq, hp, Pm, Qm)
            curve.append({"epoch": ep + 1, "loss": tot / max(nb, 1), "tau": float(logt.exp()), **r})
            print("epoch", ep + 1, "loss %.4f tau %.4f" % (tot / max(nb, 1), float(logt.exp())), {k: round(v, 4) for k, v in r.items()}, flush=True)
    hq.eval(); hp.eval()
    return hq, hp, float(logt.exp()), curve

# ------------------------------------------------------------------ evaluation
_uids6 = json.load(open(C + "/gate6/out/uids.json")); _Eq6 = np.load(C + "/gate6/out/embeddings_standardised_fp16.npy").astype(np.float32)
QE = {u: _Eq6[i] for i, u in enumerate(_uids6)}      # statement embeddings of the TLM encoder (gate 6), used only to find the nearest problems
NEAR_K = 20
def evaluate(hq, hp, Pm, Qm, probs, prog_mask, seed, shuffle=False, detail=False, dump=None):
    """probs: problems to query; prog_mask: programs that form the pool. Returns per-problem metrics.
    p2a_easy: one positive among POOL_N-1 passing programs of other problems; p2a_hard: one positive among the failing programs of the same problem;
    a2p: one passing program, its problem among POOL_N problems. Decoys never come from the cluster of the query or from a problem hidden for it.
    dump: a dict of lists; when given, every sampled pool is recorded (program and problem rows and the float32 scores), so that every metric can be recomputed from the saved scores."""
    qi = {u: i for i, u in enumerate(qlist)}
    with torch.no_grad():
        ea = hp(Pm); eq = hq(Qm)
    rng = np.random.default_rng(seed)
    pass_idx = {u: [i for i in by_prob[u][0] if prog_mask[i]] for u in probs}
    fail_idx = {u: [i for i in by_prob[u][1] if prog_mask[i]] for u in probs}
    probs = [u for u in probs if pass_idx[u]]
    pool_ids = np.array([i for i in range(len(prog)) if prog_mask[i] and ppass[i]])
    pool_prob = np.array([pprob[i] for i in pool_ids]); pool_cl = np.array([cluster[p] for p in pool_prob])
    uprobs = np.array(probs); ucl = np.array([cluster[u] for u in probs]); UE = np.stack([QE[x] for x in probs])
    res = {}
    perm = {u: probs[(k + 1 + rng.integers(0, len(probs) - 1)) % len(probs)] for k, u in enumerate(probs)} if shuffle else None
    for k, u in enumerate(probs):
        qu = perm[u] if shuffle else u
        q = eq[qi[qu]]
        bad_p = hidden[u] | {u}
        okp = ~np.isin(pool_prob, list(bad_p)) & (pool_cl != cluster[u])
        cands = pool_ids[okp]
        okq = ~np.isin(uprobs, list(bad_p)) & (ucl != cluster[u])
        qc = uprobs[okq]
        m = {"p2a_easy_r1": 0., "p2a_easy_r5": 0., "p2a_easy_r10": 0., "p2a_easy_pct": 0., "a2p_r1": 0., "a2p_r5": 0., "a2p_r10": 0., "a2p_pct": 0., "p2a_hard_r1": 0., "p2a_hard_pair": 0., "p2a_near_r1": 0., "p2a_near_pair": 0., "_near": 0}
        nh = 0
        for r in range(REPEATS):
            a = int(rng.choice(pass_idx[u]))
            dec = cands[rng.choice(len(cands), size=min(POOL_N - 1, len(cands)), replace=False)]
            sp = float(q @ ea[a]); sd_ = (ea[torch.tensor(dec, device=dev)] @ q).cpu().numpy()
            rank = 1 + int((sd_ > sp).sum())
            if dump is not None:
                dump["easy_query"].append(k); dump["easy_query_used"].append(qi[qu]); dump["easy_pos"].append(a)
                dump["easy_dec"].append(np.pad(np.asarray(dec, dtype=np.int64), (0, POOL_N - 1 - len(dec)), constant_values=-1))
                dump["easy_scores"].append(np.pad(np.concatenate([[sp], sd_]).astype(np.float32), (0, POOL_N - 1 - len(dec)), constant_values=np.nan))
            for K in (1, 5, 10): m["p2a_easy_r%d" % K] += (rank <= K) / REPEATS
            m["p2a_easy_pct"] += float((sd_ < sp).mean()) / REPEATS
            # a to p: the program a (its own problem u) against POOL_N problems
            pr = rng.choice(len(qc), size=min(POOL_N - 1, len(qc)), replace=False)
            ids = torch.tensor([qi[x] for x in qc[pr]] + [qi[qu]], device=dev)
            sc = (eq[ids] @ ea[a]).cpu().numpy(); true = sc[-1]
            rk = 1 + int((sc[:-1] > true).sum())
            if dump is not None:
                ci = ids.cpu().numpy(); dump["a2p_query"].append(k); dump["a2p_prog"].append(a)
                dump["a2p_cands"].append(np.pad(ci, (0, POOL_N - len(ci)), constant_values=-1)); dump["a2p_scores"].append(np.pad(sc.astype(np.float32), (0, POOL_N - len(ci)), constant_values=np.nan))
            for K in (1, 5, 10): m["a2p_r%d" % K] += (rk <= K) / REPEATS
            m["a2p_pct"] += float((sc[:-1] < true).mean()) / REPEATS
        # nearest problems: programs of the NEAR_K problems closest in statement cosine (never the cluster of the query or a hidden problem) as decoys
        cand_q = np.nonzero(okq)[0]
        if len(cand_q) >= NEAR_K:
            top = cand_q[np.argsort(-(UE[cand_q] @ QE[u]))[:NEAR_K]]
            dec = [i for x in uprobs[top] for i in pass_idx[x]]
            if dump is not None: dump["near_query"].append(k); dump["near_problems"].append(np.array([qi[x] for x in uprobs[top]], dtype=np.int64))
            if dec:
                sd2 = (ea[torch.tensor(dec, device=dev)] @ q).cpu().numpy()
                sp2 = (ea[torch.tensor(pass_idx[u], device=dev)] @ q).cpu().numpy()
                m["p2a_near_pair"] = float((sp2[:, None] > sd2[None, :]).mean()); m["p2a_near_r1"] = float(np.mean([(sd2 >= s_).sum() == 0 for s_ in sp2])); m["_near"] = 1; m["_ndec"] = len(dec)
        if fail_idx[u]:
            fi = torch.tensor(fail_idx[u], device=dev); sf = (ea[fi] @ q).cpu().numpy()
            sp_all = (ea[torch.tensor(pass_idx[u], device=dev)] @ q).cpu().numpy()
            m["p2a_hard_pair"] = float((sp_all[:, None] > sf[None, :]).mean())
            m["p2a_hard_r1"] = float(np.mean([(sf >= s).sum() == 0 for s in sp_all]))
            m["_nfail"] = len(fail_idx[u]); nh = 1
        m["_hard"] = nh; res[u] = m
    if dump is not None: dump["query_problems"] = [qi[x] for x in probs]
    return res

def save_dump(path, dump):
    """Saved pools of one evaluation: row indices refer to the program list (programs.json) and to qlist (problems.json) written next to it."""
    np.savez_compressed(path, **{k: np.asarray(v) for k, v in dump.items()})

def summarise(res, rng):
    """Mean over problems with a bootstrap interval over problems; random levels are added."""
    us = list(res); out = {}
    for key in ("p2a_easy_r1", "p2a_easy_r5", "p2a_easy_r10", "p2a_easy_pct", "a2p_r1", "a2p_r5", "a2p_r10", "a2p_pct"):
        v = np.array([res[u][key] for u in us]); bs = np.array([v[rng.integers(0, len(v), len(v))].mean() for _ in range(BOOT)])
        out[key] = [float(v.mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]
    hu = [u for u in us if res[u]["_hard"]]
    for key in ("p2a_hard_r1", "p2a_hard_pair"):
        v = np.array([res[u][key] for u in hu]); bs = np.array([v[rng.integers(0, len(v), len(v))].mean() for _ in range(BOOT)])
        out[key] = [float(v.mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]
    nu = [u for u in us if res[u].get("_near")]
    for key in ("p2a_near_r1", "p2a_near_pair"):
        v = np.array([res[u][key] for u in nu]); bs = np.array([v[rng.integers(0, len(v), len(v))].mean() for _ in range(BOOT)])
        out[key] = [float(v.mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]
    out["near_random_r1"] = float(np.mean([1 / (1 + res[u]["_ndec"]) for u in nu])) if nu else None
    out["n_near_problems"] = len(nu)
    out["n_problems"] = len(us); out["n_hard_problems"] = len(hu)
    out["random"] = {"easy_or_a2p_r1": 1 / POOL_N, "r5": 5 / POOL_N, "r10": 10 / POOL_N, "pct": 0.5, "pair": 0.5,
                     "hard_r1": float(np.mean([1 / (1 + res[u]["_nfail"]) for u in hu])) if hu else None}
    return out

def quick(res):
    flag = {"p2a_hard_pair": "_hard", "p2a_near_pair": "_near"}
    return {k: float(np.mean([res[u][k] for u in res if k not in flag or res[u].get(flag[k])] or [0.0])) for k in ("p2a_easy_r10", "a2p_r10", "p2a_hard_pair", "p2a_near_pair")}

# ------------------------------------------------------------------ modes
train_probs_all = [u for u in role if role[u] == "train" and u in by_prob and u in qidx]
held_probs = [u for u in role if role[u] == "heldout" and u in by_prob and u in qidx]
if mode == "retest":
    inner_val = [u for u in train_probs_all if H("inner|%d" % cluster[u]) % 100 < 15]
    inner_tr = [u for u in train_probs_all if H("inner|%d" % cluster[u]) % 100 >= 15]
    print("inner split: train", len(inner_tr), "validation", len(inner_val), flush=True)
    _itr = set(inner_tr); trm = np.array([role[pprob[i]] == "train" and pprob[i] in _itr and not (EXCL_HELDPROG and heldprog[i]) for i in range(len(prog))])
    vam = np.array([pprob[i] in set(inner_val) for i in range(len(prog))])
    EP = int(sys.argv[4]) if len(sys.argv) > 4 else 40
    table = []
    for layer in LAYERS:
        for pool in (0, 1):
            Pm, Qm = feats(pool, layer)
            def val(hq, hp, Pm=Pm, Qm=Qm): return quick(evaluate(hq, hp, Pm, Qm, inner_val, vam, 1))
            hq, hp, tau, curve = train(inner_tr, trm, Pm, Qm, EP, 0, val=val)
            best = max(curve, key=lambda c: c["p2a_easy_r10"] + c["a2p_r10"])
            table.append({"layer": layer, "pool": ["mean", "last"][pool], "curve": curve, "best_epoch": best["epoch"], "best": {k: best[k] for k in ("p2a_easy_r10", "a2p_r10", "p2a_hard_pair")}, "final": {k: curve[-1][k] for k in ("p2a_easy_r10", "a2p_r10", "p2a_hard_pair")}, "n_params": nparams(hq) + nparams(hp), "n_val_problems": len(inner_val)})
            print("CONFIG", layer, pool, table[-1]["best"], flush=True)
            del Pm, Qm; torch.cuda.empty_cache()
    json.dump(table, open(out + "/retest.json", "w"), indent=1)
elif mode == "retest2":
    # Gate 9b (P2 decisions 14 and 15): layer, learning rate and epoch chosen on one quantity, the pairwise accuracy of a passing program above the failing programs of the same problem,
    # on the inner validation of gate 9. Layers LAYERS2 with mean pooling, learning rates LRS, seeds SEEDS, a cosine schedule over EP epochs (10 by default). Per-problem accuracies are saved at every epoch.
    inner_val = [u for u in train_probs_all if H("inner|%d" % cluster[u]) % 100 < 15]
    inner_tr = [u for u in train_probs_all if H("inner|%d" % cluster[u]) % 100 >= 15]
    _itr = set(inner_tr); trm = np.array([role[pprob[i]] == "train" and pprob[i] in _itr and not (EXCL_HELDPROG and heldprog[i]) for i in range(len(prog))])
    vam = np.array([pprob[i] in set(inner_val) for i in range(len(prog))])
    EP = int(sys.argv[4]) if len(sys.argv) > 4 else 10
    L2 = [int(x) for x in os.environ.get("LAYERS2", "14,18,22").split(",")]; LRS = [float(x) for x in os.environ.get("LRS", "5e-4,1e-4").split(",")]; SEEDS = [int(x) for x in os.environ.get("SEEDS", "0,1").split(",")]
    print("inner split: train", len(inner_tr), "validation", len(inner_val), "layers", L2, "learning rates", LRS, "seeds", SEEDS, "epochs", EP, flush=True)
    runs = []; pp_all = {}
    for layer in L2:
        Pm, Qm = feats(0, layer)
        for lr in LRS:
            LR = lr
            for seed in SEEDS:
                pp = []
                def val(hq, hp, Pm=Pm, Qm=Qm):
                    res = evaluate(hq, hp, Pm, Qm, inner_val, vam, 1)
                    pp.append({u: res[u]["p2a_hard_pair"] for u in res if res[u]["_hard"]})
                    return quick(res)
                hq, hp, tau, curve = train(inner_tr, trm, Pm, Qm, EP, seed, val=val)
                key = "%d|%g|%d" % (layer, lr, seed)
                pp_all[key] = [[pp[e][u] for u in sorted(pp[e])] for e in range(len(pp))]; pp_all[key + "|problems"] = sorted(pp[0])
                runs.append({"layer": layer, "lr": lr, "seed": seed, "curve": curve, "n_params": nparams(hq) + nparams(hp)})
                print("RUN", key, [round(c["p2a_hard_pair"], 4) for c in curve], flush=True)
        del Pm, Qm; torch.cuda.empty_cache()
    json.dump({"runs": runs, "epochs": EP}, open(out + "/retest2.json", "w"), indent=1); json.dump(pp_all, open(out + "/retest2_per_problem.json", "w"))
    # the rule of decision 15, applied here so that the result is written with the data
    cfgs = sorted({(r["layer"], r["lr"]) for r in runs}); probs_h = pp_all["%d|%g|%d|problems" % (runs[0]["layer"], runs[0]["lr"], runs[0]["seed"])]
    def curve_pp(cfg):    # (epochs, problems): per-problem accuracy averaged over seeds
        return np.mean([np.array(pp_all["%d|%g|%d" % (cfg[0], cfg[1], sd)]) for sd in SEEDS], axis=0)
    cur = {c: curve_pp(c) for c in cfgs}; mean_curve = {c: cur[c].mean(1) for c in cfgs}
    best_ep = {c: int(np.argmax(mean_curve[c])) for c in cfgs}
    _d = os.environ.get("DEFAULT", "14,5e-4").split(","); default = (int(_d[0]), float(_d[1]))
    assert default in cfgs, (default, cfgs)
    lines = ["# Gate 9b: selection on the pairwise accuracy against the failing programs of the same problem (inner validation, %d problems, seeds averaged)\n" % len(probs_h), "| layer | learning rate | best epoch | accuracy at the best epoch | difference to the default | standard error | more than 2 standard errors |", "|---|---|---|---|---|---|---|"]
    winners = []
    for c in cfgs:
        d = cur[c][best_ep[c]] - cur[default][best_ep[default]]; se = d.std(ddof=1) / np.sqrt(len(d)); ok = c != default and d.mean() > 2 * se
        if ok: winners.append(c)
        lines.append("| %d | %g | %d | %.4f | %+.4f | %.4f | %s |" % (c[0], c[1], best_ep[c] + 1, mean_curve[c][best_ep[c]], d.mean(), se, "yes" if ok else ("default" if c == default else "no")))
    chosen = max(winners, key=lambda c: mean_curve[c][best_ep[c]]) if winners else default
    ep_choice = 1 + next(e for e in range(EP) if mean_curve[chosen][e] >= mean_curve[chosen][best_ep[chosen]] - 0.01)
    lines += ["", "Chosen configuration: layer %d, learning rate %g. Epoch for gate 10: %d (smallest epoch within 0.01 of the best accuracy %.4f of this configuration under the %d-epoch schedule)." % (chosen[0], chosen[1], ep_choice, mean_curve[chosen][best_ep[chosen]], EP), "", "Accuracy per epoch (seeds averaged):", "", "| layer | learning rate | " + " | ".join(str(e + 1) for e in range(EP)) + " |", "|---|---|" + "---|" * EP]
    for c in cfgs: lines.append("| %d | %g | " % c + " | ".join("%.4f" % x for x in mean_curve[c]) + " |")
    open(out + "/gate9b_selection.md", "w").write("\n".join(lines) + "\n"); print("\n".join(lines))
    json.dump({"chosen": list(chosen), "epoch": ep_choice, "winners": [list(w) for w in winners]}, open(out + "/gate9b_choice.json", "w"))
elif mode == "final":
    layer, pool, EP = int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])
    Pm, Qm = feats(pool, layer)
    trm = np.array([role[pprob[i]] == "train" and not heldprog[i] for i in range(len(prog))])
    id_probs = [u for u in train_probs_all if any(heldprog[i] for i in by_prob[u][0])]
    ood_mask = np.array([role[pprob[i]] == "heldout" for i in range(len(prog))])
    id_mask = np.array([role[pprob[i]] == "train" and heldprog[i] for i in range(len(prog))])
    # novelty of the held-out problems: largest cosine to a training problem, TLM encoder (gate 6) and bge
    uids = json.load(open(C + "/gate6/out/uids.json")); ui = {u: i for i, u in enumerate(uids)}
    Eq = np.load(C + "/gate6/out/embeddings_standardised_fp16.npy").astype(np.float32); Eb = np.load(C + "/gate6/out/embeddings_bge_fp16.npy").astype(np.float32)
    tr_ids = np.array([ui[u] for u in uids if role[u] == "train"])
    nov = {u: (float((Eq[ui[u]] @ Eq[tr_ids].T).max()), float((Eb[ui[u]] @ Eb[tr_ids].T).max())) for u in held_probs}
    results = {"layer": layer, "pool": ["mean", "last"][pool], "epochs": EP, "seeds": {}, "train_problems": len([u for u in train_probs_all if any(trm[i] and ppass[i] for i in by_prob[u][0])]), "train_passing_programs": int((trm & ppass).sum()), "train_failing_programs": int((trm & ~ppass).sum())}
    # baseline with no training (P2 decision 16): the cosine between the frozen features, standardised with the training statistics, of the problem and of the program, in every pool
    class IdHead(nn.Module):
        def __init__(s, mu, sd):
            super().__init__(); s.register_buffer("mu", mu); s.register_buffer("sd", sd)
        def forward(s, x): return Fn.normalize((x.float() - s.mu) / s.sd, dim=-1)
    _use = torch.tensor(trm, device=dev); _qi = {u: i for i, u in enumerate(qlist)}; _tq = torch.tensor([_qi[u] for u in train_probs_all], device=dev)
    b_hq = IdHead(Qm[_tq].float().mean(0), Qm[_tq].float().std(0) + 1e-6).to(dev); b_hp = IdHead(Pm[_use].float().mean(0), Pm[_use].float().std(0) + 1e-6).to(dev)
    bd = {n: collections.defaultdict(list) for n in ("ood", "id", "ood_shuffled")}; brng = np.random.default_rng(99)
    b_ood = evaluate(b_hq, b_hp, Pm, Qm, held_probs, ood_mask, 100, dump=bd["ood"]); b_id = evaluate(b_hq, b_hp, Pm, Qm, id_probs, id_mask, 200, dump=bd["id"]); b_sh = evaluate(b_hq, b_hp, Pm, Qm, held_probs, ood_mask, 300, shuffle=True, dump=bd["ood_shuffled"])
    results["baseline_no_training"] = {"ood": summarise(b_ood, brng), "id": summarise(b_id, brng), "ood_shuffled": summarise(b_sh, brng)}
    for n, d in bd.items(): save_dump("%s/pools_baseline_%s.npz" % (out, n), d)
    json.dump({"ood": b_ood, "id": b_id, "ood_shuffled": b_sh}, open("%s/per_problem_baseline.json" % out, "w"))
    print("baseline without training: ood easy r10", results["baseline_no_training"]["ood"]["p2a_easy_r10"], "hard pair", results["baseline_no_training"]["ood"]["p2a_hard_pair"], flush=True)
    del b_hq, b_hp; torch.cuda.empty_cache()
    # EP is the length of the cosine schedule. The primary epoch (PRIMARY_EPOCH, from gate 9b) gives the result of the paper; the epochs of SENS_EPOCHS are evaluated in the same runs and reported as a sensitivity curve, never used to choose.
    PRIMARY = int(os.environ.get("PRIMARY_EPOCH", EP)); SENS = [int(x) for x in os.environ.get("SENS_EPOCHS", "").split(",") if x]; EV = sorted({PRIMARY, *SENS})
    results.update({"primary_epoch": PRIMARY, "sensitivity_epochs": [e for e in EV if e != PRIMARY], "sensitivity": {}}); print("schedule", EP, "epochs; evaluated after epochs", EV, "primary", PRIMARY, flush=True)
    def eval_all(hq, hp, tau, seed, epoch):
        primary = epoch == PRIMARY
        r = {"epoch": epoch, "tau": tau, "n_params": nparams(hq) + nparams(hp), "n_params_each": [nparams(hq), nparams(hp)]}
        dumps = {n: collections.defaultdict(list) for n in ("ood", "id", "ood_shuffled")} if primary else {n: None for n in ("ood", "id", "ood_shuffled")}
        ood = evaluate(hq, hp, Pm, Qm, held_probs, ood_mask, 100 + seed, dump=dumps["ood"]); idr = evaluate(hq, hp, Pm, Qm, id_probs, id_mask, 200 + seed, dump=dumps["id"])
        sh = evaluate(hq, hp, Pm, Qm, held_probs, ood_mask, 300 + seed, shuffle=True, dump=dumps["ood_shuffled"])
        json.dump({"ood": ood, "id": idr, "ood_shuffled": sh}, open("%s/per_problem_seed%d_epoch%d.json" % (out, seed, epoch), "w"))
        if primary:
            # saved for the audit, float32: every sampled pool with its scores, the 512-d embeddings of all problems and of the evaluated programs, and the heads
            for n, d in dumps.items(): save_dump("%s/pools_seed%d_%s.npz" % (out, seed, n), d)
            evm = np.nonzero(ood_mask | id_mask)[0]
            with torch.no_grad():
                ea_ = torch.cat([hp(Pm[torch.tensor(evm[i:i + 65536], device=dev)]) for i in range(0, len(evm), 65536)]).float().cpu().numpy(); eq_ = hq(Qm).float().cpu().numpy()
            np.savez("%s/embeddings_seed%d_float32.npz" % (out, seed), program_rows=evm, programs=ea_, problems=eq_)
            torch.save({"hq": hq.state_dict(), "hp": hp.state_dict(), "tau": tau}, "%s/heads_seed%d.pt" % (out, seed))
        brng = np.random.default_rng(seed)
        r["ood"] = summarise(ood, brng); r["id"] = summarise(idr, brng); r["ood_shuffled"] = summarise(sh, brng)
        bins = {}      # by novelty of the problem
        for name, col, edges in (("tlm_cos", 0, [0.0, 0.5, 0.6, 0.65, 0.70]), ("bge_cos", 1, [0.0, 0.80, 0.86, 0.90, 1.01])):
            for lo, hi in zip(edges[:-1], edges[1:]):
                us = [u for u in ood if lo <= nov[u][col] < hi]
                if len(us) >= 10: bins["%s [%.2f,%.2f)" % (name, lo, hi)] = summarise({u: ood[u] for u in us}, brng)
        r["ood_by_novelty"] = bins
        print("seed", seed, "epoch", epoch, "ood easy r10", r["ood"]["p2a_easy_r10"][0], "a2p r10", r["ood"]["a2p_r10"][0], "hard pair", r["ood"]["p2a_hard_pair"][0], "id", r["id"]["p2a_easy_r10"][0], "shuffled", r["ood_shuffled"]["p2a_easy_r10"][0], flush=True)
        return r
    for seed in (0, 1, 2):
        got = {}; cnt = [0]
        def val(hq_, hp_, Pm_, Qm_):
            cnt[0] += 1
            if cnt[0] in EV: got[cnt[0]] = eval_all(hq_, hp_, _TAU, seed, cnt[0])
            return {}
        hq, hp, tau, _ = train(train_probs_all, trm, Pm, Qm, EP, seed, val=val)
        results["seeds"][str(seed)] = got[PRIMARY]; results["sensitivity"][str(seed)] = {str(e): got[e] for e in EV if e != PRIMARY}
    results["novelty"] = {u: nov[u] for u in held_probs}
    json.dump(results, open(out + "/final_results.json", "w"), indent=1)
    json.dump(pk, open(out + "/programs.json", "w")); json.dump(qlist, open(out + "/problems.json", "w"))
