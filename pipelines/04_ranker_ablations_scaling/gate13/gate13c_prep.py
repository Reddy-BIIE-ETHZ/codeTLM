#!/usr/bin/env python3
"""Gate 13c, step 1: the token kind of every single-token variant of the sample of gate 11 (decision 12 of P3_PACKAGE.md).
The kind is the lexical class of the text of the parent that the edit replaces (the span of the position in the proposals of gate 4b), in nine classes:
keyword, name, number, string, comparison operator, arithmetic or bitwise operator, assignment operator, punctuation, other.
    python3 gate13c_prep.py OUT_JSON
Reads: gate3/out/parents.jsonl, gate4/dms/dms_*.jsonl (positions), gate11/variants/variants_meta.jsonl (kind scan, with parent, position and alternative). Writes {variant key: kind} and OUT_JSON with suffix _summary.
"""
import collections, concurrent.futures as cf, glob, json, keyword, re, sys
C = "/path/to/codetlm_root"
CMP = {"<", ">", "<=", ">=", "==", "!=", "<>"}
ARITH = {"+", "-", "*", "/", "//", "%", "**", "@", "<<", ">>", "&", "|", "^", "~"}
PUNCT = set("()[]{},:.;") | {"->", "..."}
def token_kind(t):
    t = t.strip()
    if not t: return "other"
    if keyword.iskeyword(t): return "keyword"
    if re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", t): return "name"
    if re.fullmatch(r"(\d[\d_]*\.?[\d_]*([eE][+-]?\d+)?[jJ]?|\.\d[\d_]*([eE][+-]?\d+)?[jJ]?|0[xXoObB][0-9a-fA-F_]+)", t): return "number"
    if re.match(r"""^[rRbBuUfF]{0,2}(\"|')""", t): return "string"
    if t in CMP: return "comparison operator"
    if t in ARITH: return "arithmetic or bitwise operator"
    if t == ":=" or (t.endswith("=") and t[:-1] in ARITH | {""}) : return "assignment operator"
    if t in PUNCT: return "punctuation"
    return "other"
if __name__ == "__main__":
    out = sys.argv[1]
    meta = [json.loads(l) for l in open(C + "/gate11/variants/variants_meta.jsonl")]
    scan = [m for m in meta if m["kind"] == "scan"]; need = {m["pid"] for m in scan}
    print("scan variants", len(scan), "parents", len(need), flush=True)
    P = {}
    for line in open(C + "/gate3/out/parents.jsonl"):
        p = json.loads(line); k = "%s|%s|%d" % (p["uid"], p["lineage"], p["draw"])
        if k in need: P[k] = p["code"]
    def read(fn):
        o = {}
        for line in open(fn):
            v = json.loads(line)
            if v["pid"] in need and "positions" in v: o[v["pid"]] = [(p["s"], p["e"]) for p in v["positions"]]
        return o
    spans = {}
    with cf.ProcessPoolExecutor(32) as ex:
        for part in ex.map(read, sorted(glob.glob(C + "/gate4/dms/dms_*.jsonl"))): spans.update(part)
    kinds = {}; cnt = collections.Counter(); missing = 0
    for m in scan:
        try: s, e = spans[m["pid"]][m["pos"]]; k = token_kind(P[m["pid"]][s:e])
        except (KeyError, IndexError): missing += 1; continue
        kinds[m["key"]] = k; cnt[(m["role"], m["pass"], k)] += 1
    json.dump(kinds, open(out, "w"))
    summ = {"variants": len(kinds), "missing": missing, "by_role_pass_kind": {"%s|%s|%s" % k: v for k, v in sorted(cnt.items())}}
    json.dump(summ, open(out.replace(".json", "_summary.json"), "w"), indent=1)
    print(json.dumps(summ, indent=1)[:3000])
