#!/usr/bin/env python3
"""Gate 17 of package P4: the heads of the locked recipe on the frozen features of another size of the encoder (Qwen2.5-Coder-1.5B or 32B), on the cells of cells_gate17.json (the rungs of 251, 1,000, 4,000 and 5,808 problems at a cap of 4 passing programs, and the endpoint), three seeds, the same number of optimiser steps.
A copy of gate16_scaling.py with the feature directories, the width of the features and the stored layer taken from the environment: FEATP, FEATQ (the features of the programs and of the statements, shape (n, 1, 1, width)), HIDDEN (the width), LAYER and STORED_LAYERS (the layer, stored alone).
Worker 0 also scores the frozen features with no training (cosine of the standardised features) on the same metrics, as the reference of the encoder.
    python3 gate17_heads.py OUT_DIR CELLS_JSON WORKER_INDEX N_WORKERS"""
import collections, glob, hashlib, json, math, os, random, sys, time
import numpy as np
import torch, torch.nn as nn, torch.nn.functional as Fn

C = "/path/to/codetlm_root"
out = sys.argv[1]; CELLFILE = sys.argv[2]; WI, WN = int(sys.argv[3]), int(sys.argv[4]); SEEDS = [int(x) for x in os.environ.get("SEEDS_ENV", "0,1,2").split(",")]
EP = int(os.environ.get("EP", "10")); EVE = [int(x) for x in os.environ.get("EVAL_EPOCHS", "3,5,10").split(",")]
LAYER = int(os.environ.get("LAYER", "18")); VAR = os.environ.get("VARIANTS", C + "/gate11/variants"); VFE = os.environ.get("VFEATS", C + "/gate11/feats_variants"); ARD = os.environ.get("AR", C + "/gate12/scores")
L4KIND = os.environ.get("L4KIND")      # gate 13c: json file {variant key: token kind} for the single-token variants of held-out parents; adds the statistic l4_scan_kind (level 4 matched by token kind)
NORETR = os.environ.get("NORETR") == "1"; TOTAL_STEPS = int(os.environ.get("TOTAL_STEPS", "430")); EVAL_AT = int(os.environ.get("EVAL_AT", "129"))
SMOKE = os.environ.get("SMOKE") == "1"; NOVAR = os.environ.get("NOVAR") == "1"; SPECD = os.environ.get("SPEC"); SAVE_HEADS = os.environ.get("SAVE_HEADS") == "1"
if SMOKE: EP, EVE = 1, [1]
os.makedirs(out, exist_ok=True)
LAYERS = [int(x) for x in os.environ.get("STORED_LAYERS", "18").split(",")]
D = int(os.environ["HIDDEN"]); HID, DOUT = 768, 512
B, M4, NEG, NV, MV, LR, WD = 128, 4, 16, 16, 4, 5e-4, 0.01
POOL_N, REPEATS, NDRAW, NCALL = 512, 5, 200, 8
if SMOKE: POOL_N, NDRAW = 32, 20
H4 = lambda s: int(hashlib.blake2b(s.encode(), digest_size=4).hexdigest(), 16)
dev = "cuda"; t0 = time.time()
def log(*a): print("%.0f s" % (time.time() - t0), *a, flush=True)

# ------------------------------------------------------------------ data
split = json.load(open(C + "/gate6/out_v2/split_v2.json")); role = {u: s["role"] for u, s in split.items()}; cluster = {u: s["cluster"] for u, s in split.items()}
prog = []                                   # (key, uid, kind p/w/o, lineage, temperature)
ps = collections.Counter()
for fn in sorted(glob.glob(C + "/gate2/verdicts/verdicts_*.jsonl")):
    for line in open(fn):
        r = json.loads(line); v = r["v"]
        k = "p" if set(v) == {"p"} else ("w" if ("r" not in v and "t" not in v and "w" in v) else "o")
        prog.append(("%s|%s|%d" % (r["uid"], r["lineage"], r["draw"]), r["uid"], k, r["lineage"], 0.6 if r["draw"] < 8 else 1.0)); ps[r["uid"]] += k == "p"
prog = [p for p in prog if ps[p[1]] > 0]
hidden = collections.defaultdict(set)
for fn in sorted(glob.glob(C + "/gate7/verdicts/g7_verdicts_*.jsonl")):
    for line in open(fn):
        r = json.loads(line); a = r["pid"].split("|")[0]
        if r["target"] != a and set(r["v"]) == {"p"}: hidden[a].add(r["target"]); hidden[r["target"]].add(a)
log("programs", len(prog))
def load_feats(keyset, dirpath, sel):
    rows = {}; arrs = []
    for fn in sorted(glob.glob(dirpath + "/keys_*.json")):
        s = fn.split("keys_")[1][:-5]; keys = json.load(open(fn)); F = np.load("%s/feats_%s.npy" % (dirpath, s), mmap_mode="r")
        idx = [i for i, k in enumerate(keys) if k in keyset]
        if idx:
            arrs.append(np.ascontiguousarray(F[np.ix_(idx, sel[0], sel[1])])[:, 0, 0]); 
            for j, i in enumerate(idx): rows[keys[i]] = (len(arrs) - 1, j)
    return rows, arrs
