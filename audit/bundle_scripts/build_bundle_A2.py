#!/usr/bin/env python3
"""Audit bundle of A2 (packages P2 and P3): the new parts, built on ALPS. The files inherited from the A1 bundle (split, statements, embeddings, tables, models, refs) and the results of gate 13 that are
already in the repository (per-problem files, logs) are added on the Mac by `assemble_bundle_A2.sh`.  The specification is `audit/A2/BUNDLE_MANIFEST.md`.

    python3 build_bundle_A2.py OUT_DIR            (environment SMOKE=1: two files per reader, small samples, no hashing of the large files)

Writes under OUT_DIR:
  features/        problems_layer14_mean.npy, problems_layer18_mean.npy (+ problems_keys.json); programs_sample.{jsonl,npz} (200 programs by hash); heldout_candidates_layer18.npy (+ keys, kinds);
                   spec_programs_layer18.npy (+ keys)
  gate10/          the heads, the pools, the per-problem files, the float32 embeddings of seed 0, final_results.json, programs.json, problems.json
  gate11/          variants_meta.jsonl.gz, summary.json
  variants/        variants_sample_codes.jsonl.gz (all variants of the parents of 100 problems), selection_inputs/ (the gate 5 records, the gate 4b verdicts and the proposals of those parents),
                   heldout_sample_layer18.npy and heldout_sample_meta.jsonl.gz (the variants of 500 held-out parents)
  gate12/ gate12b/ scores.jsonl.gz, pairs.jsonl.gz
  gate13/heads/    heads_<arm>_s0_e3.pt for the 14 trained arms
  reexec_variants/ problems.jsonl: 300 variants and 100 parents with the tests and the recorded verdict letters
  author_checks/   selection_check.json (the author's replay of the selection of gate 11 on the sampled parents; not audit evidence), inputs of the second runs of gates 8 and 12/12b
  jobs/            sacct_P2_P3.csv
  HASHES_ALPS.txt  sha256 of the files built here and of the large files that stay on ALPS
"""
import collections, concurrent.futures as cf, glob, gzip, hashlib, heapq, json, os, shutil, subprocess, sys, time
import numpy as np
C = "/path/to/codetlm_root"
OUT = sys.argv[1]; SMOKE = os.environ.get("SMOKE") == "1"
t0 = time.time()
def log(*a): print("%.0f s" % (time.time() - t0), *a, flush=True)
H8 = lambda s: int(hashlib.blake2b(s.encode(), digest_size=8).hexdigest(), 16)
H4 = lambda s: int(hashlib.blake2b(s.encode(), digest_size=4).hexdigest(), 16)
LIB_CAP, SCAN_CAP = 30, 10
for d in ("features", "gate10", "gate11", "variants/selection_inputs", "gate12", "gate12b", "gate13/heads", "reexec_variants", "author_checks", "jobs"): os.makedirs(OUT + "/" + d, exist_ok=True)
def files(pat): f = sorted(glob.glob(C + "/" + pat)); return f[:2] if SMOKE else f
def gzwrite(path, lines):
    with gzip.open(path, "wt", compresslevel=6) as f:
        for l in lines: f.write(l if l.endswith("\n") else l + "\n")
def gzcopy(srcs, dst):
    with gzip.open(dst, "wb", compresslevel=6) as o:
        for s in srcs:
            with open(s, "rb") as i: shutil.copyfileobj(i, o, 1 << 24)

split = json.load(open(C + "/gate6/out_v2/split_v2.json")); role = {u: s["role"] for u, s in split.items()}
LAYERS = [10, 14, 18, 22]

# ------------------------------------------------------------------ 1. statement features
keys, f14, f18 = [], [], []
for fn in sorted(glob.glob(C + "/gate8/feats_problems/keys_*.json")):
    s = fn.split("keys_")[1][:-5]; k = json.load(open(fn)); F = np.load("%s/gate8/feats_problems/feats_%s.npy" % (C, s), mmap_mode="r")
    keys += k; f14.append(np.ascontiguousarray(F[:, 0, LAYERS.index(14)])); f18.append(np.ascontiguousarray(F[:, 0, LAYERS.index(18)]))
