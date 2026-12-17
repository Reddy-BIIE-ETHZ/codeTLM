#!/usr/bin/env python3
"""Audit bundle of A1 (package P1), tables and samples, built on ALPS from the large files of gates 1 to 7.
The bundle holds the smallest tables from which the numbers of the package can be recomputed, a re-execution sample for the verifier, and the sha256 of the large files that stay on ALPS.
Manifest of what goes where: codeTLM/audit/A1/BUNDLE_MANIFEST.md.
    python3 build_bundle_A1.py OUT_DIR
No sandbox is used here; the adjudication sample of gate 5 is built by build_bundle_A1_adjud.py.
"""
import collections, csv, glob, gzip, hashlib, json, os, shutil, sys, time
from concurrent.futures import ThreadPoolExecutor

C = "/path/to/codetlm_root"
out = sys.argv[1]
for d in ("split", "tables", "statements", "embeddings", "reexec"):
    os.makedirs(out + "/" + d, exist_ok=True)
H = lambda s: int(hashlib.blake2b(s.encode(), digest_size=4).hexdigest(), 16)
t0 = time.time()
def log(*a): print("%.0f s" % (time.time() - t0), *a, flush=True)

# ---- split
for src, dst in ((C + "/gate6/out/split.json", "split/split_v1.json"), (C + "/gate6/out/split_sha256.txt", "split/split_v1_sha256.txt"),
                 (C + "/gate6/out_v2/split_v2.json", "split/split_v2.json"), (C + "/gate6/out_v2/split_v2_sha256.txt", "split/split_v2_sha256.txt"), (C + "/gate6/out_v2/moved.json", "split/moved.json")):
    shutil.copy(src, out + "/" + dst)
s1 = json.load(open(C + "/gate6/out/split.json")); s2 = json.load(open(C + "/gate6/out_v2/split_v2.json"))
log("split copied")

# ---- problems, statements
probs = {}
with open(out + "/statements/statements.jsonl", "w") as fs:
    for line in open(C + "/gate1/final/problems_gate1_all.jsonl"):
        r = json.loads(line); probs[r["uid"]] = r
        fs.write(json.dumps({"uid": r["uid"], "statement": r["statement"]}) + "\n")
log("problems", len(probs))

# ---- verdicts and programs
ver = {}
for fn in sorted(glob.glob(C + "/gate2/verdicts/verdicts_*.jsonl")):
    for line in open(fn):
        r = json.loads(line); ver[(r["uid"], r["lineage"], r["draw"])] = r["v"]
log("verdicts", len(ver))
haspass = collections.Counter(); nprog = collections.Counter()
npass_prog = 0
with gzip.open(out + "/tables/programs.csv.gz", "wt", newline="") as f, gzip.open(out + "/tables/passing_programs.jsonl.gz", "wt") as fp:
    w = csv.writer(f); w.writerow(["uid", "lineage", "temperature", "draw", "new_tokens", "hit_budget", "verdict"])
    seen = 0
    for fn in sorted(glob.glob(C + "/gate2/queue/out/*.jsonl")):
        for line in open(fn):
            r = json.loads(line); key = (r["uid"], r["lineage"], r["draw"]); v = ver[key]; seen += 1
            w.writerow([r["uid"], r["lineage"], r["temperature"], r["draw"], r["new_tokens"], r["hit_budget"], v]); nprog[r["uid"]] += 1
            if set(v) == {"p"}:
                haspass[r["uid"]] += 1; npass_prog += 1
                fp.write(json.dumps({"uid": r["uid"], "lineage": r["lineage"], "draw": r["draw"], "code": r["code"]}) + "\n")
assert seen == len(ver), (seen, len(ver))
log("programs", seen, "passing", npass_prog)

