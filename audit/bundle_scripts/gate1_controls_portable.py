#!/usr/bin/env python3
"""Verbatim copy of `seed`, `shuffled` and `mutants` of scripts/gate1/controls.py (the gate 1 controls), without the import of the ALPS sandbox that controls.py makes at load time,
so that Leg 0 can regenerate the shuffled-token negative control and the four mutants of a problem from the uid alone. Do not edit: the functions must stay identical to those of gate 1."""
import hashlib, io, random, re, tokenize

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
