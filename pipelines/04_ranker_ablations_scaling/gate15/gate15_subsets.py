#!/usr/bin/env python3
"""Gate 15 of package P4: the nested subsets of every rung, their counts and the measures of diversity of every cell. Written and hashed before any head is trained.

Rules (P4_PACKAGE.md, decisions 1, 4, 5 and 6):
  trainable problems   training problems of split v2 that have at least one passing program outside the 10% of programs that gate 10 withholds (blake2b of `holdprog|` and the key, modulo 10 equal to 0)
  order of the problems  whole clusters in the order of blake2b-8 of SEED|cluster; the rung of N problems is the shortest prefix of that order that holds at least N trainable problems, so rungs are nested and clusters are whole.
                         SEED is the first of p4-0, p4-1, ... for which every rung (250, 500, 1000, 2000, 4000) has a realised size within 20% of its target (a rule fixed before any head is trained)
  programs per problem   the passing programs and the failing programs of a problem outside the withheld 10%, each in the order of blake2b-4 of `p4prog|` and the program key; a cap of K keeps the first K
  cells                  A by B: 6 rungs of problems by caps of 1, 2, 4, 8, 16 passing programs (all failing programs); C: the full set of problems and passing programs with caps of 1, 2, 4, 8, 16 failing programs; the endpoint (all)
  diversity              problems, clusters, effective number of clusters (exp of the entropy of the problems over clusters), realised pairs, clonotypes among the selected passing programs at token 3-gram Jaccard 0.5, 0.7, 0.8 (greedy leaders, as gate 3)
    python3 gate15_subsets.py A1_BUNDLE_DIR OUT_DIR"""
import collections, csv, gzip, hashlib, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "gate3"))
from gate3 import shingles, leaders
B, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
H4 = lambda s: int(hashlib.blake2b(s.encode(), digest_size=4).hexdigest(), 16)
H8 = lambda s: int(hashlib.blake2b(s.encode(), digest_size=8).hexdigest(), 16)
TARGETS = [250, 500, 1000, 2000, 4000]; KS = [1, 2, 4, 8, 16]; CS = [1, 2, 4, 8, 16]; TH = (0.5, 0.7, 0.8)
split = json.load(open(B + "/split/split_v2.json")); role = {u: s["role"] for u, s in split.items()}; cluster = {u: s["cluster"] for u, s in split.items()}
pos, neg = collections.defaultdict(list), collections.defaultdict(list)
for r in csv.DictReader(gzip.open(B + "/tables/programs.csv.gz", "rt")):
    u = r["uid"]
    if role.get(u) != "train": continue
    key = "%s|%s|%d" % (u, r["lineage"], int(r["draw"]))
    if H4("holdprog|" + key) % 10 == 0: continue
    (pos if set(r["verdict"]) == {"p"} else neg)[u].append(key)
for d in (pos, neg):
    for u in d: d[u].sort(key=lambda k: H4("p4prog|" + k))
trainable = sorted(u for u in pos if pos[u])
print("trainable problems", len(trainable), "positives", sum(len(pos[u]) for u in trainable), "negatives", sum(len(neg[u]) for u in trainable), flush=True)
bycl = collections.defaultdict(list)
for u in trainable: bycl[cluster[u]].append(u)
def order(seed): return sorted(bycl, key=lambda c: H8("%s|%s" % (seed, c)))
def rungs(seed):
    out = {}; cl = order(seed); cum = 0; k = 0
    for N in TARGETS:
        while cum < N and k < len(cl): cum += len(bycl[cl[k]]); k += 1
        out[N] = (k, cum)
    return cl, out
chosen = None
for i in range(200):
    seed = "p4-%d" % i; cl, rg = rungs(seed)
    if all(0.8 * N <= rg[N][1] <= 1.2 * N for N in TARGETS): chosen = (seed, cl, rg); break
assert chosen, "no seed within 20% in the first 200"
seed, cl, rg = chosen; print("seed", seed, "realised sizes", {N: rg[N][1] for N in TARGETS}, flush=True)
rung_problems = {}
for N in TARGETS: rung_problems[str(N)] = sorted(u for c in cl[:rg[N][0]] for u in bycl[c])
rung_problems["all"] = trainable
# clonotypes among the selected passing programs, per problem and per K, at the three thresholds
need = {k for u in trainable for k in pos[u][:16]} | {k for u in trainable for k in pos[u]}
code = {}
for l in gzip.open(B + "/tables/passing_programs.jsonl.gz", "rt"):
    r = json.loads(l); k = "%s|%s|%d" % (r["uid"], r["lineage"], r["draw"])
    if k in need: code[k] = shingles(r["code"])
print("passing programs with code", len(code), flush=True)
clono = {}      # (u, K or 'all') -> [n at 0.5, 0.7, 0.8]
for j, u in enumerate(trainable):
    for K in KS + ["all"]:
        ks = pos[u][:K] if K != "all" else pos[u]
        items = [(i, code[k]) for i, k in enumerate(ks)]
        clono[(u, K)] = [len(leaders(items, t)) for t in TH]
    if j % 1000 == 0: print("clonotypes", j, flush=True)
def measures(probs, K, C):
    cls = collections.Counter(cluster[u] for u in probs); p = np.array(list(cls.values()), float); p /= p.sum()
    kk = "all" if K is None else K
    pp = sum(len(pos[u]) if K is None else min(K, len(pos[u])) for u in probs); nn = sum(len(neg[u]) if C is None else min(C, len(neg[u])) for u in probs)
    cl3 = np.array([clono[(u, kk)] for u in probs]).sum(0)
    return {"problems": len(probs), "clusters": len(cls), "effective_clusters": round(math.exp(-(p * np.log(p)).sum()), 1), "pairs_pos": pp, "pairs_neg": nn, "clonotypes_0.5": int(cl3[0]), "clonotypes_0.7": int(cl3[1]), "clonotypes_0.8": int(cl3[2])}
cells = []
Nname = [str(N) for N in TARGETS] + ["all"]
for n in Nname:
    for K in KS:
        c = {"id": "A%s_K%d" % (n, K), "axis": "AB", "rung": n, "kpos": K, "cneg": None, "modes": ["steps", "epochs"]}; c.update(measures(rung_problems[n], K, None)); cells.append(c)
for C in CS:
    c = {"id": "Call_C%d" % C, "axis": "C", "rung": "all", "kpos": None, "cneg": C, "modes": ["steps"]}; c.update(measures(rung_problems["all"], None, C)); cells.append(c)
c = {"id": "endpoint", "axis": "endpoint", "rung": "all", "kpos": None, "cneg": None, "modes": ["steps"], "endpoint": True}; c.update(measures(rung_problems["all"], None, None)); cells.append(c)
json.dump({"seed": seed, "targets": TARGETS, "realised": {str(N): rg[N][1] for N in TARGETS} | {"all": len(trainable)}, "caps_positive": KS, "caps_negative": CS, "thresholds": TH, "rungs": rung_problems, "cells": cells}, open(OUT + "/cells.json", "w"))
with open(OUT + "/gate15_cells.csv", "w", newline="") as f:
    w = csv.writer(f); cols = ["id", "axis", "rung", "kpos", "cneg", "problems", "clusters", "effective_clusters", "pairs_pos", "pairs_neg", "clonotypes_0.5", "clonotypes_0.7", "clonotypes_0.8"]
    w.writerow(cols)
    for c in cells: w.writerow([c[k] for k in cols])
print("cells", len(cells)); print(open(OUT + "/gate15_cells.csv").read()[:2500])