o = sorted(range(len(keys)), key=lambda i: keys[i]); keys = [keys[i] for i in o]
np.save(OUT + "/features/problems_layer14_mean.npy", np.concatenate(f14)[o]); np.save(OUT + "/features/problems_layer18_mean.npy", np.concatenate(f18)[o])
json.dump(keys, open(OUT + "/features/problems_keys.json", "w")); log("statement features", len(keys)); del f14, f18

# ------------------------------------------------------------------ 2. program key index into the gate 8 shards; verdict kinds (as in gate13_arms.py)
prog = []; ps = collections.Counter()
for fn in sorted(glob.glob(C + "/gate2/verdicts/verdicts_*.jsonl")):
    for line in open(fn):
        r = json.loads(line); v = r["v"]
        kind = "p" if set(v) == {"p"} else ("w" if ("r" not in v and "t" not in v and "w" in v) else "o")
        prog.append(("%s|%s|%d" % (r["uid"], r["lineage"], r["draw"]), r["uid"], kind)); ps[r["uid"]] += kind == "p"
prog = [p for p in prog if ps[p[1]] > 0]; log("programs of problems with a pass", len(prog))
srow = {}
for fn in sorted(glob.glob(C + "/gate8/feats_programs/keys_*.json")):
    s = fn.split("keys_")[1][:-5]
    for i, k in enumerate(json.load(open(fn))): srow[k] = (s, i)
log("program keys indexed", len(srow))
def program_feats(klist, layer):
    li = LAYERS.index(layer); by = collections.defaultdict(list)
    for j, k in enumerate(klist): by[srow[k][0]].append((srow[k][1], j))
    out = np.zeros((len(klist), 3584), dtype=np.float16)
    for s, lst in by.items():
        F = np.load("%s/gate8/feats_programs/feats_%s.npy" % (C, s), mmap_mode="r"); idx = np.array(sorted(i for i, _ in lst)); pos = {i: j for i, j in lst}
        out[[pos[i] for i in idx]] = F[idx, 0, li]
    return out
cand = sorted([p for p in prog if role[p[1]] == "heldout" and p[2] in ("p", "w")], key=lambda p: p[0])
if SMOKE: cand = cand[:2000]
ck = [p[0] for p in cand]
np.save(OUT + "/features/heldout_candidates_layer18.npy", program_feats(ck, 18))
json.dump({"keys": ck, "kind": [p[2] for p in cand], "uid": [p[1] for p in cand]}, open(OUT + "/features/heldout_candidates_meta.json", "w")); log("held-out candidates", len(ck))
spec_pids = sorted({json.loads(l)["pid"] for l in open(C + "/gate12b/pairs.jsonl")})
if SMOKE: spec_pids = spec_pids[:500]
np.save(OUT + "/features/spec_programs_layer18.npy", program_feats(spec_pids, 18)); json.dump(spec_pids, open(OUT + "/features/spec_programs_keys.json", "w")); log("specification programs", len(spec_pids))

# ------------------------------------------------------------------ 3. a sample of 200 programs, with code and features at layers 14 and 18
def top_programs(fn):
    q = []
    for line in open(fn):
        r = json.loads(line); k = "%s|%s|%d" % (r["uid"], r["lineage"], r["draw"]); h = H8("a2prog|" + k)
        if len(q) < 200: heapq.heappush(q, (-h, k, r["code"]))
        elif -q[0][0] > h: heapq.heapreplace(q, (-h, k, r["code"]))
    return q
with cf.ProcessPoolExecutor(32) as ex: parts = list(ex.map(top_programs, files("gate2/queue/out/*.jsonl")))
allq = sorted((x for q in parts for x in q), key=lambda x: -x[0])[:200]
sk = [x[1] for x in allq]; scode = {x[1]: x[2] for x in allq}
with open(OUT + "/features/programs_sample.jsonl", "w") as f:
    for k in sk: f.write(json.dumps({"key": k, "code": scode[k]}) + "\n")
np.savez(OUT + "/features/programs_sample.npz", keys=np.array(sk), layer14_mean=program_feats(sk, 14), layer18_mean=program_feats(sk, 18)); log("program sample", len(sk))
# inputs of the author's second runs (gate 8 extraction): the same 200 programs in the format of the queue
os.makedirs(OUT + "/author_checks/in_g8", exist_ok=True)
with open(OUT + "/author_checks/in_g8/sample.jsonl", "w") as f:
    for k in sk: u, lin, d = k.rsplit("|", 2)[0], k.rsplit("|", 2)[1], int(k.rsplit("|", 2)[2]); f.write(json.dumps({"uid": u, "lineage": lin, "draw": d, "code": scode[k]}) + "\n")

