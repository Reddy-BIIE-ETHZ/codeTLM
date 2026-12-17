#!/usr/bin/env python3
"""Gate 23 of package P5, step 1 (on the Mac): the sample of problems, the control subset and the wrong-statement pairing, fixed before any judge is called.
Sample: the 300 pool problems (1,150 with a correct program among 112, results/gate19/pools.json) with the smallest blake2b-4 of `p5judge|uid`. Control subset: the first 100 of the sample.
Wrong statement: the same rule as gate 19 (another cluster, smallest blake2b-4 of `p5wrong|uid|other uid` over all 1,150 pool problems), so that the control pairs the same problems as the TLM control.
Programs of a problem: all 112 in pool order (nested subsets of 8, 16, 32, 64, 112); pool 16 is the first 16.
Writes results/gate23/sample.json and results/gate23/keys.json (the program keys and the uids whose statements are needed)."""
import hashlib, json
H4 = lambda x: int(hashlib.blake2b(x.encode(), digest_size=4).hexdigest(), 16)
pools = json.load(open("results/gate19/pools.json")); uids = [p["uid"] for p in pools]; cl = {p["uid"]: p["cluster"] for p in pools}
order = sorted(uids, key=lambda u: H4("p5judge|" + u)); sample = order[:300]; control = sample[:100]
wrong = {u: min((v for v in uids if cl[v] != cl[u]), key=lambda v: H4("p5wrong|%s|%s" % (u, v))) for u in control}
byu = {p["uid"]: p for p in pools}
json.dump({"sample": sample, "control": control, "wrong": wrong, "keys": {u: byu[u]["keys"] for u in sample}, "kind": {u: byu[u]["kind"] for u in sample}, "n_correct": {u: byu[u]["n_correct"] for u in sample}}, open("results/gate23/sample.json", "w"))
json.dump({"keys": sorted(k for u in sample for k in byu[u]["keys"]), "uids": sorted(set(sample) | set(wrong.values()))}, open("results/gate23/keys.json", "w"))
print("sample", len(sample), "control", len(control), "programs", sum(len(byu[u]["keys"]) for u in sample), "statements needed", len(set(sample) | set(wrong.values())))
print("pool problems in sample with a correct program among the first 16:", sum(1 for u in sample if any(k == "pass" for k in byu[u]["kind"][:16])))