SEL8 = ([0], [LAYERS.index(LAYER)])
prow, parr = load_feats({p[0] for p in prog}, os.environ["FEATP"], SEL8)
qrow, qarr = load_feats(set(role), os.environ["FEATQ"], SEL8)
prog = [p for p in prog if p[0] in prow]
poffs = np.cumsum([0] + [len(a) for a in parr]); PALL = np.concatenate(parr); del parr
pidx = np.array([poffs[prow[p[0]][0]] + prow[p[0]][1] for p in prog]); Pm = torch.tensor(PALL[pidx]).to(dev); del PALL
qoffs = np.cumsum([0] + [len(a) for a in qarr]); QALL = np.concatenate(qarr); del qarr
qlist = sorted(qrow); qix = {u: i for i, u in enumerate(qlist)}; Qm = torch.tensor(QALL[np.array([qoffs[qrow[u][0]] + qrow[u][1] for u in qlist])]).to(dev); del QALL
Np = len(prog); log("features: programs", Np, "problems", len(qlist))
# variants
vmeta = []
if not NOVAR:
    vm = [json.loads(l) for l in open(VAR + "/variants_meta.jsonl")]
    vrow, varr = load_feats({m["key"] for m in vm}, VFE, ([0], [0]))
    vmeta = [m for m in vm if m["key"] in vrow]
    voffs = np.cumsum([0] + [len(a) for a in varr]); VALL = np.concatenate(varr); del varr
    Vm = torch.tensor(VALL[np.array([voffs[vrow[m["key"]][0]] + vrow[m["key"]][1] for m in vmeta])]).to(dev); del VALL
    F = torch.cat([Pm, Vm]); del Vm
else: F = Pm
del Pm; Nv = len(vmeta); log("variants", Nv)
cuid = [p[1] for p in prog] + [m["uid"] for m in vmeta]          # problem of each candidate
heldprog = np.array([H4("holdprog|" + p[0]) % 10 == 0 for p in prog])
trm = np.array([role[p[1]] == "train" and not heldprog[i] for i, p in enumerate(prog)])
byp = collections.defaultdict(list)
for i, p in enumerate(prog): byp[p[1]].append(i)
train_probs = sorted(u for u in byp if role[u] == "train" and any(trm[i] and prog[i][2] == "p" for i in byp[u]))
held_probs = sorted(u for u in byp if role[u] == "heldout" and any(prog[i][2] == "p" for i in byp[u]))
if SMOKE: train_probs, held_probs = train_probs[:600], held_probs[:60]
pos = {u: [i for i in byp[u] if trm[i] and prog[i][2] == "p"] for u in train_probs}
neg = {u: [i for i in byp[u] if trm[i] and prog[i][2] != "p"] for u in train_probs}
anyp = {u: [i for i in byp[u] if trm[i]] for u in train_probs}
vpos, vneg, vany, vpos_s, vneg_s = (collections.defaultdict(list) for _ in range(5))
shuf_rng = random.Random(12345); by_parent = collections.defaultdict(list)
for j, m in enumerate(vmeta):
    if m["role"] == "train": by_parent[m["pid"]].append(Np + j)
for pid, ids in by_parent.items():
    flags = [vmeta[i - Np]["pass"] for i in ids]; shuf_rng.shuffle(flags)       # verdicts shuffled within the parent (arm minus10)
    for i, fs in zip(ids, flags):
        u = vmeta[i - Np]["uid"]
        if u not in pos: continue
        (vpos if vmeta[i - Np]["pass"] else vneg)[u].append(i); vany[u].append(i); (vpos_s if fs else vneg_s)[u].append(i)
mu_p = F[:Np][torch.tensor(trm, device=dev)].float().mean(0); sd_p = F[:Np][torch.tensor(trm, device=dev)].float().std(0) + 1e-6
_tq = torch.tensor([qix[u] for u in train_probs], device=dev); mu_q = Qm[_tq].float().mean(0); sd_q = Qm[_tq].float().std(0) + 1e-6
log("training problems", len(train_probs), "held-out problems", len(held_probs), "training variants", sum(len(v) for v in vany.values()))
def sq(x): return (x.float() - mu_q) / sd_q
def sp(x): return (x.float() - mu_p) / sd_p

# ------------------------------------------------------------------ models
class Head(nn.Module):
    def __init__(s, mu, sd):
        super().__init__(); s.register_buffer("mu", mu); s.register_buffer("sd", sd)
        s.net = nn.Sequential(nn.Linear(D, HID), nn.GELU(), nn.Dropout(0.1), nn.Linear(HID, DOUT))
    def forward(s, x): return Fn.normalize(s.net(((x.float() - s.mu) / s.sd)), dim=-1)
def mlp(i, o): return nn.Sequential(nn.Linear(i, HID), nn.GELU(), nn.Dropout(0.1), nn.Linear(HID, o))
def nparams(*ms): return sum(p.numel() for m in ms for p in m.parameters() if p.requires_grad)

# arm = (family, positive source, positives per problem, variant positives, negatives, variant negatives, fixed temperature, one direction)
ARMSPEC = {
 "full":                 dict(fam="infonce", ps="ver", M=M4, mv=MV, ng="fail", nv="killed"),
 "minus5_pointwise_pair":dict(fam="pointwise", ps="ver", M=M4, mv=MV, ng="fail", nv="killed"),
 "minus6_no_competitors":dict(fam="infonce", ps="ver", M=M4, mv=MV, ng="none", nv="none"),
 "minus7_one_direction": dict(fam="infonce", ps="ver", M=M4, mv=MV, ng="fail", nv="killed", onedir=True),
 "minus8_fixed_temperature": dict(fam="infonce", ps="ver", M=M4, mv=MV, ng="fail", nv="killed", fixtau=True),
 "minus9_no_basin":      dict(fam="infonce", ps="ver", M=1, mv=0, ng="fail", nv="killed"),
 "minus10_no_verifier":  dict(fam="infonce", ps="rnd", M=M4, mv=MV, ng="fail", nv="killed", shufv=True),
 "minus11_uncertified_pool": dict(fam="infonce", ps="ver", M=M4, mv=MV, ng="unc", nv="rand"),
 "minus_variants":       dict(fam="infonce", ps="ver", M=M4, mv=0, ng="fail", nv="none"),
 "clip_like":            dict(fam="infonce", ps="rnd", M=1, mv=0, ng="none", nv="none"),
 "clm_like":             dict(fam="infonce", ps="rnd", M=1, mv=0, ng="unc", nv="none"),
 "ebt_like":             dict(fam="ebt", ps="rnd", M=1, mv=0, ng="unc", nv="none"),
 "jepa_like":            dict(fam="jepa", ps="rnd", M=1, mv=0, ng="none", nv="none"),
 "program_only":         dict(fam="progonly", ps="ver", M=M4, mv=MV, ng="fail", nv="killed"),
}

