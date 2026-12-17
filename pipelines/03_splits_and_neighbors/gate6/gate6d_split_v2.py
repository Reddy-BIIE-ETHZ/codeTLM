#!/usr/bin/env python3
"""Gate 6, split v2: remove the functional leakage found by gate 7 from the locked split.

A functional leak is a pair of a parent program on one side of the split and a problem on the other side where the program passes every test of that problem (gate 7 verdicts). The held-out problem of
such a pair moves, with the whole of its cluster, into training (clusters stay whole, as in the locked rule), and the check is repeated on the new split until no pair crosses. Nothing else changes: the
clusters, tau, the seed and the embeddings are those of the locked split, so leakage by the TLM encoder and by word Jaccard stays zero by construction. The leakage with the independent encoder is measured again.
    python3 gate6d_split_v2.py GATE6_OUT_DIR GATE7_VERDICT_DIR OUT_DIR
Writes split_v2.json, split_v2_sha256.txt, moved.json, functional_leakage_v2.json and report_v2.md.
"""
import collections, glob, hashlib, json, os, sys
import numpy as np

g6, g7, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
split = json.load(open(g6 + "/split.json"))
uids = json.load(open(g6 + "/uids.json"))
sha1 = hashlib.sha256(json.dumps(split, sort_keys=True).encode()).hexdigest()
assert sha1 == open(g6 + "/split_sha256.txt").read().strip(), "split.json does not match its recorded hash"

pairs = collections.Counter()      # (parent problem, target problem) -> number of passing programs
seen = 0
for fn in sorted(glob.glob(g7 + "/g7_verdicts_*.jsonl")):
    for line in open(fn):
        r = json.loads(line); seen += 1
        a = r["pid"].split("|")[0]
        if r["target"] != a and set(r["v"]) == {"p"}:
            pairs[(a, r["target"])] += 1
print("verdict rows", seen, "passing cross-problem pairs", len(pairs), flush=True)

clusters = collections.defaultdict(list)
for u, s in split.items(): clusters[s["cluster"]].append(u)
role = {u: s["role"] for u, s in split.items()}
role0 = dict(role)

def crossing(role):
    return [(a, b) for (a, b) in pairs if role[a] != role[b]]

moved, rounds = [], []
while True:
    cr = crossing(role)
    rounds.append(len(cr))
    if not cr: break
    held = {x for a, b in cr for x in (a, b) if role[x] == "heldout"}
    cids = sorted({split[x]["cluster"] for x in held})
    for c in cids:
        for u in clusters[c]:
            if role[u] == "heldout":
                role[u] = "train"; moved.append(u)
    print("round: crossing pairs", len(cr), "held-out problems flagged", len(held), "clusters moved", len(cids), flush=True)

flag0 = {x for (a, b) in pairs if role0[a] != role0[b] for x in (a, b) if role0[x] == "heldout"}
split2 = {u: {"cluster": s["cluster"], "role": role[u]} for u, s in split.items()}
blob = json.dumps(split2, sort_keys=True).encode()
sha2 = hashlib.sha256(blob).hexdigest()
open(out + "/split_v2.json", "wb").write(blob)
open(out + "/split_v2_sha256.txt", "w").write(sha2 + "\n")
json.dump({"flagged_in_v1": sorted(flag0), "moved": sorted(moved), "rounds_crossing_pairs": rounds, "v1_sha256": sha1, "v2_sha256": sha2}, open(out + "/moved.json", "w"), indent=1)

n_held1 = sum(1 for r in role0.values() if r == "heldout"); n_held2 = sum(1 for r in role.values() if r == "heldout")
# independent encoder, recomputed for the new split
E = np.load(g6 + "/embeddings_bge_fp16.npy").astype(np.float32)
idx = {u: i for i, u in enumerate(uids)}
res = {}
for name, rl in (("v1", role0), ("v2", role)):
    h = np.array([rl[u] == "heldout" for u in uids]); mx = (E[h] @ E[~h].T).max(1)
    res[name] = {t: float((mx >= t).mean()) for t in (0.95, 0.92, 0.90, 0.88, 0.86, 0.85)}
fl = {"pairs_crossing_v1": len(crossing(role0)), "pairs_crossing_v2": len(crossing(role)), "flagged_heldout_problems_v1": len(flag0),
      "moved_problems": len(moved), "moved_clusters": len({split[u]["cluster"] for u in moved}), "heldout_v1": n_held1, "heldout_v2": n_held2, "bge_leakage": res}
json.dump(fl, open(out + "/functional_leakage_v2.json", "w"), indent=1)
w = ["# Gate 6: split v2, functional leakage removed\n",
     "Rule: a held-out problem that is passed by a training program, or whose parent program passes a training problem, moves with its whole cluster into training; the check repeats until no pair crosses.\n",
     "| Item | Value |\n|---|---|",
     "| Passing cross-problem pairs in the gate 7 verdicts | %d |" % len(pairs),
     "| Pairs that crossed the v1 split | %d |" % fl["pairs_crossing_v1"],
     "| Held-out problems flagged in v1 | %d |" % len(flag0),
     "| Problems moved to training (whole clusters) | %d in %d clusters |" % (len(moved), fl["moved_clusters"]),
     "| Rounds (crossing pairs at the start of each round) | %s |" % ", ".join(map(str, rounds)),
     "| Held out in v1, in v2 | %d (%.4f), %d (%.4f) of %d |" % (n_held1, n_held1 / len(role), n_held2, n_held2 / len(role), len(role)),
     "| Pairs crossing the v2 split | %d |" % fl["pairs_crossing_v2"],
     "| sha256 of v1, of v2 | `%s`, `%s` |" % (sha1, sha2), "",
     "Share of held-out problems with a training neighbour at or above a bge-base-en-v1.5 cosine (independent encoder), v1 then v2:\n",
     "| cosine | v1 | v2 |\n|---|---|---|"]
for t in (0.95, 0.92, 0.90, 0.88, 0.86, 0.85):
    w.append("| %.2f | %.4f | %.4f |" % (t, res["v1"][t], res["v2"][t]))
open(out + "/report_v2.md", "w").write("\n".join(w) + "\n")
print("\n".join(w))
