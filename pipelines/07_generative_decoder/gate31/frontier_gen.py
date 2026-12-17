#!/usr/bin/env python3
"""P8 internal check (1 December 2026), on the Mac: generation of programs by a frontier model for the 460 problems of E, 16 samples per problem, through the Message Batches API.
The prompt is that of the chat generators of gate 2 (statement, then 'Write a Python 3 program that reads from standard input and writes to standard output. Reply with the code in a single ```python block.'), with no cut of the statement; effort low; the sampling parameters are the model's default.
Usage: frontier_gen.py MODE MODEL     MODE cal (first 5 problems x 4 samples) | full (460 x 16);  MODEL claude-sonnet-5-5 | claude-opus-5-5
Writes results/gate31/frontier/{mode}_{model}/ (requests map, batch ids, results.jsonl, gen_frontier_{model}_s0_0.jsonl in the format of gate29_verify.py). Resumable: batch ids are saved at submission."""
import json, os, re, sys, time, collections
import anthropic
mode, model = sys.argv[1:3]
E = json.load(open("results/gate31/scaling/E_strata.json")); uids = [u for s in E for u in E[s]]
S = {}
for l in open("../audit_workspace_A4/bundle/statements/statements.jsonl"):
    r = json.loads(l); S[r["uid"]] = r["statement"]
NS, K = (5, 4) if mode == "cal" else (len(uids), 16)
reqs = [(u, j) for u in uids[:NS] for j in range(K)]
INSTR = "\n\nWrite a Python 3 program that reads from standard input and writes to standard output. Reply with the code in a single ```python block."
run = "results/gate31/frontier/%s_%s" % (mode, model); os.makedirs(run, exist_ok=True)
cid = lambda i: "r%06d" % i
json.dump({cid(i): {"uid": r[0], "draw": r[1]} for i, r in enumerate(reqs)}, open(run + "/requests.json", "w"))
client = anthropic.Anthropic(max_retries=4); ids_fn = run + "/batch_ids.json"
if os.path.exists(ids_fn): ids = json.load(open(ids_fn))
else:
    batch = [{"custom_id": cid(i), "params": {"model": model, "max_tokens": 8000, "output_config": {"effort": "low"},
              "messages": [{"role": "user", "content": S[reqs[i][0]].strip() + INSTR}]}} for i in range(len(reqs))]
    b = client.messages.batches.create(requests=batch); ids = [b.id]; json.dump(ids, open(ids_fn, "w")); print("submitted", b.id, len(batch), flush=True)
while True:
    st = [client.messages.batches.retrieve(i) for i in ids]
    print(time.strftime("%H:%M:%S"), [(b.processing_status, str(b.request_counts)) for b in st], flush=True)
    if all(b.processing_status == "ended" for b in st): break
    time.sleep(30)
meta = json.load(open(run + "/requests.json")); n = collections.Counter(); by = collections.defaultdict(dict); tin = tout = 0
def code_of(text):
    m = re.search(r"```(?:python|py)?\n(.*?)(?:```|$)", text, re.S); return m.group(1) if m else text
with open(run + "/results.jsonl", "w") as f:
    for i in ids:
        for r in client.messages.batches.results(i):
            n[r.result.type] += 1; rec = {"id": r.custom_id, "type": r.result.type}
            if r.result.type == "succeeded":
                m = r.result.message; text = "".join(b.text for b in m.content if b.type == "text")
                rec.update({"text": text, "stop": m.stop_reason, "in": m.usage.input_tokens, "out": m.usage.output_tokens}); tin += m.usage.input_tokens; tout += m.usage.output_tokens
                by[meta[r.custom_id]["uid"]][meta[r.custom_id]["draw"]] = (code_of(text), m.usage.output_tokens, m.stop_reason)
            else: rec["error"] = str(getattr(r.result, "error", ""))[:300]
            f.write(json.dumps(rec) + "\n")
with open(run + "/gen_frontier_%s_s0_0.jsonl" % model, "w") as f:
    for u in uids[:NS]:
        d = by.get(u, {}); f.write(json.dumps({"uid": u, "pop": "E", "seed": 0, "programs": [d[j][0] if j in d else "" for j in range(K)], "ntok": [d[j][1] if j in d else 0 for j in range(K)], "stop": [d[j][2] if j in d else "missing" for j in range(K)]}) + "\n")
print("results", dict(n), "input tokens", tin, "output tokens", tout, "mean per call in %.0f out %.0f" % (tin / max(sum(n.values()), 1), tout / max(sum(n.values()), 1)), "written to", run)