def make_batches(probs, rng):
    order = probs[:]; rng.shuffle(order); batches = []; rest = order
    while rest:
        cur, cl, nxt = [], set(), []
        for u in rest:
            if cluster[u] in cl or len(cur) == B: nxt.append(u)
            else: cur.append(u); cl.add(cluster[u])
        if cur: batches.append(cur)
        rest = nxt
        if len(nxt) == len(order): break
    return [b for b in batches if len(b) >= 8]

def sample_problem(spec, u, rng):
    """Positives and negatives (indices into F) of one problem for one step of one arm."""
    if spec["ps"] == "ver": P = rng.sample(pos[u], min(spec["M"], len(pos[u])))
    else: P = rng.sample(anyp[u], min(spec["M"], len(anyp[u])))
    PV = []
    if spec["mv"]:
        src = vpos_s[u] if spec.get("shufv") else vpos[u]
        PV = rng.sample(src, min(spec["mv"], len(src)))
    Ps = set(P)
    N = []
    if spec["ng"] == "fail": pool = [i for i in neg[u] if i not in Ps]; N = rng.sample(pool, min(NEG, len(pool)))
    elif spec["ng"] == "unc": pool = [i for i in anyp[u] if i not in Ps]; N = rng.sample(pool, min(NEG, len(pool)))
    NVr = []
    if spec["nv"] == "killed": src = vneg_s[u] if spec.get("shufv") else vneg[u]; NVr = rng.sample(src, min(NV, len(src)))
    elif spec["nv"] == "rand": NVr = rng.sample(vany[u], min(NV, len(vany[u])))
    return P + PV, N + NVr

