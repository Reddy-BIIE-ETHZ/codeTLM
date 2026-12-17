#!/usr/bin/env python3
"""Gate 4, step 1. Propose the variants of the scan for every parent.

Per parent: 12 positions in the program, one per equal slice of its eligible tokens, chosen at random with a seed from the parent id. At each position the
frozen code model (Qwen2.5-Coder-7B, the same prompt format as generation, program as the continuation, one forward pass per parent) ranks replacement tokens;
the 10 most likely alternatives that keep the program compilable are kept (kind `lm`). Typed operators add up to 40 variants (kind = operator name) with a declared effect:
const_inc, const_dec, cmp_flip, arith_swap, bool_swap, delete_line (declared `break`) and rename_local (declared `preserve`). At most 160 variants per parent.
A variant is stored as edits (start, end, replacement) against the parent code, so the program text is rebuilt where it is verified.
    CUDA_VISIBLE_DEVICES=g python3 scan_propose.py PARENTS.jsonl STATEMENTS.jsonl OUT.jsonl SHARD OF
"""
import hashlib, io, json, random, re, sys, tokenize
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

parents_path, stmts_path, out_path, shard, of = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
MODEL, POS, LM_PER_POS, TYPED_MAX, MAX_STMT = "Qwen/Qwen2.5-Coder-7B", 12, 10, 40, 1500
h = lambda s: int(hashlib.blake2b(s.encode(), digest_size=4).hexdigest(), 16)
tok = AutoTokenizer.from_pretrained(MODEL)
model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.bfloat16, attn_implementation="sdpa").to("cuda").eval()
S = {}
for line in open(stmts_path):
    r = json.loads(line); S[r["uid"]] = r["statement"]

def prefix_of(statement):
    ids = tok(statement.strip(), add_special_tokens=False)["input_ids"]
    st = statement.strip() if len(ids) <= MAX_STMT else tok.decode(ids[:MAX_STMT])
    return "# Problem\n" + st + "\n\n# Solution in Python 3 (reads standard input, writes standard output)\n```python\n"

def compiles(code):
    try:
        compile(code, "v.py", "exec"); return True
    except Exception:
        return False

def apply(code, edits):
    for s, e, r in sorted(edits, key=lambda x: -x[0]):
        code = code[:s] + r + code[e:]
    return code

def typed_variants(code, rnd):
    try:
        toks = list(tokenize.generate_tokens(io.StringIO(code).readline))
    except Exception:
        return []
    starts = [0]
    for l in code.split("\n"):
        starts.append(starts[-1] + len(l) + 1)
    off = lambda rc: starts[rc[0] - 1] + rc[1]
    sites = {k: [] for k in ("const_inc", "const_dec", "cmp_flip", "arith_swap", "bool_swap", "delete_line", "rename_local")}
    flip = {"<": "<=", "<=": "<", ">": ">=", ">=": ">", "==": "!=", "!=": "=="}
    sw = {"+": "-", "-": "+", "*": "+"}
    for k, t in enumerate(toks):
        s, e = off(t.start), off(t.end)
        if t.type == tokenize.NUMBER and re.fullmatch(r"\d+", t.string):
            sites["const_inc"].append([(s, e, str(int(t.string) + 1))]); sites["const_dec"].append([(s, e, str(int(t.string) - 1))])
        elif t.type == tokenize.OP and t.string in flip:
            sites["cmp_flip"].append([(s, e, flip[t.string])])
        elif t.type == tokenize.OP and t.string in sw:
            sites["arith_swap"].append([(s, e, sw[t.string])])
        elif t.type == tokenize.NAME and t.string in ("and", "or"):
            sites["bool_swap"].append([(s, e, "or" if t.string == "and" else "and")])
    lines = code.split("\n")
    for i, l in enumerate(lines):
        st = l.strip()
        if st and not st.startswith(("#", "def ", "class ", "import ", "from ", "else", "elif", "except", "finally", "try", "if ", "for ", "while ", "with ")) and st != "pass":
            ind = len(l) - len(l.lstrip())
            sites["delete_line"].append([(starts[i] + ind, starts[i] + len(l), "pass")])
    names = collections_counter = {}
    for k, t in enumerate(toks):
        if t.type == tokenize.NAME and t.string.isidentifier() and len(t.string) >= 2 and not __import__("keyword").iskeyword(t.string) and t.string not in dir(__builtins__):
            prev = toks[k - 1].string if k else ""
            if prev != ".":
                names.setdefault(t.string, []).append((off(t.start), off(t.end)))
    for n, occ in names.items():
        if len(occ) >= 2 and re.search(r"^\s*%s\s*=[^=]" % re.escape(n), code, re.M):
            sites["rename_local"].append([(s, e, n + "_x") for s, e in occ])
    out = []
    for kind, lst in sites.items():
        rnd.shuffle(lst)
        for edits in lst[:6]:
            out.append((kind, "preserve" if kind == "rename_local" else "break", edits))
    rnd.shuffle(out)
    return [v for v in out if compiles(apply(code, v[2]))][:TYPED_MAX]

done = 0
with open(out_path, "w") as f:
    for line in open(parents_path):
        p = json.loads(line)
        pid = "%s|%s|%d" % (p["uid"], p["lineage"], p["draw"])
        if h(pid) % of != shard:
            continue
        code, rnd = p["code"], random.Random(h(pid))
        pre = prefix_of(S[p["uid"]])
        enc = tok(pre + code, return_offsets_mapping=True, return_tensors="pt", truncation=True, max_length=4096)
        if enc["input_ids"].shape[1] >= 4096:
            f.write(json.dumps({"pid": pid, "skipped": "too long"}) + "\n"); continue
        offs = enc["offset_mapping"][0].tolist(); ids = enc["input_ids"][0].tolist()
        with torch.inference_mode():
            logits = model(input_ids=enc["input_ids"].to("cuda")).logits[0]
        elig = [i for i, (a, b) in enumerate(offs) if a >= len(pre) and i > 0 and code[a - len(pre):b - len(pre)].strip() != ""]
        if len(elig) > POS:
            bins = [elig[k * len(elig) // POS:(k + 1) * len(elig) // POS] for k in range(POS)]
            chosen = [rnd.choice(b) for b in bins if b]
        else:
            chosen = elig
        variants = []
        for pi, i in enumerate(chosen):
            a, b = offs[i][0] - len(pre), offs[i][1] - len(pre)
            orig = code[a:b]; lead = re.match(r"\s*", orig).group()
            top = torch.topk(logits[i - 1].float(), 60).indices.tolist()
            kept = 0
            for tid in top:
                if tid == ids[i]:
                    continue
                alt = tok.decode([tid])
                if alt.strip() == "" or alt.strip() == orig.strip():
                    continue
                repl = lead + alt.lstrip()
                if compiles(apply(code, [(a, b, repl)])):
                    variants.append(("lm", "unknown", pi, [(a, b, repl)])); kept += 1
                    if kept >= LM_PER_POS:
                        break
        for kind, declared, edits in typed_variants(code, rnd):
            variants.append((kind, declared, -1, edits))
        for n, (kind, declared, pi, edits) in enumerate(variants[:160]):
            f.write(json.dumps({"pid": pid, "i": n, "kind": kind, "declared": declared, "pos": pi, "edits": edits}) + "\n")
        done += 1
        if done % 200 == 0:
            print("parents", done, flush=True)
print("finished", done)
