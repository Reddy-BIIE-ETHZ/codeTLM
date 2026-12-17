#!/usr/bin/env python3
"""Gate 30 of package P8 (ALPS, login node): the frozen evaluation set E and split v3. Definitions: docs/packages/P8_recursive_sdml/DEFINITIONS_P8.md.
Stratum of a problem by the number of passing programs among its 112 programs of the table (Round 1): easy more than 40, medium 14 to 40, hard 1 to 13, unsolved 0.
E: whole held-out clusters of split v2, taken in the order of blake2b-4 of `p8E|cluster`; a cluster is added if no stratum would exceed 120 problems, until every stratum has at least 100 problems.
Split v3: role `eval` for every problem of E; role `train` for every other problem (the training side of v2 and the held-out clusters outside E). Writes split_v3.json (uid -> role, cluster, v2 role, stratum, n_pass), E.json (the problems by stratum) and a summary.
    python3 gate30_split.py OUT_DIR"""
import collections, glob, hashlib, json, os, sys
C = "/path/to/codetlm_root"; out = sys.argv[1]; os.makedirs(out, exist_ok=True)
H4 = lambda x: int(hashlib.blake2b(x.encode(), digest_size=4).hexdigest(), 16)
split = json.load(open(C + "/gate6/out_v2/split_v2.json")); n = collections.Counter(); p = collections.Counter()
for fn in sorted(glob.glob(C + "/gate2/verdicts/verdicts_*.jsonl")):
    for line in open(fn):
        r = json.loads(line); n[r["uid"]] += 1; p[r["uid"]] += set(r["v"]) == {"p"}
stratum = lambda k: "easy" if k > 40 else "medium" if k >= 14 else "hard" if k >= 1 else "unsolved"
held = collections.defaultdict(list)
for u, s in split.items():
    if s["role"] == "heldout" and u in n: held[str(s["cluster"])].append(u)
order = sorted(held, key=lambda c: H4("p8E|" + c)); cnt = collections.Counter(); E = []; chosen = []
for c in order:
    if all(cnt[s] >= 100 for s in ("easy", "medium", "hard", "unsolved")): break
    add = collections.Counter(stratum(p[u]) for u in held[c])
    if all(cnt[s] + add[s] <= 120 for s in add): E += held[c]; chosen.append(c); cnt.update(add)
print("held-out clusters", len(held), "clusters chosen", len(chosen), "E problems", len(E), "by stratum", dict(cnt), flush=True)
Eset = set(E); v3 = {}
for u, s in split.items():
    if u not in n: continue
    v3[u] = {"role": "eval" if u in Eset else "train", "cluster": str(s["cluster"]), "v2_role": s["role"], "n_pass": p[u], "stratum": stratum(p[u])}
assert all(split[u]["role"] == "heldout" for u in Eset); assert not ({v3[u]["cluster"] for u in Eset} & {v["cluster"] for u, v in v3.items() if v["role"] == "train"})
tc = collections.Counter((v["role"], v["stratum"]) for v in v3.values()); print("roles by stratum", dict(tc), flush=True)
json.dump(v3, open(out + "/split_v3.json", "w")); json.dump({s: sorted(u for u in E if stratum(p[u]) == s) for s in ("easy", "medium", "hard", "unsolved")}, open(out + "/E.json", "w"), indent=1)
json.dump({"clusters_chosen": len(chosen), "E": len(E), "E_by_stratum": dict(cnt), "train_problems": sum(1 for v in v3.values() if v["role"] == "train"), "train_by_stratum": {s: tc[("train", s)] for s in ("easy", "medium", "hard", "unsolved")}}, open(out + "/summary.json", "w"), indent=1)
print(open(out + "/summary.json").read()); os.system("cd %s && sha256sum split_v3.json E.json > HASHES.txt && cat HASHES.txt" % out)
