#!/usr/bin/env python3
"""Gate 1, step 4. Controls of the verifier, run in the sandbox on every deduplicated problem that has Python 3 reference programs.

For each problem:
  positive control   every reference program on every test, with the hash of each output
  determinism        the first reference run a second time; the output hashes must agree
  negative control A  the first reference with its tokens shuffled (the harness must report failure)
  negative control B  four mutants of the first reference, made by deleting a line, changing an integer constant by one,
                      or flipping a comparison; a mutant that passes every test is either equivalent to the reference or
                      shows that the suite cannot tell it apart, and the share of such mutants is the false-pass rate of the suite
Writes controls.jsonl, one row per problem. Mutants use a fixed seed derived from the uid, so a rerun gives the same mutants.
    python3 controls.py PROBLEMS.jsonl OUT.jsonl WORKERS
"""
import hashlib, io, json, random, re, sys, tokenize
sys.path.insert(0, "/path/to/codetlm_root/sandbox")
import sandbox_pool

def seed(uid, tag):
    return int(hashlib.blake2b((uid + tag).encode(), digest_size=4).hexdigest(), 16)

def shuffled(code, rnd):
    try:
        toks = [t for t in tokenize.generate_tokens(io.StringIO(code).readline) if t.type in (tokenize.NAME, tokenize.OP, tokenize.NUMBER, tokenize.STRING)]
    except Exception:
        return None
    s = [t.string for t in toks]
    rnd.shuffle(s)
    return " ".join(s)

def mutants(code, rnd, k=4):
    out, lines = [], code.split("\n")
    body = [i for i, l in enumerate(lines) if l.strip() and not l.strip().startswith("#")]
    for n in range(k * 3):
        if len(out) >= k or not body:
            break
        kind = n % 3
        if kind == 0:
            i = rnd.choice(body)
            m = lines[:i] + lines[i + 1:]
        elif kind == 1:
            cands = [(i, mm) for i in body for mm in re.finditer(r"(?<![\w.'\"])\d+(?![\w.'\"])", lines[i])]
            if not cands:
                continue
            i, mm = rnd.choice(cands)
            m = list(lines); m[i] = lines[i][:mm.start()] + str(int(mm.group()) + rnd.choice([-1, 1])) + lines[i][mm.end():]
        else:
            cands = [(i, mm) for i in body for mm in re.finditer(r"<=|>=|<|>", lines[i])]
            if not cands:
                continue
            i, mm = rnd.choice(cands)
            flip = {"<": "<=", "<=": "<", ">": ">=", ">=": ">"}[mm.group()]
            m = list(lines); m[i] = lines[i][:mm.start()] + flip + lines[i][mm.end():]
        text = "\n".join(m)
        if text != code and text not in out:
            out.append(text)
    return out

if __name__ == "__main__":
    src, out_path, workers = sys.argv[1], sys.argv[2], int(sys.argv[3])
    P = {}
    for line in open(src):
        r = json.loads(line)
        P[r["uid"]] = r
    jobs = []
    for uid, r in P.items():
        if not r["refs"]:
            continue
        tests, tl = r["tests"], r["time_limit"]
        for i, ref in enumerate(r["refs"]):
            jobs.append((("ref", uid, i), ref, tests, tl, True))
        jobs.append((("det", uid, 0), r["refs"][0], tests, tl, True))
        rnd = random.Random(seed(uid, "shuffle"))
        sh = shuffled(r["refs"][0], rnd)
        if sh:
            jobs.append((("shuffle", uid, 0), sh, tests, tl, False))
        for j, m in enumerate(mutants(r["refs"][0], random.Random(seed(uid, "mutant")))):
            jobs.append((("mutant", uid, j), m, tests, tl, False))
    print("problems with references", len({k[1] for k, *_ in jobs}), "jobs", len(jobs), flush=True)
    res = {}
    with sandbox_pool.pool(workers) as pool:
        for n, (key, v) in enumerate(pool.imap_unordered(sandbox_pool.run_job, jobs, chunksize=4)):
            res[key] = v
            if n % 5000 == 0:
                print("done", n, flush=True)
    with open(out_path, "w") as f:
        for uid, r in P.items():
            if not r["refs"]:
                continue
            row = {"uid": uid, "source": r["source"], "n_tests": len(r["tests"]), "test_sources": sorted({t["src"] for t in r["tests"]}), "n_refs": len(r["refs"]), "refs": [], "mutants": [], "shuffle": None}
            for i in range(len(r["refs"])):
                v, h = res[("ref", uid, i)]
                row["refs"].append({"verdicts": v, "hashes": h})
            v, h = res[("det", uid, 0)]
            row["det_same_hashes"] = h == row["refs"][0]["hashes"] and v == row["refs"][0]["verdicts"]
            if ("shuffle", uid, 0) in res:
                row["shuffle"] = res[("shuffle", uid, 0)]
            row["mutants"] = [res[k] for k in sorted(k for k in res if k[0] == "mutant" and k[1] == uid)]
            f.write(json.dumps(row) + "\n")
    print("finished")
