#!/usr/bin/env python3
"""Gate 30 (Mac): programs from the Claude models through the Message Batches API, with the prompt and settings of docs/packages/P8_recursive_sdml/DEFINITIONS_P8.md.
    gate30_claude_generate.py PROBLEMS_JSON OUT_DIR N_SAMPLES MODEL [MODEL ...]
Writes OUT_DIR/{model}/requests.json, batch_ids.json, results.jsonl (raw text and usage) and gen_{model}.jsonl (uid, pop, seed, programs), one line per problem, in the format of gate29_verify.py."""
import json, os, re, sys, time, collections
import anthropic
pj, out, ns = sys.argv[1], sys.argv[2], int(sys.argv[3]); models = sys.argv[4:]
P = json.load(open(pj)); SYSTEM = "You write correct Python 3 programs for programming problems. The program reads standard input and writes standard output exactly as the problem specifies. Reply with one Python code block and nothing else."
client = anthropic.Anthropic(max_retries=4); CH = 5000
def extract(text):
    m = re.findall(r"```(?:python|py|python3)?\s*\n(.*?)```", text, re.S)
    return m[0] if m else text
for model in models:
    d = "%s/%s" % (out, model); os.makedirs(d, exist_ok=True); reqs = [(u, k) for u in P for k in range(ns)]; meta = {"r%06d" % i: {"uid": u, "k": k} for i, (u, k) in enumerate(reqs)}; json.dump(meta, open(d + "/requests.json", "w"))
    ids_fn = d + "/batch_ids.json"
    if os.path.exists(ids_fn): ids = json.load(open(ids_fn))
    else:
        ids = []
        for c0 in range(0, len(reqs), CH):
            batch = [{"custom_id": "r%06d" % i, "params": {"model": model, "max_tokens": 16000, "system": SYSTEM, "output_config": {"effort": "medium"}, "messages": [{"role": "user", "content": P[reqs[i][0]]["statement"]}]}} for i in range(c0, min(c0 + CH, len(reqs)))]
            b = client.messages.batches.create(requests=batch); ids.append(b.id); json.dump(ids, open(ids_fn, "w")); print(model, "submitted", b.id, len(batch), flush=True)
    while True:
        st = [client.messages.batches.retrieve(i) for i in ids]
        if all(b.processing_status == "ended" for b in st): break
        print(time.strftime("%H:%M:%S"), model, [b.processing_status for b in st], flush=True); time.sleep(30)
    n = collections.Counter(); progs = collections.defaultdict(list)
    with open(d + "/results.jsonl", "w") as f:
        for i in ids:
            for r in client.messages.batches.results(i):
                n[r.result.type] += 1; rec = {"id": r.custom_id, "type": r.result.type}
                if r.result.type == "succeeded":
                    m = r.result.message; txt = "".join(b.text for b in m.content if b.type == "text"); rec.update({"text": txt, "stop": m.stop_reason, "in": m.usage.input_tokens, "out": m.usage.output_tokens}); progs[meta[r.custom_id]["uid"]].append(extract(txt))
                else: rec["error"] = str(getattr(r.result, "error", ""))[:300]
                f.write(json.dumps(rec) + "\n")
    with open("%s/gen_%s.jsonl" % (d, model), "w") as f:
        for u in P: f.write(json.dumps({"uid": u, "pop": "cal", "seed": 0, "programs": progs.get(u, [])}) + "\n")
    print(model, "results", dict(n), flush=True)
