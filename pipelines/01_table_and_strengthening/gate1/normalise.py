#!/usr/bin/env python3
"""Gate 1, step 2. One common record per problem from APPS, TACO and CodeContests, with every inclusion rule recorded as a reason.

No problem is dropped here. A record carries `exclude`, a list of reasons, and later steps add reasons; the included set is
the records whose list is empty. The reasons applied in this step:
  not_stdio           the problem is call-based (function name or starter code) or reads or writes a named file
  too_few_tests       fewer than 3 usable tests after dropping tests with an input above 200,000 characters
  interactive         the statement describes an interactive judge
  special_judge_hint  the statement says that several answers are accepted or that a tolerance is allowed
  float_output        an expected output holds a decimal number, which an exact token comparison cannot judge
  no_statement        the statement is empty
Tests are kept in a fixed order: public tests first, then the others in the order of the source. At most 40 tests and
2 MB of test text are kept per problem, and at most 5 Python 3 reference programs of at most 20,000 characters.
    python3 normalise.py RAW_DIR OUT_DIR WORKERS
"""
import glob, hashlib, json, os, re, sys
from multiprocessing import Pool
import pyarrow.parquet as pq

MAX_TESTS, MAX_TEST_BYTES, MAX_IN, MAX_REFS, MAX_REF = 40, 2_000_000, 200_000, 5, 20_000
SPECIAL = re.compile("|".join([
    r"\bprint any\b", r"\boutput any\b", r"\bprint one of\b", r"\bany of (them|these|those|the (answers|solutions))\b", r"\bany valid\b", r"\bany possible (answer|solution|way)",
    r"\bany correct\b", r"\bany (such|suitable|appropriate)\b", r"\bin any order\b", r"\bif there (are|is) (multiple|several|more than one|many)\b", r"\bmultiple (valid |correct )?(answers|solutions)\b",
    r"\bseveral (valid |correct )?(answers|solutions)\b", r"\b(any|either) of (the )?(answers|solutions)\b", r"\babsolute (or relative )?error\b", r"\brelative error\b", r"\bprecision\b", r"\bwithin 10\^", r"\b10\s*\^\s*\{?\s*-\s*\d", r"\bchecker\b",
    r"\bspecial judge\b", r"\byou may print\b", r"\bmay be printed in any\b", r"\bprint (any|an arbitrary)\b", r"\barbitrary (answer|solution|order)\b"]), re.I)
INTERACTIVE = re.compile(r"\binteractive (problem|task|judge)|\bthis is an interactive\b|\binteraction\b|\bflush (the )?(output|stdout)|\bfflush\b|\bstdout\.flush\b", re.I)
FLOAT = re.compile(r"^[+-]?\d+\.\d+([eE][+-]?\d+)?$")
PY3 = 3  # CodeContests language enum: 1 Python 2, 2 C++, 3 Python 3, 4 Java

def clean_tests(pairs):
    out, total = [], 0
    for src, i, o in pairs:
        if not isinstance(i, str) or not isinstance(o, str) or len(i) > MAX_IN:
            continue
        if total + len(i) + len(o) > MAX_TEST_BYTES or len(out) >= MAX_TESTS:
            break
        out.append({"i": i, "o": o, "src": src})
        total += len(i) + len(o)
    return out

def as_text(x):
    if isinstance(x, list):
        return "\n".join(str(t) for t in x)
    return x if isinstance(x, str) else str(x)

def seconds(tl):
    if isinstance(tl, dict):
        tl = tl.get("seconds")
    if isinstance(tl, str):
        m = re.search(r"[\d.]+", tl)
        tl = float(m.group()) if m else None
    return float(min(max(tl, 1), 4)) if tl else 4.0

def finish(rec, tests, statement, raw_tests):
    ex = []
    if not (statement or "").strip():
        ex.append("no_statement")
    if len(tests) < 3:
        ex.append("too_few_tests")
    if INTERACTIVE.search(statement or ""):
        ex.append("interactive")
    if SPECIAL.search(statement or ""):
        ex.append("special_judge_hint")
    if any(FLOAT.match(tok) for t in tests for tok in t["o"].split()):
        ex.append("float_output")
    rec.update({"statement": statement, "tests": tests, "tests_available": raw_tests, "exclude": rec.get("exclude", []) + ex})
    return rec

