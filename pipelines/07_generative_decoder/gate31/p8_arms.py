#!/usr/bin/env python3
"""P8 (gate 31) copy of gate13_arms.py for the recursive loop: split v3 (SPLIT env: role eval is the frozen set E, treated as held-out), extra programs and variants of later rounds (EXTRA_PROGS and EXTRA_VARIANTS env: directories in the formats of gate 2 and gate 11). Only the full arm is used. Original description follows.

Gate 13 of package P3: the arms of the component ablation, trained on frozen Qwen2.5-Coder-7B features (layer 18, mean pooling) and evaluated on the held-out problems of split v2.

Every arm is trained on the same problems, in the same batches (a batch holds problems from distinct clusters; the batch partition depends on the seed only), for the same number of optimiser steps
(a cosine schedule over EP epochs with 5% warm-up, learning rate 5e-4, AdamW with weight decay 0.01), and evaluated after the epochs of EVAL_EPOCHS (3 is the primary epoch of P2; 5 and 10 are the sensitivity curve).
Arms (definitions in P3_PACKAGE.md and in the pilot README `fig4_ablation/README.md`): full, minus5_pointwise_pair, minus6_no_competitors, minus7_one_direction, minus8_fixed_temperature, minus9_no_basin,
minus10_no_verifier, minus11_uncertified_pool, minus_variants, clip_like, clm_like, ebt_like, jepa_like, program_only, and the references that are not trained: ref_frozen (cosine of the frozen features), ref_ar_cond, ref_ar_llr.
    python3 gate13_arms.py OUT_DIR ARMS_COMMA_SEPARATED [SEEDS_COMMA_SEPARATED]
Environment: EP (10), EVAL_EPOCHS ("3,5,10"), LAYER (18), VARIANTS (gate 11 directory), VFEATS (gate 11 features), AR (gate 12 scores), SMOKE (1: few problems, one epoch), NOVAR (1: no variants).
Gate 13b (specification test): SPEC (directory of gate 12b with pairs.jsonl and scores/) adds, for every arm, seed and epoch, the score difference score(A, p) - score(B, p) for every pair of the specification test
(program p of the held-out problem A against a neighbouring problem B that p fails), with the statement of A and, as the shuffled control, the statement of another held-out problem in place of A;
SAVE_HEADS=1 saves the heads of every arm, seed and epoch evaluated.
"""
import collections, glob, hashlib, json, math, os, random, sys, time
import numpy as np
import torch, torch.nn as nn, torch.nn.functional as Fn

C = "/path/to/codetlm_root"
out = sys.argv[1]; ARMS = sys.argv[2].split(","); SEEDS = [int(x) for x in (sys.argv[3] if len(sys.argv) > 3 else "0,1,2").split(",")]
EP = int(os.environ.get("EP", "10")); EVE = [int(x) for x in os.environ.get("EVAL_EPOCHS", "3,5,10").split(",")]
LAYER = int(os.environ.get("LAYER", "18")); VAR = os.environ.get("VARIANTS", C + "/gate11/variants"); VFE = os.environ.get("VFEATS", C + "/gate11/feats_variants"); ARD = os.environ.get("AR", C + "/gate12/scores")
L4KIND = os.environ.get("L4KIND")      # gate 13c: json file {variant key: token kind} for the single-token variants of held-out parents; adds the statistic l4_scan_kind (level 4 matched by token kind)
SMOKE = os.environ.get("SMOKE") == "1"; NOVAR = os.environ.get("NOVAR") == "1"; SPECD = os.environ.get("SPEC"); SAVE_HEADS = os.environ.get("SAVE_HEADS") == "1"
if SMOKE: EP, EVE = 1, [1]
os.makedirs(out, exist_ok=True)
LAYERS = [10, 14, 18, 22]
D, HID, DOUT = 3584, 768, 512
B, M4, NEG, NV, MV, LR, WD = 128, 4, 16, 16, 4, 5e-4, 0.01
# P8 titration of the variants of the arm (all four default to the setting of the earlier rounds): MVAR positive variants and NVAR failing variants drawn per problem per step; VKIND keeps one kind of variant (scan = S1, single token; lib = S2, several edits); VRATIO caps the variants of each problem, passing and failing separately, at VRATIO times its number of training positive programs (0 = no cap)
MV = int(os.environ.get("MVAR", MV)); NV = int(os.environ.get("NVAR", NV)); VKIND = os.environ.get("VKIND", ""); VRATIO = float(os.environ.get("VRATIO", "0"))
HARD_FROM = int(os.environ.get("HARD_FROM", "1"))      # staged training: the negatives of the problem itself (failing programs and failing variants) are used from this epoch on (1 = from the start, 999 = never); before it only the other problems of the batch serve as negatives
POOL_N, REPEATS, NDRAW, NCALL = int(os.environ.get("POOL_N", "512")), 5, 200, 8
if SMOKE: POOL_N, NDRAW = 32, 20
H4 = lambda s: int(hashlib.blake2b(s.encode(), digest_size=4).hexdigest(), 16)
dev = "cuda"; t0 = time.time()
def log(*a): print("%.0f s" % (time.time() - t0), *a, flush=True)

