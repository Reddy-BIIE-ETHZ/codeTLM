#!/usr/bin/env python3
"""Builds the re-execution sample of the A5 follow-up 1 (1 December 2026): BUNDLE/fu1/reexec/problems.jsonl in the schema of scripts/audit/leg0_fu1.py (a copy of leg0_p8.py).
Programs of three arms (matched Qwen2.5-Coder-7B, Sonnet 5.5, Opus 5.5) with their recorded staged class (0 does not compile or is empty, 1 rejected at the first 3 tests, 2 rejected later, 3 passes all): 100 programs per recorded
class, pooled over the arms, chosen by the smallest blake2b-4 of 'fu1leg0|arm|uid|index' among the distinct programs of a problem (fewer if a class has fewer in the pool). Tests: problems_gate1_all.jsonl (the whole suite in stored order).
    python3 build_reexec_fu1.py GATE1_PROBLEMS_JSONL OUT_DIR  QWEN_GEN=QWEN_VERDICTS  SONNET_GEN=SONNET_VERDICTS  OPUS_GEN=OPUS_VERDICTS   (arm names are taken from the order qwen, sonnet, opus)"""
import hashlib, json, os, sys
g1, outd = sys.argv[1:3]; pairs = [a.split("=", 1) for a in sys.argv[3:6]]; names = ["qwen7b_matched", "sonnet5.5", "opus5.5"]
H = lambda s: int.from_bytes(hashlib.blake2b(s.encode(), digest_size=4).digest(), "big")
cand = {c: [] for c in range(4)}; need = set()
for name, (genf, verf) in zip(names, pairs):
    ver = {}
    for l in open(verf): r = json.loads(l); ver[r["uid"]] = r["cls"]
    for l in open(genf):
        r = json.loads(l); cls = ver[r["uid"]]; assert len(cls) == len(r["programs"]), (name, r["uid"])
        seen = set()
        for i, (p, c) in enumerate(zip(r["programs"], cls)):
            if p in seen: continue
            seen.add(p); cand[c].append((H("fu1leg0|%s|%s|%d" % (name, r["uid"], i)), name, r["uid"], i, p, c)); need.add(r["uid"])
pick = {c: sorted(v)[:100] for c, v in cand.items()}
tests = {}
for l in open(g1):
    r = json.loads(l)
    if r["uid"] in need: tests[r["uid"]] = r
by = {}
for c, v in pick.items():
    for h, name, uid, i, p, cl in v: by.setdefault(uid, []).append({"lineage": name, "draw": i, "code": p, "recorded_class": cl, "class0_kind": ("empty" if not p.strip() else "syntax") if cl == 0 else "", "alps_letters": ""})
os.makedirs(outd, exist_ok=True)
with open(outd + "/problems.jsonl", "w") as f:
    for uid in sorted(by):
        t = tests[uid]; f.write(json.dumps({"uid": uid, "time_limit": t["time_limit"], "tests": [{"i": x["i"], "o": x["o"], "src": x.get("src", "")} if isinstance(x, dict) else {"i": x[0], "o": x[1], "src": ""} for x in t["tests"]], "generated": by[uid]}) + "\n")
print({c: len(v) for c, v in pick.items()}, "programs;", len(by), "problems")
