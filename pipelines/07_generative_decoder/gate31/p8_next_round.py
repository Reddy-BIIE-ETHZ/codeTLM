#!/usr/bin/env python3
"""P8 gate 31, rounds 2 and later: the problems of the round and its task queue. A problem is read again while it has fewer than 3 audit-label hits (programs that pass every test of the full suite) from the earlier rounds
(lineages and decoder A), among the 7,204 hard and unsolved training problems of round 1. Writes the uid list and calls p8_make_tasks.py. No score of the TLM and no threshold on E enter the choice.
    python3 p8_next_round.py R"""
import collections, glob, json, os, subprocess, sys
R = int(sys.argv[1]); C = "/path/to/codetlm_root"; G = C + "/gate31"
uids = [json.loads(l)["uid"] for l in open(G + "/queue_r1/statements.jsonl")]; hits = collections.Counter()
for r in range(1, R):
    for d in (G + "/assay_r%d" % r, G + "/dechits_r%d/assay" % r):
        fn = d + "/labels.jsonl"
        if os.path.exists(fn):
            for l in open(fn):
                x = json.loads(l); hits[x["uid"]] += bool(x["audit"])
sel = [u for u in uids if hits[u] < 3]; os.makedirs(G + "/queue_r%d" % R, exist_ok=True)
json.dump(sel, open(G + "/queue_r%d/uids.json" % R, "w")); print("round", R, "problems", len(sel), "of", len(uids), flush=True)
env = dict(os.environ, UIDS=G + "/queue_r%d/uids.json" % R)
subprocess.check_call([sys.executable, G + "/p8_make_tasks.py", C + "/gate1/final/problems_gate1_all.jsonl", C + "/gate30/split_v3.json", G + "/queue_r%d" % R, "4"], env=env)
