#!/usr/bin/env python3
"""Gate 29, step 4 (ALPS GPU, one process per GPU): samples programs from decoder A. Definitions: docs/packages/P7_generation/DEFINITIONS_DECODER_A.md.
Populations: `held` (all 1,861 held-out problems), `id` (300 training problems with passing programs, outside the validation clusters, smallest blake2b-4 of `p7id|uid`), `ctrl` (the first 100 problems of the control subset of the gate 23 sample, with the statement features of another held-out problem: rule p5wrong, drawn over all 1,861 held-out problems; the gate 19 and 23 assignment draws over the 1,150 pool problems).
K samples per problem (temperature 0.8, top-p 0.95, 512 tokens at most). Writes OUT/gen_{tag}_s{seed}_{shard}.jsonl, one line per problem: uid, pop, seed, programs (decoded text), n_tokens.
    python3 gate29_generate.py PREP FEATS HEADS_PT OUT SHARD NSHARDS POPS(comma) K [GATE23_SAMPLE_JSON]"""
import glob, hashlib, json, os, sys, time
import numpy as np, torch
from tokenizers import Tokenizer
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from gate29_model import DecoderA, DIN
prep, fd, pt, out, shard, nsh, pops, K = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]), int(sys.argv[6]), sys.argv[7].split(","), int(sys.argv[8])
g23 = json.load(open(sys.argv[9])) if len(sys.argv) > 9 else None; os.makedirs(out, exist_ok=True); dev = "cuda"
C = "/path/to/codetlm_root"; H4 = lambda x: int(hashlib.blake2b(x.encode(), digest_size=4).hexdigest(), 16)
split = json.load(open(C + "/gate6/out_v2/split_v2.json")); meta = json.load(open(prep + "/prog_meta.json")); valc = set(json.load(open(prep + "/val_clusters.json"))); tok = Tokenizer.from_file(prep + "/tokenizer.json")
held = sorted(u for u, s in split.items() if s["role"] == "heldout")
trn = sorted({u for u, v in zip(meta["uid"], meta["is_val"]) if not v}); idp = sorted(trn, key=lambda u: H4("p7id|" + u))[:300]
jobs = []   # (uid, feature uid, pop)
if "held" in pops: jobs += [(u, u, "held") for u in held]
if "id" in pops: jobs += [(u, u, "id") for u in idp]
if "ctrl" in pops:
    cl = lambda u: split[u]["cluster"]; control = g23["control"][:100]
    for u in control: jobs.append((u, min((v for v in held if cl(v) != cl(u)), key=lambda v: H4("p5wrong|%s|%s" % (u, v))), "ctrl"))
if "s23" in pops: jobs += [(u, u, "s23") for u in g23["sample"]]
jobs = [j for i, j in enumerate(jobs) if i % nsh == shard][:int(os.environ.get("LIMIT", "100000"))]; print("shard", shard, "problems", len(jobs), flush=True)
index = {}; mm = {}
for fn in sorted(glob.glob(fd + "/index_*.json")):
    s = fn.split("index_")[1][:-5]; mm[s] = np.load("%s/feats_%s.npy" % (fd, s), mmap_mode="r")
    for u, (o, l) in json.load(open(fn)).items(): index[u] = (s, o, l)
d = torch.load(pt, map_location="cpu"); model = DecoderA(); model.load_state_dict(d["state"]); model = model.to(dev).eval(); seed = d["seed"]; tag = os.path.basename(pt).replace(".pt", "")
gen = torch.Generator(device=dev); gen.manual_seed(1000 * seed + shard); t0 = time.time(); fo = open("%s/gen_%s_%d.jsonl" % (out, tag, shard), "w")
with torch.autocast("cuda", dtype=torch.bfloat16):
    for n, (u, fu, pop) in enumerate(jobs):
        s, o, l = index[fu]; f = torch.from_numpy(np.ascontiguousarray(mm[s][o:o + l])).to(dev)[None]; ml = torch.tensor([l], device=dev)
        seqs = model.sample(f, ml, K, gen=gen); progs = [tok.decode(q, skip_special_tokens=True) for q in seqs]
        fo.write(json.dumps({"uid": u, "pop": pop, "seed": seed, "programs": progs, "ntok": [len(q) for q in seqs]}) + "\n"); fo.flush()
        if n % 20 == 0: print("problem", n, "of", len(jobs), "%.0f s" % (time.time() - t0), flush=True)
print("finished %.0f s" % (time.time() - t0))