def train_arm(arm, seed, evaluator):
    spec = ARMSPEC[arm]; fam = spec["fam"]
    torch.manual_seed(seed); rng_b = random.Random(seed * 1000 + 7); rng_s = random.Random(seed * 1000 + 11)
    mods = {}
    if fam in ("infonce", "pointwise"): mods["hq"] = Head(mu_q, sd_q).to(dev); mods["hp"] = Head(mu_p, sd_p).to(dev)
    elif fam == "ebt": mods["net"] = mlp(3 * D, 1).to(dev)
    elif fam == "jepa": mods["g"] = mlp(D, D).to(dev)
    elif fam == "progonly": mods["f"] = mlp(D, 1).to(dev)
    extra = [nn.Parameter(torch.tensor(math.log(0.07), device=dev))]      # log temperature (infonce) or log scale (pointwise)
    bias = nn.Parameter(torch.zeros((), device=dev))
    params = [p for m in mods.values() for p in m.parameters()] + (extra if fam in ("infonce", "pointwise") and not spec.get("fixtau") else []) + ([bias] if fam == "pointwise" else [])
    opt = torch.optim.AdamW(params, lr=LR, weight_decay=WD)
    batches0 = make_batches(train_probs, random.Random(0)); steps = EP * len(batches0); step = 0
    for ep in range(1, EP + 1):
        for m in mods.values(): m.train()
        tot = 0.0; nb = 0
        for bt in make_batches(train_probs, rng_b):
            cand, cprob, cpos = [], [], []
            for j, u in enumerate(bt):
                Pl, Nl = sample_problem(spec, u, rng_s); cand += Pl + Nl; cprob += [j] * (len(Pl) + len(Nl)); cpos += [True] * len(Pl) + [False] * len(Nl)
            cand = torch.tensor(cand, device=dev); cprob = torch.tensor(cprob, device=dev); cpos = torch.tensor(cpos, device=dev); Bn = len(bt)
            hid = torch.zeros(Bn, Bn, dtype=torch.bool, device=dev)
            for i, u in enumerate(bt):
                for j, v in enumerate(bt):
                    if i != j and v in hidden[u]: hid[i, j] = True
            qf = Qm[torch.tensor([qix[u] for u in bt], device=dev)]; af = F[cand]
            own = cprob.unsqueeze(0) == torch.arange(Bn, device=dev).unsqueeze(1); masked = hid[:, cprob]
            if fam == "infonce":
                tau = extra[0].exp().clamp(min=0.01) if not spec.get("fixtau") else torch.tensor(0.07, device=dev)
                S = mods["hq"](qf) @ mods["hp"](af).T / tau; Sm = S.masked_fill(masked, -1e9); posm = own & cpos.unsqueeze(0)
                l_pa = -(torch.logsumexp(S.masked_fill(~posm, -1e9), 1) - torch.logsumexp(Sm, 1)).mean()
                if spec.get("onedir"): loss = l_pa
                else:
                    anchors = torch.nonzero(cpos).squeeze(1); Sa = S[:, anchors].T.masked_fill(hid[cprob[anchors]], -1e9)
                    loss = 0.5 * (l_pa + Fn.cross_entropy(Sa, cprob[anchors]))
            elif fam == "pointwise":
                z = torch.exp(-extra[0]) * (mods["hq"](qf) @ mods["hp"](af).T) + bias       # scale = 1 / temperature, learned
                Y = (own & cpos.unsqueeze(0)).float(); valid = ~masked
                bce = Fn.binary_cross_entropy_with_logits(z, Y, reduction="none")
                lp = (bce * Y * valid).sum() / (Y * valid).sum().clamp(min=1); ln = (bce * (1 - Y) * valid).sum() / ((1 - Y) * valid).sum().clamp(min=1); loss = 0.5 * (lp + ln)
            elif fam == "ebt":
                qs, ps_ = sq(qf), sp(af); Pi, Qi, Y = [], [], []
                pi = torch.nonzero(own & cpos.unsqueeze(0)); Qi.append(pi[:, 0]); Pi.append(pi[:, 1]); Y.append(torch.ones(len(pi), device=dev))
                ni = torch.nonzero(own & ~cpos.unsqueeze(0)); Qi.append(ni[:, 0]); Pi.append(ni[:, 1]); Y.append(torch.zeros(len(ni), device=dev))       # same-target uncertified negatives
                for j in range(Bn):                                   # in-batch negatives: 8 candidates of other problems
                    others = torch.nonzero(~own[j] & ~masked[j]).squeeze(1)
                    if len(others): sel = others[torch.randint(len(others), (8,), device=dev)]; Qi.append(torch.full((8,), j, device=dev)); Pi.append(sel); Y.append(torch.zeros(8, device=dev))
                Qi, Pi, Y = torch.cat(Qi), torch.cat(Pi), torch.cat(Y)
                z = mods["net"](torch.cat([qs[Qi], ps_[Pi], qs[Qi] * ps_[Pi]], 1)).squeeze(1); bce = Fn.binary_cross_entropy_with_logits(z, Y, reduction="none")
                loss = 0.5 * ((bce * Y).sum() / Y.sum().clamp(min=1) + (bce * (1 - Y)).sum() / (1 - Y).sum().clamp(min=1))
            elif fam == "jepa":
                pi = torch.nonzero(own & cpos.unsqueeze(0)); pred = mods["g"](sq(qf))[pi[:, 0]]; tgt = sp(af)[pi[:, 1]]
                loss = (1 - Fn.cosine_similarity(pred, tgt, dim=1)).mean()
            else:                                                       # program_only: pointwise classifier on the program alone
                z = mods["f"](sp(af)).squeeze(1); y = cpos.float(); bce = Fn.binary_cross_entropy_with_logits(z, y, reduction="none")
                loss = 0.5 * ((bce * y).sum() / y.sum().clamp(min=1) + (bce * (1 - y)).sum() / (1 - y).sum().clamp(min=1))
            lr = LR * min(1.0, (step + 1) / (0.05 * steps)) * 0.5 * (1 + math.cos(math.pi * step / steps))
            for g in opt.param_groups: g["lr"] = lr
            opt.zero_grad(); loss.backward(); opt.step(); step += 1; tot += float(loss.detach()); nb += 1
        if ep in EVE:
            for m in mods.values(): m.eval()
            if SAVE_HEADS: torch.save({"mods": {k: m.state_dict() for k, m in mods.items()}, "log_temperature": extra[0].detach().cpu(), "bias": bias.detach().cpu()}, "%s/heads_%s_s%d_e%d.pt" % (out, arm, seed, ep))
            with torch.no_grad(): evaluator(arm, seed, ep, make_scorer(fam, mods, spec, extra, bias), {"loss": tot / max(nb, 1), "n_params": nparams(*mods.values()), "steps": step})
        print(arm, "seed", seed, "epoch", ep, "loss %.4f" % (tot / max(nb, 1)), flush=True)

# ------------------------------------------------------------------ scorers: pair(qi, ci) -> scores of problem qi (index into Qm) with candidate ci (index into F)
class Scorer:
    def __init__(s, fn): s.pair = fn
def chunked(fn, qi, ci, n=65536):
    return torch.cat([fn(qi[i:i + n], ci[i:i + n]) for i in range(0, len(ci), n)]) if len(ci) else torch.zeros(0, device=dev)
def make_scorer(fam, mods, spec, extra, bias):
    if fam in ("infonce", "pointwise"):
        with torch.no_grad():
            eq = mods["hq"](Qm); ea = torch.cat([mods["hp"](F[i:i + 65536]).half() for i in range(0, len(F), 65536)])
        return Scorer(lambda qi, ci: (eq[qi].float() * ea[ci].float()).sum(1))
    if fam == "ebt":
        def fn(qi, ci):
            q, p = sq(Qm[qi]), sp(F[ci]); return mods["net"](torch.cat([q, p, q * p], 1)).squeeze(1)
        return Scorer(lambda qi, ci: chunked(fn, qi, ci, 16384))
    if fam == "jepa":
        gq = Fn.normalize(mods["g"](sq(Qm)), dim=-1)
        return Scorer(lambda qi, ci: chunked(lambda a, b: (gq[a] * Fn.normalize(sp(F[b]), dim=-1)).sum(1), qi, ci, 16384))
    lg = torch.cat([mods["f"](sp(F[i:i + 65536])).squeeze(1) for i in range(0, len(F), 65536)])
    return Scorer(lambda qi, ci: lg[ci])
def frozen_scorer():
    nq = Fn.normalize(sq(Qm), dim=-1)
    return Scorer(lambda qi, ci: chunked(lambda a, b: (nq[a] * Fn.normalize(sp(F[b]), dim=-1)).sum(1), qi, ci, 16384))