# ------------------------------------------------------------------ data
SPLIT = os.environ.get("SPLIT")
if SPLIT:
    split = json.load(open(SPLIT)); role = {u: ("heldout" if s["role"] == "eval" else "train") for u, s in split.items()}; cluster = {u: s["cluster"] for u, s in split.items()}
else:
    split = json.load(open(C + "/gate6/out_v2/split_v2.json")); role = {u: s["role"] for u, s in split.items()}; cluster = {u: s["cluster"] for u, s in split.items()}
prog = []                                   # (key, uid, kind p/w/o, lineage, temperature)
ps = collections.Counter()
for fn in sorted(glob.glob(C + "/gate2/verdicts/verdicts_*.jsonl")):
    for line in open(fn):
        r = json.loads(line); v = r["v"]
        k = "p" if set(v) == {"p"} else ("w" if ("r" not in v and "t" not in v and "w" in v) else "o")
        prog.append(("%s|%s|%d" % (r["uid"], r["lineage"], r["draw"]), r["uid"], k, r["lineage"], 0.6 if r["draw"] < 8 else 1.0)); ps[r["uid"]] += k == "p"
# extra programs of the rounds of the recursive loop (EXTRA_PROGS: FEATDIR:VERDICTDIR pairs; features of gate 8 format with layer 18 only; verdict strings of the training assay)
extra_feat = {}
for fd_, vd_ in [x.split(":") for x in os.environ.get("EXTRA_PROGS", "").split(",") if x]:
    n_before = len(prog)
    for fn in sorted(glob.glob(vd_ + "/verdicts_*.jsonl")):
        for line in open(fn):
            r = json.loads(line); v = r["v"]
            if r["uid"] not in role: continue
            k = "p" if set(v) == {"p"} else ("w" if ("r" not in v and "t" not in v and "w" in v) else "o")
            key = "%s|%s|%d" % (r["uid"], r["lineage"], r["draw"])
            prog.append((key, r["uid"], k, r["lineage"], 0.6 if (r["draw"] % 100) < 4 else 1.0)); ps[r["uid"]] += k == "p"; extra_feat[key] = fd_
    print("extra programs", fd_, len(prog) - n_before, flush=True)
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
prow, parr = load_feats({p[0] for p in prog if p[0] not in extra_feat}, C + "/gate8/feats_programs", SEL8)
for fd_ in sorted(set(extra_feat.values())):
    r_, a_ = load_feats({k for k, d in extra_feat.items() if d == fd_}, fd_, ([0], [0]))
    off_ = len(parr); parr = parr + a_
    for k, (ai, j) in r_.items(): prow[k] = (ai + off_, j)
qrow, qarr = load_feats(set(role), C + "/gate8/feats_problems", SEL8)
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
    for vd_, vf_ in [x.split(":") for x in os.environ.get("EXTRA_VARIANTS", "").split(",") if x]:        # scan variants of the loop (meta file and features of gate 11 format)
        vm += [json.loads(l) for l in open(vd_ + "/variants_meta.jsonl")]
    if VKIND: vm = [m for m in vm if m["kind"] == VKIND]
    vrow, varr = load_feats({m["key"] for m in vm}, VFE, ([0], [0]))
    for vd_, vf_ in [x.split(":") for x in os.environ.get("EXTRA_VARIANTS", "").split(",") if x]:
        r_, a_ = load_feats({m["key"] for m in vm}, vf_, ([0], [0])); off_ = len(varr); varr = varr + a_
        for k, (ai, j) in r_.items(): vrow[k] = (ai + off_, j)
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
    if role.get(m["uid"]) == "train": by_parent[m["pid"]].append(Np + j)
for pid, ids in by_parent.items():
    flags = [vmeta[i - Np]["pass"] for i in ids]; shuf_rng.shuffle(flags)       # verdicts shuffled within the parent (arm minus10)
    for i, fs in zip(ids, flags):
        u = vmeta[i - Np]["uid"]
        if u not in pos: continue
        (vpos if vmeta[i - Np]["pass"] else vneg)[u].append(i); vany[u].append(i); (vpos_s if fs else vneg_s)[u].append(i)
