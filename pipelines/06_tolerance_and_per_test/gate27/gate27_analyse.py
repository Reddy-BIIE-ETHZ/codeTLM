#!/usr/bin/env python3
"""Gate 27 of package P6 (CPU, Mac): level 2b analysis. Definitions: docs/packages/P6_offtarget/DEFINITIONS_LEVEL2B.md.
Reads results/gate27/out_scores.npz (held-out single-token variants with head logits), results/gate27/labels.npz and testmeta.json (training side); writes results/gate27/gate27_tables.md and gate27_summary.json."""
import hashlib, json, collections
import numpy as np
from scipy.stats import rankdata
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import GroupKFold
H4 = lambda x: int(hashlib.blake2b(x.encode(), digest_size=4).hexdigest(), 16)
S = np.load("results/gate27/out_scores.npz"); Lt = np.load("results/gate27/labels.npz"); tm = json.load(open("results/gate27/testmeta.json"))
def struct_feats(u, n):
    m = tm[u]; return np.array([[i / max(n - 1, 1), np.log1p(m[i][0]), np.log1p(m[i][1]), m[i][2] == 0, m[i][2] == 1, m[i][2] == 2] for i in range(n)], float)
def history_rates(pid, keys, lab, nt, sel):
    """per pid, the failure rate of each test over the variants of the history half (parity 0 of blake2b-4 of key|p6hist) among the rows `sel`"""
    cnt = {}; 
    for i in np.nonzero(sel)[0]:
        if H4(keys[i] + "|p6hist") % 2 != 0: continue
        n = nt[i]; c = cnt.setdefault(pid[i], [np.zeros(60), np.zeros(60)]); c[0][:n] += lab[i][:n] == 1; c[1][:n] += 1
    return cnt
def build(keys, pid, uid, lab, nt, sel_rows, hist_sel):
    """eval rows: partial variants of the evaluation half among sel_rows; returns per-row arrays of pair features"""
    cnt = history_rates(pid, keys, lab, nt, hist_sel); out = []
    for i in sel_rows:
        if H4(keys[i] + "|p6hist") % 2 != 1: continue
        n = nt[i]; y = lab[i][:n] == 1
        if y.all() or (~y).all(): continue
        c = cnt.get(pid[i]); rate = (c[0][:n] + 0.5) / (c[1][:n] + 1) if c is not None else np.full(n, 0.5)
        out.append((i, y, np.log(rate / (1 - rate)), struct_feats(uid[i], n)))
    return out
# training side: structure model, then practice model
role_t = Lt["role"]; keys_t, pid_t, uid_t, lab_t, nt_t = Lt["key"], Lt["pid"], Lt["uid"], Lt["labels"], Lt["ntest"].astype(int)
part_t = np.nonzero((~role_t) & (lab_t == 0).any(1) & (lab_t == 1).any(1))[0]; rng = np.random.default_rng(0)
Xs = []; ys = []
for i in rng.choice(part_t, min(len(part_t), 20000), replace=False):
    n = nt_t[i]; Xs.append(struct_feats(uid_t[i], n)); ys.append(lab_t[i][:n] == 1)
Xs = np.concatenate(Xs); ys = np.concatenate(ys); scs = StandardScaler().fit(Xs); lrs = LogisticRegression(max_iter=1000).fit(scs.transform(Xs), ys.astype(int)); print("structure model fitted on", len(ys), "pairs", flush=True)
struct_score = lambda F: lrs.decision_function(scs.transform(F))
def centre(v): return v - v.mean()
tr_rows = build(keys_t, pid_t, uid_t, lab_t, nt_t, part_t, ~role_t)
Xp = np.concatenate([np.stack([centre(h), centre(struct_score(F))], 1) for _, y, h, F in tr_rows]); yp = np.concatenate([y for _, y, _, _ in tr_rows]).astype(int)
scp = StandardScaler().fit(Xp); lrp = LogisticRegression(max_iter=1000).fit(scp.transform(Xp), yp); print("practice model fitted on", len(yp), "pairs from", len(tr_rows), "training variants", flush=True)
# held-out
keys, pid, uid, lab, nt, clus = S["key"], S["pid"], S["uid"], S["labels"], S["ntest"].astype(int), S["cluster"]
allh = np.ones(len(keys), bool); part_h = np.nonzero((lab == 0).any(1) & (lab == 1).any(1))[0]; ev = build(keys, pid, uid, lab, nt, part_h, allh)
print("held-out evaluation variants", len(ev), "problems", len({uid[i] for i, *_ in ev}), flush=True)
rows = np.array([i for i, *_ in ev]); Y = [y for _, y, _, _ in ev]; Hh = [centre(h) for _, _, h, _ in ev]; Sc = [centre(struct_score(F)) for _, _, _, F in ev]
HR = {"hist_raw": [h for _, _, h, _ in ev]}
head = {sd: [S["logits_s%d" % sd][i][:nt[i]].astype(float) for i in rows] for sd in (0, 1, 2)}; ctrl = [S["ctrl_s0"][i][:nt[i]].astype(float) for i in rows]
sel = collections.OrderedDict(); jit = np.random.default_rng(5)
sel["Random order"] = [jit.random(len(y)) for y in Y]
sel["Structure (position and size of the test)"] = Sc; sel["History (failure rate of the test on the same parent)"] = Hh
sel["Practice (history and structure, fitted on training parents)"] = [scp.transform(np.stack([h, s], 1)) @ lrp.coef_[0] for h, s in zip(Hh, Sc)]
for sd in (0, 1, 2): sel["Head, seed %d" % sd] = head[sd]
sel["Control: head with the tests of another problem"] = ctrl
# cross-validated rows on held-out evaluation variants, grouped by cluster, features centred within the variant
cl_ev = clus[rows]; idx_pairs = np.concatenate([np.full(len(y), j) for j, y in enumerate(Y)]); Yc = np.concatenate(Y).astype(int)
Xc = {"h": np.concatenate(Hh), "s": np.concatenate(Sc), "d": np.concatenate([centre(x) for x in head[0]])}
cvp = np.zeros(len(Yc)); cvh = np.zeros(len(Yc)); grp = cl_ev[idx_pairs]
for a, b in GroupKFold(5).split(Yc, Yc, grp):
    for cols, outv in ((["h", "s"], cvp), (["h", "s", "d"], cvh)):
        XX = np.stack([Xc[c] for c in cols], 1); sc2 = StandardScaler().fit(XX[a]); lr2 = LogisticRegression(max_iter=1000).fit(sc2.transform(XX[a]), Yc[a]); outv[b] = lr2.decision_function(sc2.transform(XX[b]))
