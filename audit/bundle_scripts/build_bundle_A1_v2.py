#!/usr/bin/env python3
"""Audit bundle of A1, version 2: the additions decided at the review of the first audit (27 November 2026).
Starts from a copy of bundle version 1 (BUNDLE_V1 -> OUT) and adds:
  tables/gate4_variants.csv.gz        gate 4 (typed operators and sparse token scan): one row per variant, with operator, declared effect, position, number of edits and verdict string
  tables/position_patterns.csv.gz      gate 4b: one character per position: E essential with every alternative failing every test, e essential with some test passed, N neutral, I interface, U unclassified
  tables/gate5_by_failing_alone.csv    (already built after the first audit; copied if present)
  models/bge-base-en-v1.5/             the independent encoder's files, for the CPU re-embedding of Leg 2 (b)
  models/Qwen2.5-Coder-7B_config.json  the configuration of the TLM's encoder (layer count), not its weights
  calibration/bge_random_pairs.npz     2,000,000 random pairs of problems (numpy default_rng(0), a != b) with their bge cosine, so the calibration can be reproduced exactly
  jobs/sacct_P1.csv                    SLURM accounting of every codetlm job from 21 to 27 November 2026
  raw/RAW_DATA.md                      the raw downloads are not shipped (11 GB): their hashes and how to fetch them
    python3 build_bundle_A1_v2.py BUNDLE_V1 OUT
"""
import csv, glob, gzip, json, os, shutil, subprocess, sys, time
import numpy as np
C = "/path/to/codetlm_root"
v1, out = sys.argv[1:3]
t0 = time.time()
def log(*a): print("%.0f s" % (time.time() - t0), *a, flush=True)
if os.path.exists(out): shutil.rmtree(out)
shutil.copytree(v1, out)
for d in ("models", "calibration", "jobs", "raw"): os.makedirs(out + "/" + d, exist_ok=True)

# gate 4 variants with their verdicts
var = {}
for fn in sorted(glob.glob(C + "/gate4/variants/variants_*.jsonl")):
    for line in open(fn):
        r = json.loads(line); var[(r["pid"], int(r["i"]))] = (r["kind"], r["declared"], r.get("pos"), len(r.get("edits") or []))
n = miss = 0
with gzip.open(out + "/tables/gate4_variants.csv.gz", "wt", newline="") as f:
    w = csv.writer(f); w.writerow(["pid", "i", "kind", "declared", "pos", "n_edits", "verdict"])
    for fn in sorted(glob.glob(C + "/gate4/verdicts/*.jsonl")):
        for line in open(fn):
            r = json.loads(line); m = var.get((r["pid"], int(r["i"])))
            if m is None: miss += 1; m = ("", "", "", "")
            w.writerow([r["pid"], r["i"]] + list(m) + [r["v"]]); n += 1
log("gate4 variants with verdicts", n, "without a variant record", miss, "variant records", len(var))

# gate 4b per-position pattern
with gzip.open(out + "/tables/position_patterns.csv.gz", "wt", newline="") as f:
    w = csv.writer(f); w.writerow(["pid", "pattern"])
    for fn in sorted(glob.glob(C + "/gate4/dms_verdicts/dms_verdicts_*.jsonl")):
        for line in open(fn):
            r = json.loads(line); s = []
            for vs in r["pos"]:
                a = len(vs); p = sum(1 for v in vs if set(v) == {"p"})
                s.append("U" if a < 5 else ("E" if all("p" not in v for v in vs) else "e") if p == 0 else "N" if p == a else "I")
            w.writerow([r["pid"], "".join(s)])
log("position patterns")

x = C + "/audit_A1/extra_out2/tables/gate5_by_failing_alone.csv"
if os.path.exists(x): shutil.copy(x, out + "/tables/")

# models
snap = glob.glob(C + "/hf_cache/hub/models--BAAI--bge-base-en-v1.5/snapshots/*/")[0]
shutil.copytree(snap, out + "/models/bge-base-en-v1.5", symlinks=False)
q = glob.glob(C + "/hf_cache/hub/models--Qwen--Qwen2.5-Coder-7B/snapshots/*/config.json")[0]
shutil.copy(q, out + "/models/Qwen2.5-Coder-7B_config.json")
log("models")

# calibration with saved indices
E = np.load(C + "/gate6/out/embeddings_bge_fp16.npy").astype(np.float32); n = len(E)
rng = np.random.default_rng(0); a = rng.integers(0, n, 2_000_000); b = rng.integers(0, n, 2_000_000); k = a != b; a, b = a[k], b[k]
cos = (E[a] * E[b]).sum(1) / (np.linalg.norm(E[a], axis=1) * np.linalg.norm(E[b], axis=1))
np.savez_compressed(out + "/calibration/bge_random_pairs.npz", a=a.astype(np.int32), b=b.astype(np.int32), cos=cos.astype(np.float32))
pct = {q: float(np.percentile(cos, q)) for q in (50, 90, 99, 99.9)}
json.dump({"pairs": int(len(a)), "percentiles": pct, "rng": "numpy default_rng(0), integers(0, n, 2000000) twice, a != b"}, open(out + "/calibration/bge_random_pairs_summary.json", "w"), indent=1)
log("calibration", pct)

# job accounting
r = subprocess.run(["sacct", "-u", "<user>", "-S", "2026-11-21", "-E", "2026-11-27T23:59", "-X", "-P", "--format=JobID,JobName%60,Partition,NNodes,Elapsed,ElapsedRaw,State,Start,End,AllocTRES%120"], capture_output=True, text=True)
rows = [l for l in r.stdout.splitlines() if l.startswith("JobID") or "codetlm" in l]
open(out + "/jobs/sacct_P1.csv", "w").write("\n".join(rows) + "\n")
log("sacct rows", len(rows) - 1)

open(out + "/raw/RAW_DATA.md", "w").write("""# Raw downloads (not shipped)

APPS, TACO and CodeContests were downloaded on the login node of ALPS (scratch file system, `data/raw`, about 11 GB) with `scripts/gate1/download.py` (committed).
Their file names, sizes and sha256 hashes are in the repository at `results/gate1/data_manifest.json`. To audit the inclusion step from raw records: fetch the three datasets from the Hugging Face hub at the revisions in that manifest,
check every hash against the manifest, and re-run `scripts/gate1/` on them. The bundle does not contain the raw records, so this step is NOT AVAILABLE in an audit that uses the bundle alone.
""")
log("done")