# ---- problems.csv
with open(out + "/tables/problems.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["uid", "source", "test_source", "certified", "recovered", "stratum", "mutant_survival", "n_tests_kept", "n_tests_original", "n_tests_new", "time_limit", "role_v1", "role_v2", "cluster", "n_programs", "n_passing_programs"])
    for u, r in probs.items():
        w.writerow([u, r["source"], r.get("test_source"), r.get("certified"), r.get("recovered"), r.get("stratum"), r.get("mutant_survival"), r.get("n_tests_kept"), r.get("n_tests_original"), r.get("n_tests_new"), r.get("time_limit"),
                    s1[u]["role"], s2[u]["role"], s1[u]["cluster"], nprog[u], haspass[u]])
log("problems.csv")

# ---- parents, neighbours, embeddings
with open(C + "/gate3/out/parents.jsonl", "rb") as a, gzip.open(out + "/tables/parents.jsonl.gz", "wb") as b: shutil.copyfileobj(a, b)
shutil.copy(C + "/gate6/out/neighbours.jsonl", out + "/tables/neighbours.jsonl")
shutil.copy(C + "/gate3/levels/clonotype_levels.jsonl", out + "/tables/clonotype_levels.jsonl")
for fn in ("embeddings_standardised_fp16.npy", "uids.json", "embeddings_bge_fp16.npy"):
    shutil.copy(C + "/gate6/out/" + fn, out + "/embeddings/" + fn)
log("parents, embeddings")

# ---- position classes
with gzip.open(out + "/tables/position_classes.csv.gz", "wt", newline="") as f:
    w = csv.writer(f); w.writerow(["pid", "n_positions", "n_alternatives", "n_alternatives_passing_all", "n_essential", "n_neutral", "n_interface", "n_unclassified", "n_essential_every_test_fails", "n_essential_some_tests_pass", "per_position_alts_slash_pass"])
    n = 0
    for fn in sorted(glob.glob(C + "/gate4/dms_verdicts/dms_verdicts_*.jsonl")):
        for line in open(fn):
            r = json.loads(line); pp = []; ne = nn = ni = nu = 0; na = nap = 0; ef = 0
            for vs in r["pos"]:
                a = len(vs); p = sum(1 for v in vs if set(v) == {"p"}); pp.append("%d/%d" % (a, p)); na += a; nap += p
                if a < 5: nu += 1
                elif p == 0:
                    ne += 1; ef += all('p' not in v for v in vs)
                elif p == a: nn += 1
                else: ni += 1
            w.writerow([r["pid"], len(r["pos"]), na, nap, ne, nn, ni, nu, ef, ne - ef, " ".join(pp)]); n += 1
log("position classes", n)

# ---- gate 5 cells
cells = collections.defaultdict(lambda: collections.Counter())
for fn in sorted(glob.glob(C + "/gate5/verdicts/g5*_verdicts_*.jsonl")):
    stage = "s3" if "g5s3" in fn else "s2" if "g5s2" in fn else "s1"
    for line in open(fn):
        r = json.loads(line); ok = set(r["v"]) == {"p"}
        c = cells[(stage, r["arm"], "full" if r["full"] else r["k"])]
        c["variants"] += 1; c["passing"] += ok
        add = r["na"] == r["k"]
        c["all_edits_passed_alone"] += add; c["all_edits_passed_alone_and_pass"] += add and ok
        if ok and r["j"] is not None:
            c["pass_jaccard_below_0.8"] += r["j"] < 0.8; c["pass_jaccard_below_0.7"] += r["j"] < 0.7; c["pass_jaccard_below_0.5"] += r["j"] < 0.5
cols = ["variants", "passing", "all_edits_passed_alone", "all_edits_passed_alone_and_pass", "pass_jaccard_below_0.8", "pass_jaccard_below_0.7", "pass_jaccard_below_0.5"]
with open(out + "/tables/gate5_cells.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["stage", "arm", "edit_distance"] + cols)
    for k in sorted(cells, key=lambda k: (k[0], k[1], str(k[2]).zfill(4))): w.writerow(list(k) + [cells[k][c] for c in cols])
log("gate5 cells", len(cells))

# ---- gate 7
def rbin(r): return "random" if r["role"] == "rand" else "rank 1" if r["rank"] == 1 else "rank 2 to 5" if r["rank"] <= 5 else "rank 6 to 10" if r["rank"] <= 10 else "rank 11 to 20"
def cbin(r):
    c = r["cos"]
    return ("near, " if r["role"] == "near" else "random, ") + ("cosine 0.9 or more" if c >= 0.9 else "cosine 0.8 to 0.9" if c >= 0.8 else "cosine 0.7 to 0.8" if c >= 0.7 else "cosine 0.6 to 0.7" if c >= 0.6 else "cosine below 0.6")
pairs = collections.Counter(); bins = collections.defaultdict(lambda: [0, 0]); nrun = 0
with gzip.open(out + "/tables/gate7_runs.csv.gz", "wt", newline="") as f:
    w = csv.writer(f); w.writerow(["pid", "target", "role", "rank", "cos", "jaccard", "verdict"])
    for fn in sorted(glob.glob(C + "/gate7/verdicts/g7_verdicts_*.jsonl")):
        for line in open(fn):
            r = json.loads(line); ok = set(r["v"]) == {"p"}; nrun += 1
            w.writerow([r["pid"], r["target"], r["role"], r["rank"], r["cos"], r["j"], r["v"]])
            a = r["pid"].split("|")[0]
            if ok and r["target"] != a: pairs[(a, r["target"])] += 1
            for kind, b in (("rank", rbin(r)), ("cos", cbin(r))):
                bins[(kind, b)][0] += 1; bins[(kind, b)][1] += ok
with open(out + "/tables/gate7_pairs.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["program_problem", "problem_passed", "n_passing_programs"])
    for (a, b), n in sorted(pairs.items()): w.writerow([a, b, n])
with open(out + "/tables/gate7_bins.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["kind", "bin", "runs", "runs_passing_all_tests"])
    for (k, b), (n, p) in sorted(bins.items()): w.writerow([k, b, n, p])
log("gate7", nrun, len(pairs))

# ---- re-execution sample: 150 problems (hash order, problems with a passing program), reference programs, 20 generated programs each with recorded letters
cand = sorted((u for u in probs if haspass[u] > 0), key=lambda u: H("A1reexec|" + u))[:150]
want = set(cand); gen = collections.defaultdict(list)
for fn in sorted(glob.glob(C + "/gate2/queue/out/*.jsonl")):
    for line in open(fn):
        r = json.loads(line)
        if r["uid"] in want: gen[r["uid"]].append({"lineage": r["lineage"], "draw": r["draw"], "code": r["code"], "recorded": ver[(r["uid"], r["lineage"], r["draw"])]})
ctl = {}
for line in open(C + "/gate1/controls.jsonl"):
    r = json.loads(line)
    if r["uid"] in want: ctl[r["uid"]] = r
with open(out + "/reexec/problems.jsonl", "w") as f:
    for u in cand:
        p = probs[u]; gs = sorted(gen[u], key=lambda g: H("%s|%s|%d" % (u, g["lineage"], g["draw"])))[:20]
        f.write(json.dumps({"uid": u, "time_limit": p["time_limit"], "tests": p["tests"], "refs": p.get("refs"), "generated": gs, "control_record": ctl.get(u)}) + "\n")
log("reexec sample", len(cand))

# ---- hashes of the large files that stay on ALPS
files = []
for pat in ("gate1/final/problems_gate1_all.jsonl", "gate2/verdicts/*.jsonl", "gate2/queue/out/*.jsonl", "gate3/out/parents.jsonl", "gate4/dms/*.jsonl", "gate4/dms_verdicts/*.jsonl", "gate4/dms_out/interface.jsonl",
            "gate5/verdicts/*.jsonl", "gate6/out/*", "gate6/out_v2/*", "gate7/verdicts/*.jsonl"):
    files += sorted(glob.glob(C + "/" + pat))
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 24), b""): h.update(b)
    return "%s  %s" % (h.hexdigest(), os.path.relpath(p, C))
with ThreadPoolExecutor(32) as ex: lines = list(ex.map(sha, files))
open(out + "/HASHES.txt", "w").write("\n".join(lines) + "\n")
log("hashes", len(lines))