offs = np.cumsum([0] + [len(y) for y in Y]); sel["Practice, cross-validated on held-out parents"] = [cvp[offs[j]:offs[j + 1]] for j in range(len(Y))]; sel["Practice with the head, cross-validated"] = [cvh[offs[j]:offs[j + 1]] for j in range(len(Y))]
GRID = np.linspace(0.05, 1.0, 20); prob = np.array([uid[i] for i in rows]); pu, pinv = np.unique(prob, return_inverse=True)
def metrics(scores):
    cur = np.zeros((len(Y), 20)); auc = np.zeros(len(Y)); cr = np.zeros((len(Y), 3)); r2 = np.random.default_rng(11)
    for j, (sc_, y) in enumerate(zip(scores, Y)):
        n = len(y); o = np.lexsort((r2.random(n), -np.asarray(sc_, float))); yy = y[o]; cum = np.cumsum(yy) / yy.sum()
        cur[j] = [cum[max(int(np.ceil(f * n)) - 1, 0)] for f in GRID]; r = rankdata(sc_); n1 = y.sum(); auc[j] = (r[y].sum() - n1 * (n1 + 1) / 2) / (n1 * (n - n1)); cr[j] = [yy[:k].any() for k in (1, 3, 5)]
    return cur, auc, cr
def cboot(M, nb=1000):
    """M: (variants, features) -> mean over variants of each problem, ratio estimator, bootstrap over problems"""
    sums = np.zeros((len(pu), M.shape[1])); np.add.at(sums, pinv, M); cnt = np.bincount(pinv, minlength=len(pu)).astype(float)
    idx = np.random.default_rng(0).integers(0, len(pu), (nb, len(pu))); b = sums[idx].sum(1) / cnt[idx].sum(1)[:, None]; return M.mean(0), np.percentile(b, 2.5, axis=0), np.percentile(b, 97.5, axis=0), b
out = ["# Gate 27 tables (generated by gate27_analyse.py)\n", "Held-out evaluation variants (partial, evaluation half): %d, from %d problems. Validation log of the kept epochs (seed, epoch, validation AUC): %s.\n" % (len(Y), len(pu), S["val_log"].tolist())]
R = {}; summ = {}
out.append("| Selector | AUC | Selection rate at 0.95 test recall | Change recall at 1 test | at 3 tests | at 5 tests |\n|---|---|---|---|---|---|")
for nm, sc_ in sel.items():
    cur, auc, cr = metrics(sc_); R[nm] = (cur, auc, cr); M = np.concatenate([cur, auc[:, None], cr], 1); mean, lo, hi, bs = cboot(M)
    srs = np.array([np.interp(0.95, c, GRID) for c in bs[:, :20]]); sr = float(np.interp(0.95, mean[:20], GRID))
    out.append("| %s | %.3f (%.3f to %.3f) | %.2f (%.2f to %.2f) | %.3f | %.3f | %.3f |" % (nm, mean[20], lo[20], hi[20], sr, np.percentile(srs, 2.5), np.percentile(srs, 97.5), mean[21], mean[22], mean[23])); summ[nm] = {"auc": float(mean[20]), "sel95": sr, "cr1": float(mean[21]), "cr3": float(mean[22]), "cr5": float(mean[23])}
def pdiff(a, b, label):
    d = np.concatenate([R[a][0] - R[b][0], (R[a][1] - R[b][1])[:, None], R[a][2] - R[b][2]], 1); mean, lo, hi, bs = cboot(d)
    return "%s: AUC %+.4f (%+.4f to %+.4f); change recall at 1, 3, 5 tests %+.3f, %+.3f, %+.3f" % (label, mean[20], lo[20], hi[20], mean[21], mean[22], mean[23])
out.append("\nPaired differences, held-out problems resampled: " + "; ".join([pdiff("Practice with the head, cross-validated", "Practice, cross-validated on held-out parents", "practice with the head minus practice"), pdiff("Head, seed 0", "History (failure rate of the test on the same parent)", "head (seed 0) minus history"), pdiff("Head, seed 0", "Control: head with the tests of another problem", "head with the true tests minus with the tests of another problem")]) + ".\n")
open("results/gate27/gate27_tables.md", "w").write("\n".join(out)); json.dump(summ, open("results/gate27/gate27_summary.json", "w"), indent=1); print("\n".join(out))