# ------------------------------------------------------------------ 4. gate 10 files
g10 = ["final_results.json", "programs.json", "problems.json", "heads_seed0.pt", "heads_seed1.pt", "heads_seed2.pt", "embeddings_seed0_float32.npz", "per_problem_baseline.json", "pools_baseline_id.npz", "pools_seed0_id.npz"] \
    + [os.path.basename(f) for f in glob.glob(C + "/gate9/final/pools_*_ood*.npz")] + [os.path.basename(f) for f in glob.glob(C + "/gate9/final/per_problem_seed*_epoch*.json")]
for fn in sorted(set(g10)):
    if os.path.exists(C + "/gate9/final/" + fn): shutil.copy(C + "/gate9/final/" + fn, OUT + "/gate10/" + fn)
log("gate 10 files copied")

# ------------------------------------------------------------------ 5. gate 11 metadata; gate 12 and 12b scores and pairs
gzcopy([C + "/gate11/variants/variants_meta.jsonl"], OUT + "/gate11/variants_meta.jsonl.gz"); shutil.copy(C + "/gate11/variants/summary.json", OUT + "/gate11/summary.json")
gzcopy(sorted(glob.glob(C + "/gate12/scores/scores_*.jsonl")), OUT + "/gate12/scores.jsonl.gz")
gzcopy(sorted(glob.glob(C + "/gate12b/scores/scores_*.jsonl")), OUT + "/gate12b/scores.jsonl.gz"); gzcopy([C + "/gate12b/pairs.jsonl"], OUT + "/gate12b/pairs.jsonl.gz"); log("gate 11, 12, 12b copied")
for fn in glob.glob(C + "/gate13/main4/p*/heads_*_s0_e3.pt"): shutil.copy(fn, OUT + "/gate13/heads/")
log("gate 13 heads", len(os.listdir(OUT + "/gate13/heads")))

# ------------------------------------------------------------------ 6. the variant sample: the parents of 100 problems, replay of the selection of gate 11
P = {}
for line in open(C + "/gate3/out/parents.jsonl"):
    p = json.loads(line); P["%s|%s|%d" % (p["uid"], p["lineage"], p["draw"])] = p
by_uid = collections.defaultdict(list)
for pid, p in P.items(): by_uid[p["uid"]].append(pid)
ho = sorted((u for u in by_uid if role.get(u) == "heldout"), key=lambda u: H8("a2var|" + u))[:50]
tr = sorted((u for u in by_uid if role.get(u) == "train"), key=lambda u: H8("a2var|" + u))[:50]
if SMOKE: ho, tr = ho[:3], tr[:3]
SU = set(ho + tr); SP = {pid for u in SU for pid in by_uid[u]}
log("sampled problems", len(SU), "parents", len(SP))
def read_g5(fn):
    out = []; st = fn.split("verdicts_")[0].split("/")[-1]
    for line in open(fn):
        if '"pid"' not in line: continue
        r = json.loads(line)
        if r["pid"] in SP: out.append({"pid": r["pid"], "arm": r["arm"], "k": r["k"], "full": r["full"], "j": r["j"], "e": r["e"], "v": r["v"], "stage": st})
    return out
with cf.ProcessPoolExecutor(48) as ex: g5 = [r for part in ex.map(read_g5, files("gate5/verdicts/g5*_verdicts_*.jsonl")) for r in part]
log("gate 5 records of the sampled parents", len(g5))
def read_g4v(fn):
    out = {}
    for line in open(fn):
        r = json.loads(line)
        if r["pid"] in SP: out[r["pid"]] = {"pid": r["pid"], "pos": r["pos"]}
    return out
def read_prop(fn):
    out = {}
    for line in open(fn):
        v = json.loads(line)
        if v["pid"] in SP and "positions" in v: out[v["pid"]] = v["positions"]
    return out
