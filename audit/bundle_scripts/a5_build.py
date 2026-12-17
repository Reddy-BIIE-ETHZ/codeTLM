#!/usr/bin/env python3
"""Audit A5 preparation (decoder scaling, P8 part 2 Part B): builds the ALPS-side parts of the bundle under $C/audit_A5_parts/p8scaling/ (read-only on everything else).
Stages (env STAGES, comma separated, default all in order): copy, hashes, sample, letters.
  copy    verdicts of the 9 arms x 3 seeds, the preparation files of the 5 data conditions (prog_meta, prog_offsets, tokenizer, val_clusters), the logs, HASH files, E and split v3 files, a listing of the generation files with sizes and times
  hashes  sha256 of the 27 checkpoints and of every preparation file, modification times of the checkpoints, HASH files, first and last generation file of each arm (order of events, item P8S-SA-8)
  sample  Leg 0 sample: 100 generated programs per recorded class 0, 1, 2, 3 (seed 0, all 9 arms pooled, smallest blake2b-4 of 'a5leg0|arm|uid|index' within the class, distinct programs per problem), written as p8scaling/reexec/problems.jsonl in the schema of scripts/audit/leg0_p7.py, with a check that the rows of the generation files align with the rows of the verdict files
  letters full run without short circuit (letters p w r t) of every program of recorded class 1 to 3 in the committed bwrap sandbox (scripts/sandbox/sandbox_pool.py), written into the same file as `alps_letters`
Never executes a program outside bwrap. Python 3.6 (login node) and 3.9+ (uenv)."""
import collections, glob, hashlib, json, os, shutil, sys, time
C = "/path/to/codetlm_root"; G = C + "/gate31"; A = C + "/audit_A5_parts/p8scaling"
ARMS = ["rscale_f0.0625", "rscale_f0.125", "rscale_f0.25", "rscale_f0.5", "r0", "rscale_size_small_f0.25", "rscale_size_large_f0.25", "rscale_size_small_f1", "rscale_size_large_f1"]
PREPS = ["rscale_f0.0625", "rscale_f0.125", "rscale_f0.25", "rscale_f0.5", "r0"]
H4 = lambda s: int(hashlib.blake2b(s.encode(), digest_size=4).hexdigest(), 16)
t00 = time.time()
def log(*a): print("[%5.0f s]" % (time.time() - t00), *a, flush=True)
def out(rel):
    p = A + "/" + rel; os.makedirs(os.path.dirname(p), exist_ok=True); return p
def sha(fn):
    h = hashlib.sha256()
    with open(fn, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""): h.update(b)
    return h.hexdigest()
def stage_copy():
    for a in ARMS:
        for s in range(3): shutil.copy2("%s/%s/genE/verdicts_s%d.jsonl" % (G, a, s), out("verdicts/%s/verdicts_s%d.jsonl" % (a, s)))
        for fn in sorted(glob.glob("%s/%s/dec/HASH_s*.txt" % (G, a))): shutil.copy2(fn, out("heads/%s/%s" % (a, os.path.basename(fn))))
    for a in PREPS:
        for fn in ("prog_meta.json", "prog_offsets.npy", "tokenizer.json", "val_clusters.json"): shutil.copy2("%s/%s/prep/%s" % (G, a, fn), out("prep/%s/%s" % (a, fn)))
    logs = set()
    for pat in ("g31_r0_*.log", "g31_rscale_*.log", "sc_*_407*.log", "codetlm_g31_r0t_*.log"): logs |= set(glob.glob(C + "/logs/" + pat))
    for fn in glob.glob(C + "/logs/*.log"):
        try:
            if os.path.getsize(fn) < 5e6 and "scale fraction" in open(fn, errors="replace").read(): logs.add(fn)
        except Exception: pass
    for fn in sorted(logs): shutil.copy2(fn, out("logs/" + os.path.basename(fn)))
    for fn in ("E.json", "split_v3.json", "HASHES.txt", "summary.json"): shutil.copy2(C + "/gate30/" + fn, out("split/gate30_" + fn))
    shutil.copy2(G + "/E_uids.json", out("split/E_uids.json"))
    rows = []
    for a in ARMS:
        for fn in sorted(glob.glob("%s/%s/genE/gen_*.jsonl" % (G, a))): st = os.stat(fn); rows.append("%s\t%s\t%d\t%s" % (a, os.path.basename(fn), st.st_size, time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(st.st_mtime))))
    open(out("gen_files.tsv"), "w").write("arm\tfile\tbytes\tmtime\n" + "\n".join(rows) + "\n")
    log("copy done", len(logs), "logs")
