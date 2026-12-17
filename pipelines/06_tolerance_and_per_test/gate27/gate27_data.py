#!/usr/bin/env python3
"""Gate 27 of package P6, step 1 (ALPS CPU): the per-test labels of the single-token variants of the gate 11 sample, and the test texts for feature extraction.
Writes OUT/labels.npz (key, pid, uid, role, pass, pos, alt, ntest, labels (n, 60): 0 pass, 1 fail, 2 padding), OUT/testmeta.json (uid -> [[len input, len output, source tag]]) and OUT/tests/tests_NN.jsonl (uid, lineage 'test', draw = test index, code = the test text), in the input format of gate8_extract.py.
    python3 gate27_data.py OUT_DIR"""
import glob, json, multiprocessing as mp, os, sys
import numpy as np
C = "/path/to/codetlm_root"; out = sys.argv[1]; os.makedirs(out + "/tests", exist_ok=True)
split = json.load(open(C + "/gate6/out_v2/split_v2.json"))
rows = []
for line in open(C + "/gate11/variants/variants_meta.jsonl"):
    r = json.loads(line)
    if r["kind"] == "scan": rows.append(r)
print("scan variants", len(rows), flush=True)
need = {}
for r in rows: need.setdefault(r["pid"], set()).add((r["pos"], r["alt"]))
def one(fn):
    got = {}
    for line in open(fn):
        r = json.loads(line); p = r["pid"]
        if p in need:
            for (pos, alt) in need[p]: got[(p, pos, alt)] = r["pos"][pos][alt]
    return got
if __name__ == "__main__":
    files = sorted(glob.glob(C + "/gate4/dms_verdicts/dms_verdicts_*.jsonl")); V = {}
    with mp.Pool(min(len(files), 64)) as p:
        for g in p.imap_unordered(one, files): V.update(g)
    print("verdict strings", len(V), "of", len(rows), flush=True); assert len(V) == len(rows)
    uids = sorted({r["uid"] for r in rows}); tests = {}; tm = {}
    for line in open(C + "/gate1/final/problems_gate1_all.jsonl"):
        r = json.loads(line)
        if r["uid"] in set(uids): tests[r["uid"]] = r["tests"][:60]
    assert len(tests) == len(uids)
    lab = np.full((len(rows), 60), 2, np.uint8); nt = np.zeros(len(rows), np.int16); mism = 0
    for i, r in enumerate(rows):
        v = V[(r["pid"], r["pos"], r["alt"])]; n = len(v); nt[i] = n
        if n != len(tests[r["uid"]]): mism += 1
        lab[i, :n] = [0 if c == "p" else 1 for c in v]
    print("verdict length differs from the number of tests in", mism, "variants", flush=True)
    srcflag = lambda s: 0 if s == "tests" else 1 if s == "public_tests" else 2
    fh = [open("%s/tests/tests_%02d.jsonl" % (out, k), "w") for k in range(8)]; n_t = 0
    for u in uids:
        tm[u] = []
        for i, t in enumerate(tests[u]):
            tm[u].append([len(t["i"]), len(t["o"]), srcflag(t["src"])]); txt = "input:\n%s\noutput:\n%s" % (t["i"][:6000], t["o"][:2000])
            fh[n_t % 8].write(json.dumps({"uid": u, "lineage": "test", "draw": i, "code": txt}) + "\n"); n_t += 1
    for f in fh: f.close()
    print("problems", len(uids), "tests", n_t, flush=True)
    np.savez_compressed(out + "/labels.npz", key=np.array([r["key"] for r in rows]), pid=np.array([r["pid"] for r in rows]), uid=np.array([r["uid"] for r in rows]), role=np.array([r["role"] == "heldout" for r in rows]),
                        passed=np.array([r["pass"] for r in rows]), pos=np.array([r["pos"] for r in rows], np.int32), alt=np.array([r["alt"] for r in rows], np.int32), ntest=nt, labels=lab, cluster=np.array([str(split[r["uid"]]["cluster"]) for r in rows]))
    json.dump(tm, open(out + "/testmeta.json", "w")); print("written")
