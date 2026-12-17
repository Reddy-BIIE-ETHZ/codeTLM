#!/usr/bin/env python3
"""P8 gate 31: the scans around the new positives (DEFINITIONS_P8.md, library design). Three steps.
  s1   REFS DMS_DIR OUT [N=200]   S1, the single-token scan: N substitutions per reference, drawn by the smallest blake2b hash among the (position, alternative) pairs proposed by the language model (dms_propose.py of gate 4b).
  s2   REFS DMS_DIR OUT S1_META S1_LABELS [N=100]   S2, the combinatorial library: N variants of 2 to 6 edits (k = 2 + i mod 5, fewer when the reference has fewer tolerated positions) built from the substitutions of S1
                                      that passed the training assay; references with fewer than 2 tolerated positions have no S2.
  cap  OUT S1_QUEUE S1_ASSAY S1_META S2_QUEUE S2_ASSAY S2_META [CAP_S1=10] [CAP_S2=15]   the sample that the models train on: per reference up to CAP passing and CAP failing variants of each kind (smallest hash), written in the formats
                                      read by p8_arms.py (variants_meta.jsonl) and p8_prep.py (out/*.jsonl and verdicts_train/*.jsonl).
REFS is a jsonl of {uid, lineage, draw, code}; a reference is identified by pid = uid|lineage|draw. The queue directories written by s1 and s2 have the gate 2 format (out/*.jsonl with uid, lineage, draw, code) for verify_gate2.py.
The scans are never made around problems of E: the references are programs of training problems."""
import collections, glob, hashlib, json, os, sys
mode = sys.argv[1]
H = lambda s: int(hashlib.blake2b(s.encode(), digest_size=8).hexdigest(), 16)
def apply(code, edits):
    for s, e, r in sorted(edits, key=lambda x: -x[0]): code = code[:s] + r + code[e:]
    return code
def compiles(c):
    try: compile(c, "v.py", "exec"); return True
    except BaseException: return False
def refs_of(path):
    R = {}
    for l in open(path):
        r = json.loads(l); R["%s|%s|%d" % (r["uid"], r["lineage"], r["draw"])] = r
    return R
def dms_iter(d, only=None):
    for fn in sorted(glob.glob(d + "/dms_*.jsonl")):
        for l in open(fn):
            v = json.loads(l)
            if "positions" in v and (only is None or v["pid"] in only): yield v
NF = 16
def writer(out, prefix):
    os.makedirs(out + "/out", exist_ok=True)
    return [open("%s/out/%s_%02d.jsonl" % (out, prefix, i), "w") for i in range(NF)]
if mode == "s1":
    refs, dms, out = refs_of(sys.argv[2]), sys.argv[3], sys.argv[4]; N = int(sys.argv[5]) if len(sys.argv) > 5 else 200
    fs = writer(out, "s1"); fm = open(out + "/meta.jsonl", "w"); nref = nv = 0; seen = set()
    for v in dms_iter(dms, refs):
        pid = v["pid"]; par = refs[pid]; pairs = sorted(((H("p8s1|%s|%d|%d" % (pid, p, a)), p, a) for p, pos in enumerate(v["positions"]) for a in range(len(pos["alts"]))))[:N]
        lineage = "s1_%s_%d" % (par["lineage"], par["draw"]); c = 0
        for _, p, a in pairs:
            pos = v["positions"][p]; code = apply(par["code"], [(pos["s"], pos["e"], pos["alts"][a])])
            key = "%s|%s|%d" % (par["uid"], lineage, c); fs[H(key) % NF].write(json.dumps({"uid": par["uid"], "lineage": lineage, "draw": c, "code": code}) + "\n")
            fm.write(json.dumps({"key": key, "uid": par["uid"], "pid": pid, "kind": "scan", "k": 1, "pos": p, "alt": a}) + "\n"); c += 1; nv += 1
        nref += 1; seen.add(pid)
    print("s1: references with proposals", nref, "of", len(refs), "variants", nv, flush=True)
    json.dump({"references": len(refs), "with_proposals": nref, "variants": nv, "N": N}, open(out + "/summary.json", "w"))