def stage_hashes():
    ck = []; mt = []
    for a in ARMS:
        for fn in sorted(glob.glob("%s/%s/dec/decoderA_s*.pt" % (G, a))):
            ck.append("%s  %s/dec/%s" % (sha(fn), a, os.path.basename(fn))); st = os.stat(fn); mt.append("%s\t%s\t%s" % (a, os.path.basename(fn), time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(st.st_mtime))))
        for fn in sorted(glob.glob("%s/%s/dec/HASH_s*.txt" % (G, a))): st = os.stat(fn); mt.append("%s\t%s\t%s" % (a, os.path.basename(fn), time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(st.st_mtime))))
        gens = sorted(glob.glob("%s/%s/genE/gen_*.jsonl" % (G, a)), key=os.path.getmtime)
        for fn in gens[:1] + gens[-1:]: mt.append("%s\t%s (first/last generation file)\t%s" % (a, os.path.basename(fn), time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(os.path.getmtime(fn)))))
        log("hashed", a)
    open(out("checkpoint_sha256.txt"), "w").write("\n".join(ck) + "\n"); open(out("mtimes.tsv"), "w").write("arm\tfile\tmtime\n" + "\n".join(mt) + "\n")
    ph = []
    for a in PREPS:
        for fn in sorted(glob.glob("%s/%s/prep/*" % (G, a))):
            if os.path.isfile(fn): ph.append("%s  %s/prep/%s" % (sha(fn), a, os.path.basename(fn)))
    open(out("prep_sha256.txt"), "w").write("\n".join(ph) + "\n"); log("hashes done", len(ck), "checkpoints", len(ph), "prep files")
def stage_sample():
    vr = {}; N = collections.Counter(); align = {"arms": {}}
    for a in ARMS:
        rows = [json.loads(l) for l in open("%s/%s/genE/verdicts_s0.jsonl" % (G, a))]; vr[a] = rows
        for r in rows:
            for c in r["cls"]: N[c] += 1
    log("recorded classes pooled", dict(N)); thr = {c: min(2 ** 32, int(2 ** 32 * 1500.0 / N[c])) for c in N}; cand = {c: [] for c in range(4)}
    for ai, a in enumerate(ARMS):
        i = 0; al = {"rows": 0, "uid_pop_seed_mismatch": 0, "len_mismatch": 0, "hits_mismatch": 0, "unique_mismatch": 0}
        for fn in sorted(glob.glob("%s/%s/genE/gen_decoderA_s0_*.jsonl" % (G, a))):
            for line in open(fn):
                g = json.loads(line); v = vr[a][i]; al["rows"] += 1
                if g["uid"] != v["uid"] or g["seed"] != v["seed"]: al["uid_pop_seed_mismatch"] += 1
                if len(g["programs"]) != len(v["cls"]): al["len_mismatch"] += 1
                else:
                    if sorted({p for p, c in zip(g["programs"], v["cls"]) if c == 3}) != v["hits"]: al["hits_mismatch"] += 1
                    if len(set(g["programs"])) != v["unique"]: al["unique_mismatch"] += 1
                    for idx, (p, c) in enumerate(zip(g["programs"], v["cls"])):
                        h = H4("a5leg0|%s|%s|%d" % (a, g["uid"], idx))
                        if h < thr[c]: cand[c].append((h, a, ai, g["uid"], idx, p))
                i += 1
        al["verdict_rows"] = len(vr[a]); align["arms"][a] = al; log("aligned", a, al)
    chosen = []; short = {}
    for c in range(4):
        seen = set(); take = []
        for h, a, ai, u, idx, p in sorted(cand[c], key=lambda x: (x[0], x[1], x[3], x[4])):
            if (u, p) in seen: continue
            seen.add((u, p)); take.append((a, ai, u, idx, p, c))
            if len(take) == 100: break
        short[c] = len(take); chosen += take
    sample = collections.defaultdict(list)
    for a, ai, u, idx, p, c in chosen:
        k0 = ("empty" if len(p.strip()) == 0 else "syntax") if c == 0 else ""
        sample[u].append({"lineage": "decoderA_s0@" + a, "arm": a, "sample_index": idx, "draw": ai * 1000 + idx, "code": p, "recorded_class": c, "class0_kind": k0})
    need = set(sample); tests = {}
    for line in open(C + "/gate1/final/problems_gate1_all.jsonl"):
        r = json.loads(line)
        if r["uid"] in need: tests[r["uid"]] = {"time_limit": r["time_limit"], "tests": [{"i": t["i"], "o": t["o"], "src": t["src"]} for t in r["tests"]]}
    rows = [{"uid": u, "time_limit": tests[u]["time_limit"], "tests": tests[u]["tests"], "generated": sorted(sample[u], key=lambda g: g["draw"])} for u in sorted(sample)]
    with open(out("reexec/problems.jsonl"), "w") as f:
        for r in rows: f.write(json.dumps(r) + "\n")
    align["per_class"] = short; align["class_counts_pooled"] = {str(k): v for k, v in N.items()}; align["problems"] = len(rows)
    align["note"] = "draw = arm index (order of ARMS in scripts/audit/a5_build.py) x 1000 + sample_index, unique across arms; the sample index is the position among the 1,000 samples of the problem of that arm"
    json.dump(align, open(out("reexec/alignment_check.json"), "w"), indent=1); log("sample", short, "problems", len(rows))
