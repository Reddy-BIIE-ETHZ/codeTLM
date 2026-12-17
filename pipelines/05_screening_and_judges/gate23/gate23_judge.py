#!/usr/bin/env python3
"""Gate 23, step 3 (on the Mac): judge calls through the Message Batches API. Definitions: docs/packages/P5_screening/GATE23_DEFINITIONS.md (prompt, arms, effort, no fallback).
Usage: gate23_judge.py DATA.json MODE MODEL ARM
  MODE  cal (96 requests: first 6 control problems, first 16 programs) | full
  MODEL claude-opus-5-5 | claude-fable-5-2 | claude-sonnet-5-5 (the full run used all three; the calibration used the first two)
  ARM   low (effort low, all 112 programs; also the control, wrong statement, on the control subset) | high (effort high, first 16 programs)
Writes results/gate23/runs/{mode}_{model}_{arm}/ (requests map, batch ids, results.jsonl). Resumable: batch ids are saved at submission; rerunning collects instead of resubmitting."""
import json, os, sys, time, collections
import anthropic
data_fn, mode, model, arm = sys.argv[1:5]
D = json.load(open(data_fn)); S = json.load(open("results/gate23/sample.json")); code, stm = D["code"], D["statements"]
SYSTEM = ("You judge whether a Python program is a correct solution to a programming problem. You cannot run the program. Think about the problem and the program, then answer with the line "
          "SCORE: <integer from 0 to 100>, your estimate of the probability that the program passes every hidden test of the problem. Write nothing else.")
def user(statement, program): return "Problem:\n\n<problem>\n%s\n</problem>\n\nProgram:\n\n<program>\n%s\n</program>" % (statement, program)
reqs = []  # (kind, uid, key, statement uid)
if mode == "cal":
    for u in S["control"][:6]:
        for k in S["keys"][u][:16]: reqs.append(("true" if arm == "low" else "high", u, k, u))
else:
    if arm == "low":
        for u in S["sample"]:
            for k in S["keys"][u]: reqs.append(("true", u, k, u))
        for u in S["control"]:
            for k in S["keys"][u]: reqs.append(("wrong", u, k, S["wrong"][u]))
    else:
        for u in S["sample"]:
            for k in S["keys"][u][:16]: reqs.append(("high", u, k, u))
run = "results/gate23/runs/%s_%s_%s" % (mode, model, arm); os.makedirs(run, exist_ok=True)
cid = lambda i: "r%06d" % i
meta = {cid(i): {"kind": r[0], "uid": r[1], "key": r[2], "stm": r[3]} for i, r in enumerate(reqs)}
json.dump(meta, open(run + "/requests.json", "w"))
client = anthropic.Anthropic(max_retries=4)
CH = 8000; ids_fn = run + "/batch_ids.json"
if os.path.exists(ids_fn): ids = json.load(open(ids_fn))
else:
    ids = []
    for c0 in range(0, len(reqs), CH):
        batch = [{"custom_id": cid(i), "params": {"model": model, "max_tokens": 16000, "system": SYSTEM,
                  "output_config": {"effort": "low" if arm == "low" else "high"},
                  "messages": [{"role": "user", "content": user(stm[reqs[i][3]], code[reqs[i][2]])}]}} for i in range(c0, min(c0 + CH, len(reqs)))]
        b = client.messages.batches.create(requests=batch); ids.append(b.id); json.dump(ids, open(ids_fn, "w")); print("submitted", b.id, len(batch), flush=True)
while True:
    st = [client.messages.batches.retrieve(i) for i in ids]
    print(time.strftime("%H:%M:%S"), [(b.processing_status, dict(b.request_counts.__dict__) if hasattr(b.request_counts, "__dict__") else str(b.request_counts)) for b in st], flush=True)
    if all(b.processing_status == "ended" for b in st): break
    time.sleep(30)
n = collections.Counter()
with open(run + "/results.jsonl", "w") as f:
    for i in ids:
        for r in client.messages.batches.results(i):
            n[r.result.type] += 1; rec = {"id": r.custom_id, "type": r.result.type}
            if r.result.type == "succeeded":
                m = r.result.message; rec.update({"text": "".join(b.text for b in m.content if b.type == "text"), "stop": m.stop_reason, "in": m.usage.input_tokens, "out": m.usage.output_tokens})
            else: rec["error"] = str(getattr(r.result, "error", ""))[:300]
            f.write(json.dumps(rec) + "\n")
print("results", dict(n), "written to", run)