def ar_scorer(kind):
    arr = np.full(len(F), np.nan, dtype=np.float32); nt = np.full(len(F), np.nan, dtype=np.float32); kidx = {p[0]: i for i, p in enumerate(prog)}; kidx.update({m["key"]: Np + j for j, m in enumerate(vmeta)})
    for fn in glob.glob(ARD + "/scores_*.jsonl"):
        for line in open(fn):
            r = json.loads(line); i = kidx.get(r["key"])
            if i is not None: arr[i] = r["cond"] if kind in ("cond", "pertoken") else r["cond"] - r["unc"]; nt[i] = r["n"]
    if kind == "pertoken": arr = arr / nt
    a = torch.tensor(arr, device=dev); sc = Scorer(lambda qi, ci: a[ci])
    if SPECD:
        unc = {}; cond12b = {}
        for fn in glob.glob(ARD + "/scores_*.jsonl"):
            for line in open(fn):
                r = json.loads(line); unc[r["key"]] = (r["unc"], r["n"])
        for fn in glob.glob(SPECD + "/scores/scores_*.jsonl"):
            for line in open(fn):
                r = json.loads(line); cond12b[r["key"]] = r["cond"]
        def spec_fn(shuffle):
            if shuffle: return np.full(len(spec_meta), np.nan, dtype=np.float32)       # the statement of another problem has no gate 12b score
            d = np.full(len(spec_meta), np.nan, dtype=np.float32)
            for j, m in enumerate(spec_meta):
                k = m["pid"]; kb = k + ">>" + m["target"]
                if k not in unc or kb not in cond12b: continue
                ua, n = unc[k]; ca = float(arr[kidx[k]])
                if kind == "llr": d[j] = ca - (cond12b[kb] - ua)               # arr holds cond - unc: the likelihood ratio given B has the same unc
                elif kind == "pertoken": d[j] = ca - cond12b[kb] / n          # arr holds cond / n
                else: d[j] = ca - cond12b[kb]
            return d
        sc.spec_fn = spec_fn
    return sc

# ------------------------------------------------------------------ evaluation on the held-out problems
hix = {u: i for i, u in enumerate(held_probs)}
H_pass = {u: [i for i in byp[u] if prog[i][2] == "p"] for u in held_probs}; H_wa = {u: [i for i in byp[u] if prog[i][2] == "w"] for u in held_probs}
H_groups = {}
for u in held_probs:
    g = collections.defaultdict(lambda: ([], []))
    for i in H_pass[u]: g[(prog[i][3], prog[i][4])][0].append(i)
    for i in H_wa[u]: g[(prog[i][3], prog[i][4])][1].append(i)
    H_groups[u] = [(a, b) for a, b in g.values() if a and b]
# held-out parents: strata of variants
KINDS = json.load(open(L4KIND)) if L4KIND else None
par_strata = collections.defaultdict(lambda: collections.defaultdict(lambda: ([], [])))
for j, m in enumerate(vmeta):
    if m["role"] == "heldout" and m["uid"] in hix:
        st = "scan" if m["kind"] == "scan" else ("lib", m["k"]); par_strata[(m["uid"], m["pid"])][st][0 if m["pass"] else 1].append(Np + j)
        if KINDS is not None and m["kind"] == "scan" and m["key"] in KINDS: par_strata[(m["uid"], m["pid"])][("sk", KINDS[m["key"]])][0 if m["pass"] else 1].append(Np + j)
H_par = collections.defaultdict(list)
for (u, pid), strata in par_strata.items(): H_par[u].append({st: (a, b) for st, (a, b) in strata.items() if a and b})
# ---- gate 13b: the specification test
spec_meta = []; spec_t = None
if SPECD:
    kall = {p[0]: i for i, p in enumerate(prog)}
    rows = [json.loads(l) for l in open(SPECD + "/pairs.jsonl")]
    spec_meta = [m for m in rows if m["pid"] in kall and m["target"] in qix and m["pid"].split("|")[0] in qix]
    log("specification test: pairs", len(rows), "with features", len(spec_meta))
    spec_t = dict(ci=torch.tensor([kall[m["pid"]] for m in spec_meta], device=dev), qa=torch.tensor([qix[m["pid"].split("|")[0]] for m in spec_meta], device=dev), qb=torch.tensor([qix[m["target"]] for m in spec_meta], device=dev))
    spec_prog = np.array([kall[m["pid"]] for m in spec_meta]); spec_A = np.array([hix.get(m["pid"].split("|")[0], -1) for m in spec_meta]); spec_kind = np.array([m["kind"] for m in spec_meta])
    np.savez_compressed(out + "/spec_meta.npz", prog=spec_prog, A=spec_A, kind=spec_kind, cos=np.array([m["cos"] for m in spec_meta]), role=np.array([m["role"] for m in spec_meta]), bsplit=np.array([m["bsplit"] for m in spec_meta]))
def spec_diff(scorer, shuffle, seed):
    """score(A, p) - score(B, p) for every pair of the specification test; with shuffle, the statement of A is replaced by that of another held-out problem"""
    if hasattr(scorer, "spec_fn"): return scorer.spec_fn(shuffle)
    qa = spec_t["qa"]
    if shuffle:
        rng = np.random.default_rng(2000 + seed); perm = {u: held_probs[(k + 1 + int(rng.integers(0, len(held_probs) - 1))) % len(held_probs)] for k, u in enumerate(held_probs)}
        qa = torch.tensor([qix[perm.get(m["pid"].split("|")[0], m["pid"].split("|")[0])] for m in spec_meta], device=dev)
    sa = chunked(scorer.pair, qa, spec_t["ci"]); sb = chunked(scorer.pair, spec_t["qb"], spec_t["ci"]); return (sa - sb).float().cpu().numpy()
