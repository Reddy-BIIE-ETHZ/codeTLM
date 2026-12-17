#!/usr/bin/env python3
"""P8 gate 31 copy of the gate 2 worker (lineages and draw offset from the queue root). Original: Gate 2. One worker per GPU. Claims tasks from a shared queue (a claim is an atomically created directory), generates, writes the task file and a done record.
A worker keeps its model loaded and prefers tasks of the same lineage. It stops claiming when the time left is shorter than the estimated task time.
Every program is stored with its lineage, model, temperature, top-p, draw index, new tokens, whether the token budget was hit, whether the statement was cut
and its share of the GPU seconds, so that the cost accounting can be built from the records.
    CUDA_VISIBLE_DEVICES=g python3 gen_worker.py ROOT DEADLINE_EPOCH
"""
import hashlib, json, os, re, sys, time, traceback
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

root, deadline = sys.argv[1], float(sys.argv[2])
L = json.load(open(os.path.join(root, "lineages.json"))); DRAW_OFFSET = int(os.environ.get("DRAW_OFFSET", "0"))
TOP_P, MAX_NEW, MAX_STMT = 0.95, 1024, 1500
for d in ("claims", "done", "out", "failed"):
    os.makedirs(os.path.join(root, d), exist_ok=True)
tasks = [json.loads(l) for l in open(root + "/tasks.jsonl")]
S = [json.loads(l) for l in open(root + "/statements.jsonl")]
host = os.uname().nodename + ":" + os.environ.get("CUDA_VISIBLE_DEVICES", "?")
cur, tok, model = None, None, None

skipped = set()

def claim(prefer):
    order = sorted(tasks, key=lambda t: (t["lineage"] != prefer,))
    for t in order:
        if t["id"] in skipped:
            continue
        if os.path.exists(os.path.join(root, "done", t["id"] + ".json")):
            continue
        try:
            os.mkdir(os.path.join(root, "claims", t["id"]))
        except FileExistsError:
            continue
        open(os.path.join(root, "claims", t["id"], "owner"), "w").write("%s %d" % (host, time.time()))
        return t
    return None

def load(lin):
    global cur, tok, model
    if cur == lin:
        return
    model = None; torch.cuda.empty_cache()
    c = L[lin]
    tok = AutoTokenizer.from_pretrained(c["model"]); tok.padding_side = "left"
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(c["model"], dtype=torch.bfloat16, attn_implementation="sdpa").to("cuda").eval()
    cur = lin

def prompt(lin, statement):
    c = L[lin]; task = statement.strip()
    if c["kind"] == "chat":
        msg = task + "\n\nWrite a Python 3 program that reads from standard input and writes to standard output. Reply with the code in a single ```python block."
        return tok.apply_chat_template([{"role": "user", "content": msg}], tokenize=False, add_generation_prompt=True)
    return "# Problem\n" + task + "\n\n# Solution in Python 3 (reads standard input, writes standard output)\n```python\n"

def code_of(lin, text):
    if L[lin]["kind"] == "chat":
        m = re.search(r"```(?:python|py)?\n(.*?)(?:```|$)", text, re.S)
        return m.group(1) if m else text
    return text.split("```")[0]

def cut(statement):
    ids = tok(statement, add_special_tokens=False)["input_ids"]
    if len(ids) <= MAX_STMT:
        return statement, False
    return tok.decode(ids[:MAX_STMT]), True

def run_chunk(t, chunk, extra):
    prompts = [prompt(t["lineage"], s) for s, _ in chunk for _ in range(t["k"])]
    enc = tok(prompts, return_tensors="pt", padding=True).to("cuda")
    try:
        torch.cuda.synchronize(); t0 = time.time()
        with torch.inference_mode():
            out = model.generate(**enc, do_sample=True, temperature=t["temperature"], top_p=TOP_P, max_new_tokens=MAX_NEW, pad_token_id=tok.pad_token_id, **extra)
        torch.cuda.synchronize(); dt = time.time() - t0
    except torch.OutOfMemoryError:
        del enc; torch.cuda.empty_cache()
        if len(chunk) == 1:
            raise
        h = len(chunk) // 2
        a, b = run_chunk(t, chunk[:h], extra), run_chunk(t, chunk[h:], extra)
        return a + b
    new = out[:, enc["input_ids"].shape[1]:]
    texts = tok.batch_decode(new, skip_special_tokens=True)
    counts = (new != tok.pad_token_id).sum(1).tolist()
    return [(texts[i], counts[i], dt / len(texts)) for i in range(len(texts))]

def run_task(t):
    load(t["lineage"]); c = L[t["lineage"]]
    seed = int(hashlib.blake2b(t["id"].encode(), digest_size=4).hexdigest(), 16)
    torch.manual_seed(seed)
    extra = {"stop_strings": ["```"], "tokenizer": tok} if c["kind"] == "base" else {}
    rows = [(cut(s["statement"]), s["uid"]) for s in S[t["start"]:t["end"]]]
    gpu_s, ntok, n = 0.0, 0, 0
    tmp = os.path.join(root, "out", t["id"] + ".jsonl.tmp")
    with open(tmp, "w") as f:
        for s in range(0, len(rows), c["ppb"]):
            chunk = rows[s:s + c["ppb"]]
            res = run_chunk(t, [(st, u) for (st, _), u in chunk], extra)
            for j, (text, cnt, share) in enumerate(res):
                (st, truncated), uid = chunk[j // t["k"]]
                f.write(json.dumps({"lineage": t["lineage"], "model": c["model"], "uid": uid, "temperature": t["temperature"], "top_p": TOP_P, "draw": DRAW_OFFSET + t["temp_index"] * t["k"] + j % t["k"],
                                    "code": code_of(t["lineage"], text), "new_tokens": cnt, "hit_budget": cnt >= MAX_NEW, "statement_cut": truncated, "gpu_s": round(share, 4), "task": t["id"]}) + "\n")
                gpu_s += share; ntok += cnt; n += 1
            f.flush()
    os.replace(tmp, os.path.join(root, "out", t["id"] + ".jsonl"))
    json.dump({"task": t["id"], "samples": n, "new_tokens": ntok, "gpu_seconds": round(gpu_s, 1), "host": host, "finished": time.time()}, open(os.path.join(root, "done", t["id"] + ".json"), "w"))

while True:
    t = claim(cur)
    if t is None:
        break
    est = (t["end"] - t["start"]) * t["k"] / L[t["lineage"]]["rate"] * 3600 * (1.4 if t["temp_index"] == 0 else 2.2) + (0 if cur == t["lineage"] else 400)
    if time.time() + est > deadline:
        import shutil
        shutil.rmtree(os.path.join(root, "claims", t["id"]), ignore_errors=True)  # release it; a shorter task may still fit
        skipped.add(t["id"])
        continue
    t0 = time.time()
    try:
        run_task(t)
        print("done", t["id"], "%.0f s" % (time.time() - t0), flush=True)
    except Exception:
        open(os.path.join(root, "failed", t["id"] + ".txt"), "w").write(traceback.format_exc())
        print("FAILED", t["id"], flush=True)
        cur = None; model = None; torch.cuda.empty_cache()
print("worker finished", host, flush=True)