g4v = {}; prop = {}
with cf.ProcessPoolExecutor(48) as ex:
    for part in ex.map(read_g4v, files("gate4/dms_verdicts/dms_verdicts_*.jsonl")): g4v.update(part)
    for part in ex.map(read_prop, files("gate4/dms/dms_*.jsonl")): prop.update(part)
log("gate 4b verdict records", len(g4v), "proposals", len(prop))
gzwrite(OUT + "/variants/selection_inputs/gate5_records.jsonl.gz", (json.dumps(r) for r in g5))
gzwrite(OUT + "/variants/selection_inputs/gate4b_verdicts.jsonl.gz", (json.dumps({"pid": p, "pos": r["pos"]}) for p, r in sorted(g4v.items())))
gzwrite(OUT + "/variants/selection_inputs/proposals.jsonl.gz", (json.dumps({"pid": p, "positions": v}) for p, v in sorted(prop.items())))
# the replay (the rule of gate11_variants.py)
lib = collections.defaultdict(list); scan = collections.defaultdict(list)
for r in g5:
    ok = set(r["v"]) == {"p"}; ident = "%s|%s|%d|%s" % (r["pid"], r["arm"], r["k"], json.dumps(r["e"])); lib[(r["pid"], ok)].append((H8(ident), r))
for pid, r in g4v.items():
    for p, vs in enumerate(r["pos"]):
        for a, v in enumerate(vs): scan[(pid, set(v) == {"p"})].append((H8("%s|%d|%d" % (pid, p, a)), (p, a, v)))
def apply(code, edits):
    for s, e, r in sorted(edits, key=lambda x: -x[0]): code = code[:s] + r + code[e:]
    return code
rep = []          # (key, pid, kind, ok, code, letters, meta)
for pid in sorted(SP):
    par = P[pid]; pos = prop.get(pid)
    if pos is None: continue
    u = par["uid"]; cnt = 0
    for ok in (True, False):
        for _, r in sorted(lib.get((pid, ok), []), key=lambda x: x[0])[:LIB_CAP]:
            try: code = apply(par["code"], [(pos[p]["s"], pos[p]["e"], pos[p]["alts"][a]) for p, a in r["e"]])
            except (IndexError, KeyError): continue
            key = "%s|v%s_%s_%d|%d" % (u, "lib", par["lineage"], par["draw"], cnt); cnt += 1
            rep.append((key, pid, "lib", ok, code, r["v"], {"arm": r["arm"], "k": r["k"], "full": r["full"], "j": r["j"], "stage": r["stage"], "n_edits": len(r["e"])}))
        for _, (p, a, v) in sorted(scan.get((pid, ok), []), key=lambda x: x[0])[:SCAN_CAP]:
            try: code = apply(par["code"], [(pos[p]["s"], pos[p]["e"], pos[p]["alts"][a])])
            except (IndexError, KeyError): continue
            key = "%s|v%s_%s_%d|%d" % (u, "scan", par["lineage"], par["draw"], cnt); cnt += 1
            rep.append((key, pid, "scan", ok, code, v, {"arm": "", "k": 1, "full": False, "j": None, "stage": "g4b", "n_edits": 1, "pos": p, "alt": a}))
log("replayed variants", len(rep))
# the saved codes and metadata of the same parents
saved = {}
def read_var(fn):
    out = {}
    for line in open(fn):
        r = json.loads(line)
        if r["uid"] in SU: out["%s|%s|%d" % (r["uid"], r["lineage"], r["draw"])] = r["code"]
    return out
with cf.ProcessPoolExecutor(8) as ex:
    for part in ex.map(read_var, files("gate11/variants/variants_0*.jsonl")): saved.update(part)
meta = {}
for line in open(C + "/gate11/variants/variants_meta.jsonl"):
    m = json.loads(line)
    if m["pid"] in SP: meta[m["key"]] = m
log("saved codes", len(saved), "saved metadata", len(meta))
repd = {x[0]: x for x in rep}
chk = {"replayed": len(rep), "saved": len(saved), "meta": len(meta), "keys_in_both": len(set(repd) & set(saved)), "code_equal": sum(1 for k in set(repd) & set(saved) if repd[k][4] == saved[k]),
       "pass_equal": sum(1 for k in set(repd) & set(meta) if repd[k][3] == meta[k]["pass"]), "kind_equal": sum(1 for k in set(repd) & set(meta) if repd[k][2] == meta[k]["kind"]),
       "only_replayed": len(set(repd) - set(meta)), "only_saved": len(set(meta) - set(repd))}