def spec_summary(d, kind_sel):
    """share of pairs in which the right statement scores higher (ties one half): mean over the pairs of a program, then over the programs of a problem, then over problems"""
    ok = (spec_kind == kind_sel) & ~np.isnan(d) & (spec_A >= 0)
    if not ok.any(): return None
    o = np.where(d[ok] > 0, 1.0, np.where(d[ok] == 0, 0.5, 0.0)); pg = spec_prog[ok]; A = spec_A[ok]
    up, inv = np.unique(pg, return_inverse=True); pm = np.bincount(inv, o) / np.bincount(inv); pa = np.zeros(len(up), dtype=int); pa[inv] = A
    ua, inva = np.unique(pa, return_inverse=True); return float((np.bincount(inva, pm) / np.bincount(inva)).mean())
def pair_acc(sc, a, b):
    """share of (passing, failing) pairs in which the passing candidate scores higher (ties count one half)"""
    d = sc[a].unsqueeze(1) - sc[b].unsqueeze(0); return float(((d > 0).float() + 0.5 * (d == 0).float()).mean())
def evaluate_heldout(scorer, shuffle, seed):
    rng = np.random.default_rng(1000 + seed); perm = {u: held_probs[(k + 1 + int(rng.integers(0, len(held_probs) - 1))) % len(held_probs)] for k, u in enumerate(held_probs)} if shuffle else None
    res = {k: np.full(len(held_probs), np.nan) for k in ("l3", "l3_unmatched", "calls", "solved1", "l4_scan", "l4_lib", "p2a_r1", "p2a_r10", "a2p_r1", "a2p_r10") + (("l4_scan_kind", "l4k_parents") if KINDS is not None else ())}
    ref = {k: np.full(len(held_probs), np.nan) for k in ("calls_random", "solved1_random", "calls_oracle", "solved1_oracle")}
    allpass = [i for u in held_probs for i in H_pass[u]]; allpass_u = np.array([hix[prog[i][1]] for i in allpass]); allpass_t = torch.tensor(allpass, device=dev)
    for k, u in enumerate(held_probs):
        qi = qix[perm[u] if shuffle else u]
        pool = H_pass[u] + H_wa[u]; ct = torch.tensor(pool, device=dev); sc_pool = scorer.pair(torch.full((len(pool),), qi, device=dev), ct)
        loc = {i: n for n, i in enumerate(pool)}
        # level 3, matched on writer and temperature, and unmatched
        if H_groups[u]:
            accs = []
            for a, b in H_groups[u]:
                sa = sc_pool[[loc[i] for i in a]]; sb = sc_pool[[loc[i] for i in b]]; d = sa.unsqueeze(1) - sb.unsqueeze(0); accs.append(float(((d > 0).float() + 0.5 * (d == 0).float()).mean()))
            res["l3"][k] = float(np.mean(accs))
        sa = sc_pool[:len(H_pass[u])]; sb = sc_pool[len(H_pass[u]):]
        if len(sb): d = sa.unsqueeze(1) - sb.unsqueeze(0); res["l3_unmatched"][k] = float(((d > 0).float() + 0.5 * (d == 0).float()).mean())
        # calls to the first correct program among NCALL candidates, identical draws for every scorer
        if len(pool) >= NCALL and len(H_pass[u]):
            r = np.random.default_rng(H4("calls|" + u)); scn = sc_pool.cpu().numpy(); isp = np.array([1] * len(H_pass[u]) + [0] * len(H_wa[u])); calls, sol, rc, rs, oc, os_ = [], [], [], [], [], []
            for _ in range(NDRAW):
                d = r.choice(len(pool), NCALL, replace=False); order = d[np.lexsort((r.random(NCALL), -scn[d]))]; fp = isp[order]; kp = int(isp[d].sum())
                oc.append(1.0 if kp else np.nan); os_.append(1.0 if kp else 0.0); rc.append((NCALL + 1) / (kp + 1) if kp else np.nan); rs.append(kp / NCALL)
                if fp.any(): calls.append(int(np.argmax(fp)) + 1); sol.append(1.0 if fp[0] else 0.0)
                else: calls.append(np.nan); sol.append(0.0)
            res["calls"][k] = np.nanmean(calls) if not np.all(np.isnan(calls)) else np.nan; res["solved1"][k] = np.mean(sol)
            ref["calls_random"][k] = np.nanmean(rc) if not np.all(np.isnan(rc)) else np.nan; ref["solved1_random"][k] = np.mean(rs); ref["calls_oracle"][k] = 1.0 if np.any(~np.isnan(oc)) else np.nan; ref["solved1_oracle"][k] = np.mean(os_)
        # level 4, edit tolerance, matched by parent and stratum
        for kind, key in (("scan", "l4_scan"), ("lib", "l4_lib")) + ((("sk", "l4_scan_kind"),) if KINDS is not None else ()):
            vals = []
            for strata in H_par.get(u, []):
                a_ = [pair for st, pair in strata.items() if ("scan" if st == "scan" else st[0]) == kind]
                if a_:
                    ac = []
                    for a, b in a_:
                        v = torch.tensor(a + b, device=dev); s_ = scorer.pair(torch.full((len(v),), qi, device=dev), v); ac.append(pair_acc(s_, list(range(len(a))), list(range(len(a), len(a) + len(b)))))
                    vals.append(float(np.mean(ac)))
            if vals: res[key][k] = float(np.mean(vals))
            if key == "l4_scan_kind": res["l4k_parents"][k] = len(vals)
    if not shuffle and not NORETR:                                      # retrieval diagnostic, 512-pools, 5 repeats
        rng2 = np.random.default_rng(777 + seed)
        for k, u in enumerate(held_probs):
            qi = qix[u]; bad = hidden[u] | {u}
            okmask = np.array([(held_probs[j] not in bad) and cluster[held_probs[j]] != cluster[u] for j in range(len(held_probs))])
            cand_ok = np.nonzero(okmask[allpass_u])[0]; r1 = r10 = a1 = a10 = 0.0
            qprobs = np.nonzero(okmask)[0]
            for _ in range(REPEATS):
                a = int(rng2.choice(H_pass[u])); dec = allpass_t[torch.tensor(rng2.choice(cand_ok, POOL_N - 1, replace=False), device=dev)]
                cands = torch.cat([torch.tensor([a], device=dev), dec]); s_ = scorer.pair(torch.full((POOL_N,), qi, device=dev), cands); rank = 1 + int((s_[1:] >= s_[0]).sum()); r1 += rank <= 1; r10 += rank <= 10
                qs = torch.tensor([qix[u]] + [qix[held_probs[j]] for j in rng2.choice(qprobs, POOL_N - 1, replace=False)], device=dev); s2 = scorer.pair(qs, torch.full((POOL_N,), a, device=dev)); rk = 1 + int((s2[1:] >= s2[0]).sum()); a1 += rk <= 1; a10 += rk <= 10
            res["p2a_r1"][k], res["p2a_r10"][k], res["a2p_r1"][k], res["a2p_r10"][k] = r1 / REPEATS, r10 / REPEATS, a1 / REPEATS, a10 / REPEATS
    return res, ref
