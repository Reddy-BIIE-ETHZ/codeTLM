"""Shared code of gates 21 and 22 (package P5): loading the pools, the scores and the runs of the sandbox, and the selectors of DEFINITIONS.md."""
import collections, json, math
import numpy as np
SIZES = (8, 16, 32, 64, 112)
class Data:
    def __init__(self, d19, d20):
        self.pools = json.load(open(d19 + "/pools.json")); self.vis = json.load(open(d19 + "/visible.json")); self.decoys = json.load(open(d19 + "/decoys.json"))
        S = np.load(d19 + "/pools_scores.npz", allow_pickle=True); self.S = S; self.n = len(self.pools); self.uids = [p["uid"] for p in self.pools]
        self.correct = S["correct"]; self.meta = json.load(open(d20 + "/meta.json")); self.ngen = self.meta["n_gen_used"]; self.shape = json.load(open(d20 + "/suite_shape.json"))
        runs = {}
        for l in open(d20 + "/runs.jsonl"):
            r = json.loads(l); runs[r["key"]] = (r["v"], r["h"])
        self.runs = runs; n = self.n
        self.visA = np.zeros((n, 112)); self.visB = np.zeros((n, 112)); self.hasB = np.zeros(n, bool); self.clu = [None] * n; self.allerr = np.zeros((n, 112), bool)
        self.dclu = [None] * n
        for i, p in enumerate(self.pools):
            u = p["uid"]; sh = self.shape[u]; na, nb, ng = sh["n_a"], sh["n_b_extra"], min(sh["n_gen"], self.ngen); rb = self.vis[u]["rule_b"]; ra = self.vis[u]["rule_a"]
            posb = [ra.index(t) if t in ra else na + [x for x in rb if x not in ra].index(t) for t in rb]; self.hasB[i] = len(rb) > 0
            keys = []
            for j, k in enumerate(p["keys"]):
                v, h = runs[k]; self.visA[i, j] = float(na > 0 and all(c == "p" for c in v[:na]))
                self.visB[i, j] = float(all(v[q] == "p" for q in posb)) if rb else 0.0
                hv = tuple(h[:na] + h[na + nb:na + nb + ng]); keys.append(hv); self.allerr[i, j] = all(x == "" for x in hv)
            self.clu[i] = keys
            dk = []
            for k in self.decoys[u]:
                v, h = runs["D|%s|%s" % (u, k)]; dk.append((tuple(h[:na] + h[na + nb:na + nb + ng]), v[:na]))
            self.dclu[i] = dk
    def cluster_size(self, i, N, subset=None):
        """Size of the cluster of each of the first N programs of problem i (among the programs of `subset` if given, a boolean mask of length N); all-error clusters get -1."""
        keys = self.clu[i][:N]; c = collections.Counter(k for j, k in enumerate(keys) if subset is None or subset[j])
        out = np.array([c[k] if (subset is None or subset[j]) else 0 for j, k in enumerate(keys)], float); out[self.allerr[i, :N]] = -1
        return out
def rand_first(N, c): return (N + 1) / (c + 1)
def rand_solved(N, c, ks): return np.array([1.0 - math.comb(N - c, k) / math.comb(N, k) if N - c >= k else 1.0 for k in ks])
def first_pos(primary, correct, jitter, secondary=None):
    """Position of the first correct program in the order of `primary` (higher first), ties broken by the shared jitter (draws x N, in [0, 1)); `secondary` (higher first) orders inside primary groups before the jitter.
    Returns the position (1-based) for every draw."""
    N = len(primary); _, g = np.unique(-np.asarray(primary, float), return_inverse=True); key = g.astype(float)[None, :] * 2.0
    if secondary is not None:
        _, s = np.unique(-np.asarray(secondary, float), return_inverse=True); key = key * (N + 1) + s[None, :].astype(float) * 1.0
        key = key + jitter * 0.5
    else: key = key + jitter
    order = np.argsort(key, axis=1, kind="stable"); cs = correct[order]
    return np.argmax(cs, axis=1) + 1
def summarise(first_draws, N, ks):
    """first_draws: (draws,) positions for one problem -> (expected first position, solved@k for k in ks)"""
    return first_draws.mean(), np.array([(first_draws <= k).mean() for k in ks])
def boot_mean(V, rng, nb=1000):
    """V: (problems, features); the mean over problems and its 95% interval over 1,000 resamples of the problems."""
    idx = rng.integers(0, len(V), (nb, len(V))); m = V[idx].mean(1); return V.mean(0), np.percentile(m, 2.5, axis=0), np.percentile(m, 97.5, axis=0)