json.dump(chk, open(OUT + "/author_checks/selection_check.json", "w"), indent=1); log("selection replay vs saved:", chk)
gzwrite(OUT + "/variants/variants_sample_codes.jsonl.gz", (json.dumps({"key": k, "pid": meta[k]["pid"], "code": saved[k], **{x: meta[k][x] for x in ("kind", "pass", "role", "arm", "k", "full", "j", "stage", "n_edits")}}) for k in sorted(saved) if k in meta))

# ------------------------------------------------------------------ 7. the re-execution sample of variants (Leg 0): 100 + 100 library, 50 + 50 scan variants, and the parents of the library sample
probs = {}
need_u = {x[0].split("|")[0] for x in rep}
for line in open(C + "/gate1/final/problems_gate1_all.jsonl"):
    r = json.loads(line)
    if r["uid"] in need_u: probs[r["uid"]] = {"time_limit": r["time_limit"], "tests": r["tests"]}
gv = {}
for fn in sorted(glob.glob(C + "/gate2/verdicts/verdicts_*.jsonl")):
    for line in open(fn):
        r = json.loads(line)
        if r["uid"] in need_u: gv["%s|%s|%d" % (r["uid"], r["lineage"], r["draw"])] = r["v"]
def pick(kind, ok, n): return sorted((x for x in rep if x[2] == kind and x[3] == ok and x[0] in saved and len(x[5]) == len(probs[x[0].split("|")[0]]["tests"])), key=lambda x: H8("a2reexec|" + x[0]))[:n]
sample = pick("lib", True, 100) + pick("lib", False, 100) + pick("scan", True, 50) + pick("scan", False, 50)
byu = collections.defaultdict(lambda: {"generated": [], "parents": {}})
for key, pid, kind, ok, code, letters, m in sample:
    u, lin, d = key.split("|"); e = byu[u]; e["generated"].append({"lineage": lin, "draw": int(d), "code": code, "recorded": letters, "kind": kind, "class": "pass" if ok else "fail"})
    if kind == "lib" and pid in gv: e["parents"][pid] = {"lineage": P[pid]["lineage"], "draw": P[pid]["draw"], "code": P[pid]["code"], "recorded": gv[pid]}
with open(OUT + "/reexec_variants/problems.jsonl", "w") as f:
    for u, e in sorted(byu.items()):
        f.write(json.dumps({"uid": u, "time_limit": probs[u]["time_limit"], "tests": probs[u]["tests"], "generated": e["generated"], "parents": list(e["parents"].values())}) + "\n")
log("re-execution sample", len(sample), "variants in", len(byu), "problems")
del saved, repd, rep, g5

# ------------------------------------------------------------------ 8. the variants of 500 held-out parents: features at layer 18 and metadata
hp = sorted({m["pid"] for m in (json.loads(l) for l in open(C + "/gate11/variants/variants_meta.jsonl")) if m["role"] == "heldout"}, key=lambda p: H8("a2hp|" + p))[:500 if not SMOKE else 20]
hp = set(hp); hm = [m for m in (json.loads(l) for l in open(C + "/gate11/variants/variants_meta.jsonl")) if m["pid"] in hp and m["role"] == "heldout"]
vrow = {}
for fn in sorted(glob.glob(C + "/gate11/feats_variants/keys_*.json")):
    s = fn.split("keys_")[1][:-5]
    for i, k in enumerate(json.load(open(fn))): vrow[k] = (s, i)
by = collections.defaultdict(list)
for j, m in enumerate(hm): by[vrow[m["key"]][0]].append((vrow[m["key"]][1], j))
HV = np.zeros((len(hm), 3584), dtype=np.float16)
for s, lst in by.items():
    F = np.load("%s/gate11/feats_variants/feats_%s.npy" % (C, s), mmap_mode="r"); idx = np.array(sorted(i for i, _ in lst)); pos = {i: j for i, j in lst}
    HV[[pos[i] for i in idx]] = F[idx, 0, 0]
