#!/usr/bin/env python3
"""Generation throughput benchmark for one model lineage on one GPU.

For each batch size, generate completions for a fixed time budget and record samples per GPU hour, tokens per second,
mean new tokens and peak memory. The first completions are saved so that the verification benchmark has real programs.
"""
import argparse, json, random, re, time
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

ap = argparse.ArgumentParser()
ap.add_argument("--model", required=True)
ap.add_argument("--kind", choices=["base", "chat"], required=True)
ap.add_argument("--problems", required=True)
ap.add_argument("--batches", default="32,64,128")
ap.add_argument("--seconds-per-batch", type=int, default=480)
ap.add_argument("--max-new", type=int, default=1024)
ap.add_argument("--temperature", type=float, default=0.6)
ap.add_argument("--top-p", type=float, default=0.95)
ap.add_argument("--save", type=int, default=64)
ap.add_argument("--seed", type=int, default=0)
ap.add_argument("--out", required=True)
ap.add_argument("--samples", required=True)
a = ap.parse_args()
torch.manual_seed(a.seed)

tok = AutoTokenizer.from_pretrained(a.model)
tok.padding_side = "left"
if tok.pad_token is None:
    tok.pad_token = tok.eos_token
model = AutoModelForCausalLM.from_pretrained(a.model, torch_dtype=torch.bfloat16, attn_implementation="sdpa").to("cuda").eval()
problems = [json.loads(l) for l in open(a.problems)]
order = list(range(len(problems)))
random.Random(a.seed).shuffle(order)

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
results, saved, ptr = [], [], 0
for b in [int(x) for x in a.batches.split(",")]:
    torch.cuda.reset_peak_memory_stats()
    t_end, n, toks, gen_s, oom = time.time() + a.seconds_per_batch, 0, 0, 0.0, False
    while time.time() < t_end:
        idx = [order[(ptr + i) % len(order)] for i in range(b)]
        ptr += b
        enc = tok([prompt(problems[i]["statement"]) for i in idx], return_tensors="pt", padding=True, truncation=True, max_length=2048).to("cuda")
        torch.cuda.synchronize()
        t0 = time.time()
        try:
            with torch.inference_mode():
                out = model.generate(**enc, do_sample=True, temperature=a.temperature, top_p=a.top_p, max_new_tokens=a.max_new, pad_token_id=tok.pad_token_id, **extra)
        except torch.OutOfMemoryError:
            oom = True
            torch.cuda.empty_cache()
            break
        torch.cuda.synchronize()
        gen_s += time.time() - t0
        new = out[:, enc["input_ids"].shape[1]:]
        n += b
        toks += int((new != tok.pad_token_id).sum().item())
        if len(saved) < a.save:
            for j, text in enumerate(tok.batch_decode(new, skip_special_tokens=True)[: a.save - len(saved)]):
                saved.append({"id": problems[idx[j]]["id"], "model": a.model, "batch": b, "code": code_of(text)})
    results.append({"batch": b, "samples": n, "generation_seconds": round(gen_s, 1), "samples_per_gpu_hour": round(n / (gen_s / 3600), 1) if gen_s else None,
                    "tokens_per_second": round(toks / gen_s, 1) if gen_s else None, "mean_new_tokens": round(toks / n, 1) if n else None,
                    "peak_memory_gb": round(torch.cuda.max_memory_allocated() / 1e9, 1), "out_of_memory": oom})
    print(json.dumps(results[-1]), flush=True)
json.dump({"model": a.model, "kind": a.kind, "gpu": torch.cuda.get_device_name(0), "temperature": a.temperature, "top_p": a.top_p, "max_new_tokens": a.max_new, "results": results}, open(a.out, "w"), indent=1)
with open(a.samples, "w") as f:
    for s in saved:
        f.write(json.dumps(s) + "\n")