if VRATIO > 0:      # per-problem cap on the variants; the variants kept are the first by a hash of their key, so the choice does not depend on the seed
    for u in list(vany):
        cap_ = max(1, math.ceil(VRATIO * len(pos[u])))
        for d_ in (vpos, vneg, vpos_s, vneg_s): d_[u] = sorted(d_[u], key=lambda i: H4("vcap|" + vmeta[i - Np]["key"]))[:cap_]
        vany[u] = vpos[u] + vneg[u]
log("variants kept: passing", sum(len(v) for v in vpos.values()), "failing", sum(len(v) for v in vneg.values()), "positive programs", sum(len(v) for v in pos.values()), "settings MV", MV, "NV", NV, "kind", VKIND or "all", "ratio", VRATIO)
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

def sample_problem(spec, u, rng, hard=True):
    """Positives and negatives (indices into F) of one problem for one step of one arm."""
    if spec["ps"] == "ver": P = rng.sample(pos[u], min(spec["M"], len(pos[u])))
    else: P = rng.sample(anyp[u], min(spec["M"], len(anyp[u])))
    PV = []
    if spec["mv"]:
        src = vpos_s[u] if spec.get("shufv") else vpos[u]
        PV = rng.sample(src, min(spec["mv"], len(src)))
    Ps = set(P)
    N = []
    if not hard: return P + PV, []        # stage 1 of the staged arms: no negative of the problem itself, the candidates of the other problems of the batch are the negatives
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
                Pl, Nl = sample_problem(spec, u, rng_s, ep >= HARD_FROM); cand += Pl + Nl; cprob += [j] * (len(Pl) + len(Nl)); cpos += [True] * len(Pl) + [False] * len(Nl)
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
    if role.get(m["uid"]) == "heldout" and m["uid"] in hix:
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
    if not shuffle:                                                     # retrieval diagnostic, 512-pools, 5 repeats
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
def evaluator(arm, seed, epoch, scorer, info):
    res, ref = evaluate_heldout(scorer, False, seed); rs, _ = evaluate_heldout(scorer, True, seed)
    spec_extra = {}; spec_sum = {}
    if SPECD:
        d0 = spec_diff(scorer, False, seed); d1 = spec_diff(scorer, True, seed); spec_extra = {"spec_diff": d0.astype(np.float32), "shuf_spec_diff": d1.astype(np.float32)}
        spec_sum = {"spec_failall": spec_summary(d0, 0), "spec_partial": spec_summary(d0, 1), "spec_failall_shuffled": spec_summary(d1, 0), "spec_partial_shuffled": spec_summary(d1, 1)}
    r = {"arm": arm, "seed": seed, "epoch": epoch, **info, **spec_sum, "summary": summarise(res), "summary_shuffled": {k: v for k, v in summarise(rs).items() if k in ("l3", "l3_unmatched", "calls", "solved1", "l4_scan", "l4_lib")}, "reference": summarise(ref)}
    np.savez_compressed("%s/perproblem_%s_s%d_e%d.npz" % (out, arm, seed, epoch), **res, **{"shuf_" + k: v for k, v in rs.items() if k in ("l3", "l3_unmatched", "calls", "solved1", "l4_scan", "l4_lib")}, **ref, **spec_extra)
    json.dump(r, open("%s/result_%s_s%d_e%d.json" % (out, arm, seed, epoch), "w"), indent=1)
    s = r["summary"]; print("RESULT", arm, "seed", seed, "epoch", epoch, {k: (round(v, 4) if v is not None else None) for k, v in s.items()}, "shuffled l3", r["summary_shuffled"]["l3"], "spec", spec_sum, flush=True)
json.dump(held_probs, open(out + "/held_problems.json", "w"))
import traceback
failed = []
for arm in ARMS:
    if arm in ("ref_frozen", "ref_ar_cond", "ref_ar_llr", "ref_ar_pertoken"):
        try:
            sc = frozen_scorer() if arm == "ref_frozen" else ar_scorer({"ref_ar_cond": "cond", "ref_ar_llr": "llr", "ref_ar_pertoken": "pertoken"}[arm])
            with torch.no_grad(): evaluator(arm, 0, 0, sc, {"n_params": 0, "steps": 0})
        except Exception: traceback.print_exc(); failed.append((arm, 0))
    else:
        for sd in SEEDS:
            try: train_arm(arm, sd, evaluator)
            except Exception: traceback.print_exc(); failed.append((arm, sd)); torch.cuda.empty_cache()
json.dump(failed, open(out + "/failed.json", "w"))
log("finished; failed:", failed)