def summarise(res):
    return {k: (None if np.all(np.isnan(v)) else float(np.nanmean(v))) for k, v in res.items()}

# ------------------------------------------------------------------ P4: the cells
cellspec = json.load(open(CELLFILE)); RUNGS = cellspec["rungs"]
pos0, neg0, train0 = pos, neg, train_probs
capkey = lambda i: H4("p4prog|" + prog[i][0])
def capped(lst, K): return lst if K is None else sorted(lst, key=capkey)[:K]
ID_ALL = sorted(u for u in byp if role[u] == "train" and any(heldprog[i] and prog[i][2] == "p" for i in byp[u]) and any(heldprog[i] and prog[i][2] != "p" for i in byp[u]))
ID_P = {u: [i for i in byp[u] if heldprog[i] and prog[i][2] == "p"] for u in ID_ALL}; ID_F = {u: [i for i in byp[u] if heldprog[i] and prog[i][2] != "p"] for u in ID_ALL}
log("cells", len(cellspec["cells"]), "problems with withheld passing and failing programs", len(ID_ALL))
def build(cell):
    probs = [u for u in RUNGS[cell["rung"]] if u in pos0]
    P = {u: capped(pos0[u], cell["kpos"]) for u in probs}; Nn = {u: capped(neg0[u], cell["cneg"]) for u in probs}
    if not SMOKE:
        got = (len(probs), sum(len(P[u]) for u in probs), sum(len(Nn[u]) for u in probs)); want = (cell["problems"], cell["pairs_pos"], cell["pairs_neg"])
        assert got == want, (cell["id"], got, want)
    return probs, P, Nn
def evaluate_id(scorer, probs_in):
    """pairwise accuracy of the withheld passing programs of a problem above its withheld failing programs (ties one half), for every problem of ID_ALL; the problems of the cell are marked"""
    acc = np.full(len(ID_ALL), np.nan); ins = np.array([u in probs_in for u in ID_ALL])
    for k, u in enumerate(ID_ALL):
        ids = ID_P[u] + ID_F[u]; s = scorer.pair(torch.full((len(ids),), qix[u], device=dev), torch.tensor(ids, device=dev)); a_, b_ = s[:len(ID_P[u])], s[len(ID_P[u]):]
        d = a_.unsqueeze(1) - b_.unsqueeze(0); acc[k] = float(((d > 0).float() + 0.5 * (d == 0).float()).mean())
    return acc, ins
