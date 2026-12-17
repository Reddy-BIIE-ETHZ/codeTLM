#!/usr/bin/env python3
"""Gate 1, step 6. Strengthen the suites with new inputs whose expected outputs come from the reference programs, and measure the gain.

For every certified problem, candidate inputs are made from its own test inputs by changing integer tokens: one token by a small step,
two tokens swapped within a line, one token set to the largest integer seen in the input. A candidate becomes a new test when
every reference that passes the original suite (at most 5) exits normally within the time limit and all of them give the same
output tokens; that output is the expected output. Up to 20 new tests per problem. A new test is never accepted from a single
reference unless the problem has only one passing reference, and such tests are labelled `ref1`.
Gain: the mutants of the first reference that passed the original suite (same mutants as in controls.py) are run on the new tests only;
a mutant that fails a new test no longer survives.
    python3 strengthen.py PROBLEMS_FINAL.jsonl CONTROLS.jsonl OUT.jsonl WORKERS
"""
import hashlib, json, random, re, sys
sys.path.insert(0, "/path/to/codetlm_root/sandbox")
sys.path.insert(0, "/path/to/codetlm_root/gate1")
import sandbox_pool
from controls import mutants, seed

NEW, CAND = 20, 60
INT = re.compile(r"(?<![\d.])-?\d{1,18}(?![\d.])")  # integers of at most 18 digits, not parts of longer numbers or decimals

def candidates(tests, rnd):
    out, seen = [], {t["i"] for t in tests}
    pool = [t["i"] for t in tests if 0 < len(t["i"]) <= 20000]
    if not pool:
        return out
    for _ in range(CAND * 3):
        if len(out) >= CAND:
            break
        text = rnd.choice(pool)
        toks = list(INT.finditer(text))
        if len(toks) < 2:
            continue
        op = rnd.randrange(3)
        lines = text.split("\n")
        if op == 0:
            m = rnd.choice(toks[1:])
            v = int(m.group()) + rnd.choice([-3, -2, -1, 1, 2, 3])
            new = text[:m.start()] + str(v) + text[m.end():]
        elif op == 1:
            li = [i for i, l in enumerate(lines) if len(INT.findall(l)) >= 2]
            if not li:
                continue
            i = rnd.choice(li)
            ms = list(INT.finditer(lines[i]))
            a, b = rnd.sample(range(len(ms)), 2)
            parts = [m.group() for m in ms]
            parts[a], parts[b] = parts[b], parts[a]
            res, last = [], 0
            for m, p in zip(ms, parts):
                res.append(lines[i][last:m.start()] + p); last = m.end()
            lines[i] = "".join(res) + lines[i][last:]
            new = "\n".join(lines)
        else:
            top = max(int(m.group()) for m in toks[1:])
            m = rnd.choice(toks[1:])
            new = text[:m.start()] + str(top) + text[m.end():]
        if new not in seen:
            seen.add(new); out.append(new)
    return out

if __name__ == "__main__":
    src, ctl, out_path, workers = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
    C = {}
    for line in open(ctl):
        r = json.loads(line); C[r["uid"]] = r
    P = {}
    for line in open(src):
        r = json.loads(line)
        if r["certified"]:
            P[r["uid"]] = r
    good, cands, jobs = {}, {}, []
    for uid, r in P.items():
        c = C[uid]
        good[uid] = [i for i, x in enumerate(c["refs"]) if all(v == "pass" for v in x["verdicts"])]
        cands[uid] = candidates(r["tests"], random.Random(seed(uid, "strengthen")))
        for k, text in enumerate(cands[uid]):
            for i in good[uid]:
                jobs.append((("cand", uid, k, i), r["refs"][i], [{"i": text, "o": ""}], r["time_limit"], "text"))
    print("problems", len(P), "candidate runs", len(jobs), flush=True)
    res = {}
    with sandbox_pool.pool(workers) as pool:
        for n, (key, v) in enumerate(pool.imap_unordered(sandbox_pool.run_job, jobs, chunksize=8)):
            res[key] = v
            if n % 50000 == 0:
                print("candidate runs done", n, flush=True)
        new = {}
        for uid, r in P.items():
            acc = []
            for k, text in enumerate(cands[uid]):
                outs = [(res[("cand", uid, k, i)][0][0], res[("cand", uid, k, i)][1][0]) for i in good[uid]]
                if outs and all(v in ("wrong_answer", "pass") for v, _ in outs) and len({h for _, h in outs}) == 1 and outs[0][1].strip():
                    acc.append({"i": text, "o": outs[0][1], "src": "strengthened" if len(good[uid]) >= 2 else "strengthened_ref1", "refs_agreeing": len(outs)})
                if len(acc) >= NEW:
                    break
            new[uid] = acc
        mjobs = []
        for uid, r in P.items():
            if not new[uid]:
                continue
            ms = mutants(r["refs"][0], random.Random(seed(uid, "mutant")))
            for j, v in enumerate(C[uid]["mutants"]):
                if j < len(ms) and all(x == "pass" for x in v):
                    mjobs.append((("mutant", uid, j), ms[j], new[uid], r["time_limit"]))
        print("surviving mutants rerun on new tests", len(mjobs), flush=True)
        mres = dict(pool.imap_unordered(sandbox_pool.run_job, mjobs, chunksize=4))
    with open(out_path, "w") as f:
        for uid, r in P.items():
            c = C[uid]
            mt = len(c["mutants"]); surv0 = sum(all(x == "pass" for x in v) for v in c["mutants"])
            surv1 = sum(1 for j, v in enumerate(c["mutants"]) if all(x == "pass" for x in v) and ("mutant", uid, j) in mres and all(x == "pass" for x in mres[("mutant", uid, j)]))
            surv1 += sum(1 for j, v in enumerate(c["mutants"]) if all(x == "pass" for x in v) and ("mutant", uid, j) not in mres)
            f.write(json.dumps({"uid": uid, "n_tests": len(r["tests"]), "new_tests": new[uid], "mutants": mt, "survive_before": surv0, "survive_after": surv1, "refs_used": len(good[uid])}) + "\n")
    print("finished")