def stage_letters():
    sys.path.insert(0, C + "/sandbox"); import sandbox_pool
    W = int(os.environ.get("WORKERS", "56")); LET = {"pass": "p", "wrong_answer": "w", "runtime_error": "r", "timeout": "t", "worker_failed": "f"}; CAP = 4.0
    cls_of = lambda L: 1 if any(x != "p" for x in L[:3]) else (3 if all(x == "p" for x in L) else 2)
    rows = [json.loads(l) for l in open(A + "/reexec/problems.jsonl")]; jobs = []
    for r in rows:
        tests = [{"i": t["i"], "o": t["o"]} for t in r["tests"]]; tl = min(float(r["time_limit"]), CAP)
        for g in r["generated"]:
            if g["recorded_class"] != 0: jobs.append(((r["uid"], g["draw"]), g["code"], tests, tl))
    log("full runs", len(jobs)); res = {}
    with sandbox_pool.pool(W) as pool:
        for k, v in pool.imap_unordered(sandbox_pool.run_job, jobs, chunksize=1): res[k] = "".join(LET.get(x, "f") for x in v)
    tally = {c: collections.Counter() for c in range(4)}
    for r in rows:
        for g in r["generated"]:
            c = g["recorded_class"]; t = tally[c]; t["n"] += 1
            if c == 0: g["alps_letters"] = ""; continue
            L = res[(r["uid"], g["draw"])]; g["alps_letters"] = L; d = cls_of(L)
            if d == c: t["same"] += 1
            elif "t" in L: t["diff_with_t"] += 1
            else: t["diff_without_t"] += 1
            t["with_t_letter"] += ("t" in L); t["with_f_letter"] += ("f" in L)
    with open(A + "/reexec/problems.jsonl", "w") as f:
        for r in rows: f.write(json.dumps(r) + "\n")
    json.dump({"note": "full run without short circuit on ALPS in the committed bwrap sandbox, by the audit preparation on %s (before the freeze); class from the letters by the staged rule against the recorded class" % time.strftime("%Y-%m-%d"), "per_recorded_class": {str(c): dict(t) for c, t in tally.items()}}, open(A + "/reexec/alps_leg0_summary.json", "w"), indent=1)
    log("letters tally", {c: dict(t) for c, t in tally.items()})
for s in os.environ.get("STAGES", "copy,hashes,sample,letters").split(","): globals()["stage_" + s]()
log("finished")
