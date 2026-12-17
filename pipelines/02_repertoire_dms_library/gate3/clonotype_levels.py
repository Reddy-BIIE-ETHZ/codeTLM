#!/usr/bin/env python3
"""Gate 3, addendum. Clonotypes at three levels of abstraction, on the programs and verdicts of gate 2.

  token         token 3-grams of the program text (the level of gate 3)
  names         the same, with every name that is not a Python keyword or a built-in replaced by one symbol, so programs that differ only in variable and function names fall together
  syntax tree   3-grams of the preorder sequence of syntax-tree node types, which ignores names, constants and layout; programs that do not parse fall back to the `names` level
and the number of programs with a distinct syntax-tree sequence (exact structural clonotypes). Greedy leader clustering at 0.50, 0.70, 0.80 per problem, among all, passing and failing programs.
    python3 clonotype_levels.py QUEUE_DIR VERDICT_DIR OUT_DIR [LIMIT_PROBLEMS]
"""
import ast, builtins, collections, glob, json, keyword, os, re, sys
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gate3 import leaders, boot, TH

KEEP = set(keyword.kwlist) | set(dir(builtins))
def names_tokens(code):
    toks = re.findall(r"[A-Za-z_]\w*|\d+|\S", code)
    return ["N" if re.match(r"[A-Za-z_]", t) and t not in KEEP else t for t in toks]
def grams(toks, n=3):
    return frozenset(zip(*[toks[i:] for i in range(n)])) if len(toks) >= n else frozenset([tuple(toks)])
def tree_seq(code):
    try:
        return [type(n).__name__ for n in ast.walk(ast.parse(code))]
    except Exception:
        return None
def process(job):
    uid, progs = job
    A = [grams(re.findall(r"[A-Za-z_]\w*|\d+|\S", p[3])) for p in progs]
    B = [grams(names_tokens(p[3])) for p in progs]
    seqs = [tree_seq(p[3]) for p in progs]
    C = [grams(s) if s else B[i] for i, s in enumerate(seqs)]
    ok = [set(p[4]) == {"p"} for p in progs]
    idx = {"all": list(range(len(progs))), "pass": [i for i in range(len(progs)) if ok[i]], "fail": [i for i in range(len(progs)) if not ok[i]]}
    row = {"uid": uid, "n": len(progs), "levels": {}}
    for name, S in (("token", A), ("names", B), ("tree", C)):
        row["levels"][name] = {"%.2f" % t: {g: len(leaders([(i, S[i]) for i in ix], t)) for g, ix in idx.items()} for t in TH}
    row["exact_tree"] = {g: len({tuple(seqs[i]) for i in ix if seqs[i]}) for g, ix in idx.items()}
    row["parse_failures"] = sum(1 for s in seqs if s is None)
    return row

if __name__ == "__main__":
    queue, vdir, out = sys.argv[1:4]
    limit = int(sys.argv[4]) if len(sys.argv) > 4 else None
    os.makedirs(out, exist_ok=True)
    V = {}
    for fn in glob.glob(vdir + "/verdicts_*.jsonl"):
        for line in open(fn):
            r = json.loads(line); V[(r["uid"], r["lineage"], r["draw"])] = r["v"]
    by = collections.defaultdict(list)
    for fn in sorted(glob.glob(queue + "/out/*.jsonl")):
        for line in open(fn):
            s = json.loads(line)
            by[s["uid"]].append((s["lineage"], s["draw"], s["temperature"], s["code"], V[(s["uid"], s["lineage"], s["draw"])]))
    items = sorted(by.items())[:limit] if limit else sorted(by.items())
    print("problems", len(items), flush=True)
    with Pool(200) as pool:
        rows = pool.map(process, items, chunksize=4)
    with open(out + "/clonotype_levels.jsonl", "w") as f:
        for r in rows: f.write(json.dumps(r) + "\n")
    w = ["# Clonotypes at three levels of abstraction\n", "Problems: %d. Programs per problem: %.1f. Programs that did not parse: %d.\n" % (len(rows), sum(r["n"] for r in rows) / len(rows), sum(r["parse_failures"] for r in rows)),
         "Mean clonotypes per problem (95% interval over problems).\n", "| level | threshold | among all programs | among passing programs | among failing programs |\n|---|---|---|---|---|"]
    for lv in ("token", "names", "tree"):
        for t in TH:
            k = "%.2f" % t
            cells = []
            for g in ("all", "pass", "fail"):
                m, lo, hi = boot([float(r["levels"][lv][k][g]) for r in rows]); cells.append("%.2f (%.2f to %.2f)" % (m, lo, hi))
            w.append("| %s | %s | %s |" % (lv, k, " | ".join(cells)))
    cells = []
    for g in ("all", "pass", "fail"):
        m, lo, hi = boot([float(r["exact_tree"][g]) for r in rows]); cells.append("%.2f (%.2f to %.2f)" % (m, lo, hi))
    w.append("| syntax tree, exact sequence | identical | %s |" % " | ".join(cells))
    open(out + "/clonotype_levels.md", "w").write("\n".join(w) + "\n")
    print("\n".join(w))
