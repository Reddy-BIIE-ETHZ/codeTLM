#!/usr/bin/env python3
"""Gate 11 of package P3, step 1: the sample of scan-derived variants, with their codes rebuilt from the parents and the edit lists.

Rule (fixed in P3_PACKAGE.md, rules of the unattended run): for every parent, among the variants of the focused library of gate 5 (all arms, all levels) up to LIB_CAP surviving (pass every test) and up to LIB_CAP killed
variants, and among the single-token variants of the full-position scan of gate 4b up to SCAN_CAP surviving and SCAN_CAP killed, taken by the smallest blake2b hash of the variant identity. Parents of both roles of split v2 are
sampled; the role of the problem is written with every variant (training parents feed the training of the arms, held-out parents only the edit-tolerance evaluation).
Output in OUT_DIR: variants_NN.jsonl (uid, lineage, draw, code: the input format of gate8_extract.py; lineage and draw make the key unique), variants_meta.jsonl (no code), summary.json.
    python3 gate11_variants.py PARENTS GATE4_DMS GATE4_DMS_VERDICTS GATE5_VERDICTS SPLIT_V2 OUT_DIR [LIB_CAP] [SCAN_CAP]
"""
import collections, glob, hashlib, heapq, json, os, sys, time
parents_path, dms_dir, dmsv_dir, g5_dir, split_path, out = sys.argv[1:7]
LIB_CAP = int(sys.argv[7]) if len(sys.argv) > 7 else 30
SCAN_CAP = int(sys.argv[8]) if len(sys.argv) > 8 else 10
os.makedirs(out, exist_ok=True); t0 = time.time()
def log(*a): print("%.0f s" % (time.time() - t0), *a, flush=True)
H = lambda s: int(hashlib.blake2b(s.encode(), digest_size=8).hexdigest(), 16)
role = {u: s["role"] for u, s in json.load(open(split_path)).items()}
P = {}
for line in open(parents_path):
    p = json.loads(line); P["%s|%s|%d" % (p["uid"], p["lineage"], p["draw"])] = p
log("parents", len(P))

def keep(store, key, h, rec, cap):
    q = store[key]
    if len(q) < cap: heapq.heappush(q, (-h, rec))
    elif -q[0][0] > h: heapq.heapreplace(q, (-h, rec))

# gate 5: library variants
lib = collections.defaultdict(list); n5 = 0
for fn in sorted(glob.glob(g5_dir + "/g5*_verdicts_*.jsonl")):
    for line in open(fn):
        r = json.loads(line); n5 += 1; pid = r["pid"]
        if pid not in P: continue
        ok = set(r["v"]) == {"p"}; ident = "%s|%s|%d|%s" % (pid, r["arm"], r["k"], json.dumps(r["e"]))
        keep(lib, (pid, ok), H(ident), (r["e"], r["arm"], r["k"], r["full"], r["j"], fn.split("verdicts_")[0].split("/")[-1]), LIB_CAP)
log("gate 5 records", n5, "parents with library variants", len({k[0] for k in lib}))

# gate 4b: single-token variants
scan = collections.defaultdict(list); n4 = 0
for fn in sorted(glob.glob(dmsv_dir + "/dms_verdicts_*.jsonl")):
    for line in open(fn):
        r = json.loads(line); pid = r["pid"]
        if pid not in P: continue
        for p, vs in enumerate(r["pos"]):
            for a, v in enumerate(vs):
                n4 += 1; ok = set(v) == {"p"}
                keep(scan, (pid, ok), H("%s|%d|%d" % (pid, p, a)), (p, a), SCAN_CAP)
log("gate 4b alternatives", n4, "parents with scan variants", len({k[0] for k in scan}))

need = {k[0] for k in lib} | {k[0] for k in scan}
prop = {}
for fn in sorted(glob.glob(dms_dir + "/dms_*.jsonl")):
    for line in open(fn):
        v = json.loads(line)
        if v["pid"] in need and "positions" in v: prop[v["pid"]] = v["positions"]
log("proposals", len(prop))

def apply(code, edits):
    for s, e, r in sorted(edits, key=lambda x: -x[0]): code = code[:s] + r + code[e:]
    return code
NF = 8; files = [open("%s/variants_%02d.jsonl" % (out, i), "w") for i in range(NF)]; fm = open(out + "/variants_meta.jsonl", "w")
summ = collections.Counter(); n = collections.Counter(); skipped = 0
for pid in sorted(need):
    par = P[pid]; pos = prop.get(pid)
    if pos is None: skipped += 1; continue
    u = par["uid"]; rl = role.get(u, "none"); cnt = 0
    items = []
    for ok in (True, False):
        for _, rec in sorted(lib.get((pid, ok), []), key=lambda x: -x[0]):
            e, arm, k, full, j, stage = rec
            try: code = apply(par["code"], [(pos[p]["s"], pos[p]["e"], pos[p]["alts"][a]) for p, a in e])
            except (IndexError, KeyError): skipped += 1; continue
            items.append(("lib", ok, code, {"arm": arm, "k": k, "full": full, "j": j, "stage": stage, "n_edits": len(e)}))
        for _, rec in sorted(scan.get((pid, ok), []), key=lambda x: -x[0]):
            p, a = rec
            try: code = apply(par["code"], [(pos[p]["s"], pos[p]["e"], pos[p]["alts"][a])])
            except (IndexError, KeyError): skipped += 1; continue
            items.append(("scan", ok, code, {"arm": "", "k": 1, "full": False, "j": None, "stage": "g4b", "n_edits": 1, "pos": p, "alt": a}))
    for kind, ok, code, meta in items:
        lineage = "v%s_%s_%d" % (kind, par["lineage"], par["draw"]); draw = cnt; cnt += 1; key = "%s|%s|%d" % (u, lineage, draw)
        files[H(key) % NF].write(json.dumps({"uid": u, "lineage": lineage, "draw": draw, "code": code}) + "\n")
        fm.write(json.dumps({"key": key, "uid": u, "pid": pid, "kind": kind, "pass": ok, "role": rl, **meta}) + "\n")
        summ[(rl, kind, "pass" if ok else "fail")] += 1
for f in files: f.close()
fm.close()
json.dump({"%s|%s|%s" % k: v for k, v in sorted(summ.items())} | {"skipped": skipped, "parents": len(need), "LIB_CAP": LIB_CAP, "SCAN_CAP": SCAN_CAP}, open(out + "/summary.json", "w"), indent=1)
log("written", sum(summ.values()), "variants; skipped", skipped); print(json.dumps({"%s|%s|%s" % k: v for k, v in sorted(summ.items())}, indent=1))