SPEC_ARM = ARMSPEC["minus_variants"]
def train_cell(cell, seed, mode):
    global train_probs, pos, neg, anyp
    probs, P, Nn = build(cell); train_probs = probs; pos = P; neg = Nn; anyp = {u: P[u] + Nn[u] for u in probs}
    if cell.get("endpoint"): mq, sq_, mp, sp_ = mu_q, sd_q, mu_p, sd_p
    else:
        used = torch.tensor(sorted({i for u in probs for i in P[u] + Nn[u]}), device=dev); mp = F[used].float().mean(0); sp_ = F[used].float().std(0) + 1e-6
        tq = torch.tensor([qix[u] for u in probs], device=dev); mq = Qm[tq].float().mean(0); sq_ = Qm[tq].float().std(0) + 1e-6
    torch.manual_seed(seed); rng_b = random.Random(seed * 1000 + 7); rng_s = random.Random(seed * 1000 + 11)
    hq, hp = Head(mq, sq_).to(dev), Head(mp, sp_).to(dev); logt = nn.Parameter(torch.tensor(math.log(0.07), device=dev))
    opt = torch.optim.AdamW(list(hq.parameters()) + list(hp.parameters()) + [logt], lr=LR, weight_decay=WD)
    nb0 = len(make_batches(train_probs, random.Random(0)))
    total = TOTAL_STEPS if mode == "steps" else EP * nb0; eval_at = EVAL_AT if mode == "steps" else 3 * nb0
    t0 = time.time(); step = 0; done = False
    while not done:
        hq.train(); hp.train(); bts = make_batches(train_probs, rng_b)
        if not bts: raise RuntimeError("no batch for cell " + cell["id"])
        for bt in bts:
            cand, cprob, cpos = [], [], []
            for j, u in enumerate(bt):
                Pl, Nl = sample_problem(SPEC_ARM, u, rng_s); cand += Pl + Nl; cprob += [j] * (len(Pl) + len(Nl)); cpos += [True] * len(Pl) + [False] * len(Nl)
            cand = torch.tensor(cand, device=dev); cprob = torch.tensor(cprob, device=dev); cpos = torch.tensor(cpos, device=dev); Bn = len(bt)
            hid = torch.zeros(Bn, Bn, dtype=torch.bool, device=dev)
            for i, u in enumerate(bt):
                for j, v in enumerate(bt):
                    if i != j and v in hidden[u]: hid[i, j] = True
            qf = Qm[torch.tensor([qix[u] for u in bt], device=dev)]; af = F[cand]
            own = cprob.unsqueeze(0) == torch.arange(Bn, device=dev).unsqueeze(1); masked = hid[:, cprob]
            tau = logt.exp().clamp(min=0.01)
            S = hq(qf) @ hp(af).T / tau; Sm = S.masked_fill(masked, -1e9); posm = own & cpos.unsqueeze(0)
            l_pa = -(torch.logsumexp(S.masked_fill(~posm, -1e9), 1) - torch.logsumexp(Sm, 1)).mean()
            anchors = torch.nonzero(cpos).squeeze(1); Sa = S[:, anchors].T.masked_fill(hid[cprob[anchors]], -1e9)
            loss = 0.5 * (l_pa + Fn.cross_entropy(Sa, cprob[anchors]))
            lr = LR * min(1.0, (step + 1) / (0.05 * total)) * 0.5 * (1 + math.cos(math.pi * step / total))
            for g in opt.param_groups: g["lr"] = lr
            opt.zero_grad(); loss.backward(); opt.step(); step += 1
            if step == eval_at: done = True; break
    t_train = time.time() - t0; hq.eval(); hp.eval(); t1 = time.time()
    with torch.no_grad():
        sc = make_scorer("infonce", {"hq": hq, "hp": hp}, SPEC_ARM, [logt], None)
        res, ref = evaluate_heldout(sc, False, seed)
        d0 = spec_diff(sc, False, seed).astype(np.float32) if SPECD else np.zeros(0, np.float32)
        idacc, ins = evaluate_id(sc, set(probs))
    t_eval = time.time() - t1
    tag = "%s_s%d_%s" % (cell["id"], seed, mode)
    np.savez_compressed("%s/cell_%s.npz" % (out, tag), **{k: v for k, v in res.items() if k not in ("l4_scan", "l4_lib", "p2a_r1", "p2a_r10", "a2p_r1", "a2p_r10")}, **ref, spec_diff=d0, id_acc=idacc, id_in_cell=ins)
    json.dump({"cell": cell["id"], "seed": seed, "mode": mode, "steps": step, "total_steps": total, "batches_per_epoch": nb0, "t_train_s": round(t_train, 2), "t_eval_s": round(t_eval, 2), "tau": float(logt.exp()), "n_params": nparams(hq, hp),
               "summary": summarise({k: v for k, v in res.items() if k in ("l3", "l3_unmatched", "calls", "solved1")}), "id_in_cell_mean": float(np.nanmean(idacc[ins])) if ins.any() else None, "id_not_in_cell_mean": float(np.nanmean(idacc[~ins])) if (~ins).any() else None},
              open("%s/cell_%s.json" % (out, tag), "w"), indent=1)
    print("DONE", tag, "steps", step, "train %.0f s eval %.0f s" % (t_train, t_eval), "l3 %.4f" % float(np.nanmean(res["l3"])), flush=True)
json.dump(held_probs, open(out + "/held_problems.json", "w"))
jobs = [(c, s, m) for c in cellspec["cells"] if not os.environ.get("CELLS_ONLY") or c["id"] in os.environ["CELLS_ONLY"].split(",") for s in SEEDS for m in c["modes"]]
def est(j): c, s, m = j; return EVAL_AT if m == "steps" else 3 * math.ceil(c["problems"] / 128)
jobs.sort(key=lambda j: -est(j)); mine = jobs[WI::WN]; failed = []
log("jobs", len(jobs), "mine", len(mine))
import traceback
for c, s, m in mine:
    if os.path.exists("%s/cell_%s_s%d_%s.json" % (out, c["id"], s, m)): continue
    try: train_cell(c, s, m)
    except Exception: traceback.print_exc(); failed.append((c["id"], s, m)); torch.cuda.empty_cache()
json.dump(failed, open("%s/failed_w%d.json" % (out, WI), "w")); log("finished; failed:", failed)

if WI == 0 and not os.path.exists(out + "/cell_frozen_s0_steps.json"):
    with torch.no_grad():
        sc = frozen_scorer(); res, ref = evaluate_heldout(sc, False, 0); d0 = spec_diff(sc, False, 0).astype(np.float32) if SPECD else np.zeros(0, np.float32)
    np.savez_compressed(out + "/cell_frozen_s0_steps.npz", **{k: v for k, v in res.items() if k in ("l3", "calls", "solved1")}, **ref, spec_diff=d0)
    json.dump({"cell": "frozen", "summary": summarise({k: v for k, v in res.items() if k in ("l3", "calls", "solved1")})}, open(out + "/cell_frozen_s0_steps.json", "w"), indent=1); log("frozen features scored")
