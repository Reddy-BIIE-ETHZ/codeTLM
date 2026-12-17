#!/usr/bin/env python3
"""A1 closure check: the not-equivalent share of the old 100-pair adjudication sample at 24 edits (bundle/reexec), split by the stage of gate 5 that produced each variant.
The reservoir of build_bundle_A1_adjud.py (N=100, ND=100, stage 3 included, Random(0)) is replayed over the bundle's gate 5 verdict originals; each slot gets the stage of its source file.
Each recorded pair is judged as in that script: usable fresh inputs are those where the parent passes or gives a wrong answer; not equivalent if on any of them the variant crashes, times out or prints another output.
    python3 a1_stage_split_24.py BUNDLE_DIR
"""
import collections, glob, gzip, json, math, os, random, sys
bd = sys.argv[1]
BINS = (2, 3, 4, 6, 8, 12, 16, 24); N = ND = 100
def wilson(k, n, z=1.96):
    if n == 0: return (0.0, 0.0)
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); r = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - r) / d, (c + r) / d)
rnd = random.Random(0); res_s = {}; seen = collections.Counter()
files = sorted(glob.glob(bd + "/originals/gate5_verdicts/g5*_verdicts_*.jsonl*"))
for fn in files:
    st = "s3" if "g5s3" in fn else "s2" if "g5s2" in fn else "s1"
    for line in (gzip.open(fn, "rt") if fn.endswith(".gz") else open(fn)):
        r = json.loads(line)
        if r["arm"] not in ("A", "D") or set(r["v"]) != {"p"}: continue
        b = "D" if r["arm"] == "D" else (r["k"] if (r["k"] in BINS and not r["full"]) else "full")
        cap = ND if b == "D" else N
        seen[b] += 1; rec = (r["pid"], st); res = res_s.setdefault(b, [])
        if len(res) < cap: res.append(rec)
        else:
            j = rnd.randrange(seen[b])
            if j < cap: res[j] = rec
print("verdict files", len(files), "seen at 24 edits", seen[24], "(bundle/reexec/adjudication_sample.json records 600602)")
slots = res_s[24]
print("stage of the 100 slots at 24 edits:", dict(collections.Counter(s for _, s in slots)))
cnt = collections.defaultdict(collections.Counter); mism = 0
for line in open(bd + "/reexec/adjudication_pairs.jsonl"):
    r = json.loads(line)
    if r["key"][0] != "24": continue
    pid, st = slots[r["key"][1]]
    if pid != r["pid"]: mism += 1
    vp, hp, vv, hv = r["parent_verdicts"], r["parent_output_hashes"], r["variant_verdicts"], r["variant_output_hashes"]
    us = [i for i in range(len(vp)) if vp[i] in ("pass", "wrong_answer")]
    if not us: cnt[st]["no usable"] += 1; continue
    ne = any(vv[i] in ("runtime_error", "timeout") or hv[i] != hp[i] for i in us)
    cnt[st]["ne" if ne else "eq"] += 1
print("parent identity mismatches between replayed slots and recorded pairs:", mism)
tot = collections.Counter()
for st in sorted(cnt):
    c = cnt[st]; n = c["ne"] + c["eq"]; tot.update(c); lo, hi = wilson(c["ne"], n)
    print("%s: not equivalent %d of %d = %.3f (95%% %.3f to %.3f); no usable input %d" % (st, c["ne"], n, c["ne"] / n if n else float("nan"), lo, hi, c["no usable"]))
for name, keys in (("stages 1 and 2", ("s1", "s2")), ("all", ("s1", "s2", "s3"))):
    ne = sum(cnt[k]["ne"] for k in keys); n = sum(cnt[k]["ne"] + cnt[k]["eq"] for k in keys); lo, hi = wilson(ne, n)
    print("%s: %d of %d = %.3f (95%% %.3f to %.3f); report value 708/2744 = 0.258 inside: %s" % (name, ne, n, ne / n, lo, hi, lo <= 708 / 2744 <= hi))
# independent units: parents and problems behind each stage's pairs
by = collections.defaultdict(lambda: collections.defaultdict(list))
for line in open(bd + "/reexec/adjudication_pairs.jsonl"):
    r = json.loads(line)
    if r["key"][0] != "24": continue
    pid, st = slots[r["key"][1]]
    vp, hp, vv, hv = r["parent_verdicts"], r["parent_output_hashes"], r["variant_verdicts"], r["variant_output_hashes"]
    us = [i for i in range(len(vp)) if vp[i] in ("pass", "wrong_answer")]
    if us: by[st][pid].append(int(any(vv[i] in ("runtime_error", "timeout") or hv[i] != hp[i] for i in us)))
for st in sorted(by):
    d = by[st]; print("%s: %d pairs from %d parents of %d problems; per-parent not-equivalent counts %s" % (st, sum(len(v) for v in d.values()), len(d), len({p.split("|")[0] for p in d}), sorted(("%d/%d" % (sum(v), len(v)) for v in d.values()), reverse=True)))