def from_cc(r, split):
    ex = [] if not (r.get("input_file") or r.get("output_file")) else ["not_stdio"]
    pairs = []
    for key in ("public_tests", "private_tests", "generated_tests"):
        t = r.get(key) or {}
        pairs += [(key, i, o) for i, o in zip(t.get("input", []), t.get("output", []))]
    sol = r.get("solutions") or {}
    refs = [s for l, s in zip(sol.get("language", []), sol.get("solution", [])) if l == PY3 and len(s) <= MAX_REF][:MAX_REFS]
    rec = {"source": "code_contests", "name": r["name"], "split_src": split, "url": "", "difficulty": str(r.get("difficulty")), "cf_rating": r.get("cf_rating"), "time_limit": seconds(r.get("time_limit")), "refs": refs, "exclude": ex}
    return finish(rec, clean_tests(pairs), r.get("description"), len(pairs))

def from_json_source(r, source, split):
    try:
        io = json.loads(r["input_output"]) if r.get("input_output") else {}
    except Exception:
        io = {}
    ex = []
    if io.get("fn_name") or (r.get("starter_code") or "").strip():
        ex.append("not_stdio")
    ins, outs = io.get("inputs", []), io.get("outputs", [])
    pairs = [("tests", as_text(i), as_text(o)) for i, o in zip(ins, outs)]
    try:
        sols = json.loads(r["solutions"]) if r.get("solutions") else []
    except Exception:
        sols = []
    refs = [s for s in sols if isinstance(s, str) and len(s) <= MAX_REF][:MAX_REFS]
    name = r.get("name") or (r.get("url") or "") or str(r.get("id"))
    rec = {"source": source, "name": str(name), "split_src": split, "url": r.get("url") or "", "difficulty": str(r.get("difficulty")), "cf_rating": None, "time_limit": seconds(r.get("time_limit")), "refs": refs, "exclude": ex}
    return finish(rec, clean_tests(pairs), r.get("question"), len(pairs))

def process(job):
    path, out_dir = job
    base = os.path.basename(path)
    split = base.split("-")[0].split(".")[0]
    tag = os.path.basename(os.path.dirname(os.path.dirname(path) if os.path.basename(os.path.dirname(path)) in ("data", "ALL") else path))
    out = os.path.join(out_dir, "%s__%s.jsonl" % (tag, base.replace(".parquet", "").replace(".jsonl", "")))
    n = 0
    with open(out, "w") as f:
        if path.endswith(".jsonl"):
            for line in open(path):
                r = json.loads(line)
                rec = from_json_source(r, "apps", split)
                rec["uid"] = "apps:%s:%s" % (split, r.get("id"))
                f.write(json.dumps(rec) + "\n"); n += 1
        else:
            pf = pq.ParquetFile(path)
            source = "code_contests" if "code_contests" in path else "taco"
            k = 0
            for g in range(pf.metadata.num_row_groups):
                for r in pf.read_row_group(g).to_pylist():
                    rec = from_cc(r, split) if source == "code_contests" else from_json_source(r, "taco", split)
                    rec["uid"] = "%s:%s:%s:%d" % (source, split, base.split("-")[1], k)
                    k += 1
                    f.write(json.dumps(rec) + "\n"); n += 1
    return out, n

if __name__ == "__main__":
    raw, out_dir, workers = sys.argv[1], sys.argv[2], int(sys.argv[3])
    os.makedirs(out_dir, exist_ok=True)
    files = sorted(glob.glob(raw + "/deepmind__code_contests/data/*.parquet") + glob.glob(raw + "/BAAI__TACO/ALL/*.parquet") + glob.glob(raw + "/codeparrot__apps/*.jsonl"))
    with Pool(workers) as pool:
        res = pool.map(process, [(p, out_dir) for p in files], chunksize=1)
    print("files", len(res), "records", sum(n for _, n in res))