elif mode == "s2":
    refs, dms, out, s1meta, s1lab = refs_of(sys.argv[2]), sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6]; N = int(sys.argv[7]) if len(sys.argv) > 7 else 100
    ok = {}
    for l in open(s1lab):
        r = json.loads(l); ok["%s|%s|%d" % (r["uid"], r["lineage"], r["draw"])] = r["train"]
    tol = collections.defaultdict(lambda: collections.defaultdict(list))
    for l in open(s1meta):
        m = json.loads(l)
        if ok.get(m["key"]): tol[m["pid"]][m["pos"]].append(m["alt"])
    need = {pid for pid, t in tol.items() if len(t) >= 2}
    fs = writer(out, "s2"); fm = open(out + "/meta.jsonl", "w"); nref = nv = 0
    for v in dms_iter(dms, need):
        pid = v["pid"]; par = refs[pid]; t = tol[pid]; lineage = "s2_%s_%d" % (par["lineage"], par["draw"]); c = 0; got = set()
        for i in range(N):
            k = min(2 + i % 5, len(t)); ps = sorted(t, key=lambda p: H("p8s2|%s|%d|%d" % (pid, i, p)))[:k]
            edits = tuple(sorted((p, min(t[p], key=lambda a: H("p8s2a|%s|%d|%d|%d" % (pid, i, p, a)))) for p in ps))
            if edits in got: continue
            got.add(edits); code = apply(par["code"], [(v["positions"][p]["s"], v["positions"][p]["e"], v["positions"][p]["alts"][a]) for p, a in edits])
            if not compiles(code): continue
            key = "%s|%s|%d" % (par["uid"], lineage, c); fs[H(key) % NF].write(json.dumps({"uid": par["uid"], "lineage": lineage, "draw": c, "code": code}) + "\n")
            fm.write(json.dumps({"key": key, "uid": par["uid"], "pid": pid, "kind": "lib", "k": len(edits), "edits": [list(e) for e in edits]}) + "\n"); c += 1; nv += 1
        nref += 1
    print("s2: references with at least 2 tolerated positions", len(need), "processed", nref, "variants", nv, flush=True)
    json.dump({"references": len(refs), "with_tolerated_2": len(need), "variants": nv, "N": N}, open(out + "/summary.json", "w"))
elif mode == "cap":
    out, q1, a1, m1, q2, a2, m2 = sys.argv[2:9]; C1 = int(sys.argv[9]) if len(sys.argv) > 9 else 10; C2 = int(sys.argv[10]) if len(sys.argv) > 10 else 15
    os.makedirs(out + "/out", exist_ok=True); os.makedirs(out + "/verdicts_train", exist_ok=True)
    sel = {}                                   # key -> meta with pass
    for meta, assay, cap in ((m1, a1, C1), (m2, a2, C2)):
        lab = {}
        for l in open(assay + "/labels.jsonl"):
            r = json.loads(l); lab["%s|%s|%d" % (r["uid"], r["lineage"], r["draw"])] = r["train"]
        by = collections.defaultdict(list)
        for l in open(meta):
            m = json.loads(l)
            if m["key"] in lab: m["pass"] = lab[m["key"]]; by[(m["pid"], m["pass"])].append((H("p8cap|" + m["key"]), m))
        SET = os.environ.get("SCAN_SET")       # L: references of the lineages, D: references that are hits of decoder A
        for (pid, ok), lst in by.items():
            if SET and (pid.split("|")[1].startswith("decA_") != (SET == "D")): continue
            for _, m in sorted(lst, key=lambda x: x[0])[:cap]: sel[m["key"]] = m
    print("selected variants", len(sel), "passing", sum(m["pass"] for m in sel.values()), flush=True)
    with open(out + "/variants_meta.jsonl", "w") as fm:
        for k, m in sorted(sel.items()): fm.write(json.dumps({**m, "role": "train"}) + "\n")
    fo = [open("%s/out/variants_%02d.jsonl" % (out, i), "w") for i in range(NF)]; n = 0
    for q in (q1, q2):
        for fn in sorted(glob.glob(q + "/out/*.jsonl")):
            for l in open(fn):
                r = json.loads(l); k = "%s|%s|%d" % (r["uid"], r["lineage"], r["draw"])
                if k in sel: fo[H(k) % NF].write(l if l.endswith("\n") else l + "\n"); n += 1
    for f in fo: f.close()
    assert n == len(sel), (n, len(sel))
    fv = [open("%s/verdicts_train/verdicts_%02d.jsonl" % (out, i), "w") for i in range(NF)]
    for a in (a1, a2):
        for fn in sorted(glob.glob(a + "/verdicts_*.jsonl")):
            for l in open(fn):
                r = json.loads(l); k = "%s|%s|%d" % (r["uid"], r["lineage"], r["draw"])
                if k in sel: fv[H(k) % NF].write(l)
    for f in fv: f.close()
    json.dump({"selected": len(sel), "passing": sum(m["pass"] for m in sel.values()), "CAP_S1": C1, "CAP_S2": C2}, open(out + "/summary.json", "w"))