np.save(OUT + "/variants/heldout_sample_layer18.npy", HV); gzwrite(OUT + "/variants/heldout_sample_meta.jsonl.gz", (json.dumps(m) for m in hm)); log("held-out variant sample", len(hm), "of", len(hp), "parents")

# ------------------------------------------------------------------ 9. inputs of the author's second scoring (gates 12 and 12b): 200 candidates and 200 pairs by hash
os.makedirs(OUT + "/author_checks/in_g12", exist_ok=True); os.makedirs(OUT + "/author_checks/in_g12b", exist_ok=True)
def sample_cand(src, dst, n, tag):
    stm = json.load(open(src + "/statements.json")); q = []
    for fn in sorted(glob.glob(src + "/cand_*.jsonl")):
        for line in open(fn):
            r = json.loads(line); h = H8(tag + r["key"])
            if len(q) < n: heapq.heappush(q, (-h, r["key"], line))
            elif -q[0][0] > h: heapq.heapreplace(q, (-h, r["key"], line))
    rows = [json.loads(x[2]) for x in sorted(q, key=lambda x: -x[0])]
    with open(dst + "/cand_00.jsonl", "w") as f:
        for r in rows: f.write(json.dumps(r) + "\n")
    json.dump({r["uid"]: stm[r["uid"]] for r in rows}, open(dst + "/statements.json", "w")); return len(rows)
log("scoring samples", sample_cand(C + "/gate12/cand", OUT + "/author_checks/in_g12", 200, "a2g12|"), sample_cand(C + "/gate12b/cand", OUT + "/author_checks/in_g12b", 200, "a2g12b|"))

# ------------------------------------------------------------------ 10. job accounting
try:
    import csv
    r = subprocess.run(["sacct", "-u", "<user>", "-S", "2026-11-26", "-E", "now", "-X", "--parsable2", "--format=JobID,JobName%40,Partition,Account,Submit,Start,End,Elapsed,NNodes,AllocTRES%80,State,ExitCode"], capture_output=True, text=True, timeout=300)
    lines = [l.split("|") for l in r.stdout.splitlines() if l.startswith("JobID") or "codetlm" in l]
    with open(OUT + "/jobs/sacct_P2_P3.csv", "w", newline="") as f: csv.writer(f).writerows(lines)
    log("sacct rows", len(lines) - 1)
except Exception as ex: log("sacct failed", ex)

# ------------------------------------------------------------------ 11. hashes: every file built here, and the large files that stay on ALPS
def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 24), b""): h.update(b)
    return h.hexdigest(), path
mine = [p for p in glob.glob(OUT + "/**", recursive=True) if os.path.isfile(p)]
stay = [] if SMOKE else sorted(glob.glob(C + "/gate8/feats_programs/*") + glob.glob(C + "/gate8/feats_problems/*") + glob.glob(C + "/gate11/feats_variants/*") + glob.glob(C + "/gate11/variants/*")
                              + glob.glob(C + "/gate12/scores/*") + glob.glob(C + "/gate12b/scores/*") + [C + "/gate12b/pairs.jsonl"] + glob.glob(C + "/gate9/final/*") + glob.glob(C + "/gate13/main4/p*/heads_*") + glob.glob(C + "/gate13/main4/p*/perproblem_*"))
with cf.ThreadPoolExecutor(64) as ex:
    a = list(ex.map(sha, mine)); b = list(ex.map(sha, stay))
with open(OUT + "/HASHES_ALPS.txt", "w") as f:
    f.write("# files of the bundle built on ALPS (path relative to the bundle)\n")
    for h, p in sorted(a, key=lambda x: x[1]): f.write("%s  %s\n" % (h, os.path.relpath(p, OUT)))
    f.write("# large files that stay on ALPS (path relative to /path/to/codetlm_root)\n")
    for h, p in sorted(b, key=lambda x: x[1]): f.write("%s  %s\n" % (h, os.path.relpath(p, C)))
heads = sorted(h for h, p in b if "/gate13/main4/" in p and "/heads_" in p)
open(OUT + "/author_checks/heads_list_hash.txt", "w").write(hashlib.sha256("\n".join(heads).encode()).hexdigest() + "  sha256 of the sorted list of the sha256 of the heads of gate 13b on ALPS\n")
log("hashes", len(a), len(b)); log("done")
