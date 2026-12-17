#!/usr/bin/env python3
"""Lineage screen: k samples per problem for one lineage on one GPU, with the cost recorded per batch.
Writes one jsonl line per sample (lineage, problem id, sample index, code, new tokens, whether the budget was hit) and a summary
with GPU seconds and tokens, for the cost accounting.
"""
import argparse, json, random, re, time
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

ap = argparse.ArgumentParser()
ap.add_argument("--lineage", required=True)
ap.add_argument("--model", required=True)
ap.add_argument("--kind", choices=["base", "chat"], required=True)
ap.add_argument("--problems", required=True)
ap.add_argument("--k", type=int, default=8)
ap.add_argument("--problems-per-batch", type=int, default=8)
ap.add_argument("--max-new", type=int, default=1024)
ap.add_argument("--temperature", type=float, default=0.6)
ap.add_argument("--top-p", type=float, default=0.95)
ap.add_argument("--seed", type=int, default=0)
ap.add_argument("--out", required=True)
ap.add_argument("--summary", required=True)
a = ap.parse_args()
torch.manual_seed(a.seed)

tok = AutoTokenizer.from_pretrained(a.model)
tok.padding_side = "left"
if tok.pad_token is None:
    tok.pad_token = tok.eos_token
model = AutoModelForCausalLM.from_pretrained(a.model, dtype=torch.bfloat16, attn_implementation="sdpa").to("cuda").eval()
problems = [json.loads(l) for l in open(a.problems)]

def prompt(statement):
    task = statement.strip()
    if a.kind == "chat":
        msg = task + "\n\nWrite a Python 3 program that reads from standard input and writes to standard output. Reply with the code in a single ```python block."
        return tok.apply_chat_template([{"role": "user", "content": msg}], tokenize=False, add_generation_prompt=True)
    return "# Problem\n" + task + "\n\n# Solution in Python 3 (reads standard input, writes standard output)\n```python\n"

def code_of(text):
    if a.kind == "chat":
        m = re.search(r"```(?:python|py)?\n(.*?)(?:```|$)", text, re.S)
        return m.group(1) if m else text
    return text.split("```")[0]

extra = {"stop_strings": ["```"], "tokenizer": tok} if a.kind == "base" else {}

def run_chunk(chunk):
    """Generate k samples for each problem in the chunk; on out-of-memory, split the chunk and retry."""
    prompts = [prompt(p["statement"]) for p in chunk for _ in range(a.k)]
    enc = tok(prompts, return_tensors="pt", padding=True, truncation=True, max_length=2048).to("cuda")
    try:
        torch.cuda.synchronize()
        t0 = time.time()
        with torch.inference_mode():
            out = model.generate(**enc, do_sample=True, temperature=a.temperature, top_p=a.top_p, max_new_tokens=a.max_new, pad_token_id=tok.pad_token_id, **extra)
        torch.cuda.synchronize()
        dt = time.time() - t0
    except torch.OutOfMemoryError:
        del enc
        torch.cuda.empty_cache()
        if len(chunk) == 1:
            raise
        h = len(chunk) // 2
        t1, c1, d1 = run_chunk(chunk[:h])
        t2, c2, d2 = run_chunk(chunk[h:])
        return t1 + t2, c1 + c2, d1 + d2
    new = out[:, enc["input_ids"].shape[1]:]
    return tok.batch_decode(new, skip_special_tokens=True), (new != tok.pad_token_id).sum(1).tolist(), dt

gen_s, new_tokens, n, t_start = 0.0, 0, 0, time.time()
with open(a.out, "w") as f:
    for s in range(0, len(problems), a.problems_per_batch):
        chunk = problems[s: s + a.problems_per_batch]
        texts, counts, dt = run_chunk(chunk)
        gen_s += dt
        for j, text in enumerate(texts):
            p = chunk[j // a.k]
            f.write(json.dumps({"lineage": a.lineage, "id": p["id"], "sample": j % a.k, "code": code_of(text), "new_tokens": counts[j], "hit_budget": counts[j] >= a.max_new}) + "\n")
        n += len(texts)
        new_tokens += sum(counts)
        f.flush()
        print("problems %d / %d, samples %d, GPU seconds %.0f" % (min(s + a.problems_per_batch, len(problems)), len(problems), n, gen_s), flush=True)
json.dump({"lineage": a.lineage, "model": a.model, "kind": a.kind, "gpu": torch.cuda.get_device_name(0), "samples": n, "new_tokens": new_tokens,
           "generation_gpu_seconds": round(gen_s, 1), "wall_seconds": round(time.time() - t_start, 1), "samples_per_gpu_hour": round(n / (gen_s / 3600), 1),
           "temperature": a.temperature, "top_p": a.top_p, "max_new_tokens": a.max_new, "k": a.k}, open(a.summary, "w"), indent=1)
