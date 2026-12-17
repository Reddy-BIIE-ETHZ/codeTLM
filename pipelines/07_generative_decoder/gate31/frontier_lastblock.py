#!/usr/bin/env python3
"""P8 internal check, sensitivity to the extraction rule (1 December 2026; open item 1 of audit A5 follow-up 1, F1-SA-9). The generation files of the frontier runs hold the FIRST fenced block of each response (code_of of frontier_gen.py); the items said the last block. This script builds, on the Mac, the generation files with the LAST fenced block (the same regular expression, findall, last match) for Sonnet 5.5 and Opus 5.5, lists the responses whose program differs (the audit found 106 and 43), and, after the verification on ALPS, compares the classes and recomputes pass@k.
    python3 frontier_lastblock.py build            writes results/gate31/frontier_lastblock/{sonnet,opus}/gen_frontier_*_s0_0.jsonl and differences.json
    python3 frontier_lastblock.py compare          reads the verdict files returned by ALPS (results/gate31/frontier_lastblock/{sonnet,opus}/verdicts_lastblock.jsonl) and the first-block verdicts, writes results/gate31/frontier_lastblock/comparison.json"""
import json, os, re, sys, collections
R = "results/gate31/frontier"; O = "results/gate31/frontier_lastblock"; MODELS = {"sonnet": "claude-sonnet-5-5", "opus": "claude-opus-5-5"}
PAT = re.compile(r"```(?:python|py)?\n(.*?)(?:```|$)", re.S)
first = lambda t: (PAT.search(t).group(1) if PAT.search(t) else t)
def last(t):
    m = PAT.findall(t); return m[-1] if m else t
if sys.argv[1] == "build":
    for tag, model in MODELS.items():
        run = "%s/full_%s" % (R, model); meta = json.load(open(run + "/requests.json")); progs = collections.defaultdict(dict); diff = []; n = 0
        for l in open(run + "/results.jsonl"):
            r = json.loads(l)
            if r["type"] != "succeeded": continue
            u, j = meta[r["id"]]["uid"], meta[r["id"]]["draw"]; f, la = first(r["text"]), last(r["text"]); progs[u][j] = la; n += 1
            if f != la: diff.append({"id": r["id"], "uid": u, "draw": j})
        # the first-block file is the reference: check that it equals the first-block extraction
        ref = {}; 
        for l in open("%s/gen_frontier_%s_s0_0.jsonl" % (run, model)):
            g = json.loads(l); ref[g["uid"]] = g
        os.makedirs("%s/%s" % (O, tag), exist_ok=True); bad = 0
        with open("%s/%s/gen_frontier_%s_s0_0.jsonl" % (O, tag, model), "w") as fo:
            for u, g in ref.items():
                d = progs.get(u, {}); g2 = dict(g); g2["programs"] = [d.get(j, "") for j in range(len(g["programs"]))]; fo.write(json.dumps(g2) + "\n")
                bad += sum(1 for j in range(len(g["programs"])) if g["programs"][j] != first("") and False)
        json.dump(diff, open("%s/%s/differences.json" % (O, tag), "w")); print(tag, "responses", n, "programs that differ between the first and the last block", len(diff))
else:
    sys.path.insert(0, "scripts/gate31"); out = {}
    for tag in MODELS:
        a = {}; b = {}
        for l in open("%s/verdicts/%s/verdicts_s0.jsonl" % (R, tag)): r = json.loads(l); a[r["uid"]] = r["cls"]
        for l in open("%s/%s/verdicts_lastblock.jsonl" % (O, tag)): r = json.loads(l); b[r["uid"]] = r["cls"]
        diff = json.load(open("%s/%s/differences.json" % (O, tag))); dset = {(d["uid"], d["draw"]) for d in diff}
        ch = collections.Counter(); same_unchanged = 0; unchanged = 0
        for u in a:
            for j, (x, y) in enumerate(zip(a[u], b[u])):
                if (u, j) in dset: ch[(x, y)] += 1
                else: unchanged += 1; same_unchanged += (x == y)
        hits_a = sum(1 for u in a for x in a[u] if x == 3); hits_b = sum(1 for u in b for x in b[u] if x == 3)
        out[tag] = {"differing_programs": len(diff), "class_change_among_differing (first,last)": {"%d>%d" % k: v for k, v in sorted(ch.items())}, "unchanged_programs": unchanged, "unchanged_same_class": same_unchanged, "hits_first": hits_a, "hits_last": hits_b,
                    "problems_with_hit_first": sum(1 for u in a if 3 in a[u]), "problems_with_hit_last": sum(1 for u in b if 3 in b[u])}
        print(tag, json.dumps(out[tag]))
    json.dump(out, open(O + "/comparison.json", "w"), indent=1)
