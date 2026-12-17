#!/usr/bin/env python3
"""Gate 6. Statement embeddings, similarity clusters, the locked split and the direct measurement of leakage.

Encoder: the problem encoder of the TLM, frozen Qwen2.5-Coder-7B, hidden states of layer 14 (of 28), mean over the tokens of the statement without the first token, at most 1,024 tokens.
Features are standardised per dimension over all problems (the split does not exist yet, and no label is used) and normalised to length one, so a dot product is a cosine.
Two problems are linked when the cosine is at least tau or the word 3-gram Jaccard of their statements is at least JACC; a cluster is a connected set of linked problems.
tau is swept over TAUS, and the locked value is the smallest tau whose largest cluster holds at most MAXSHARE of the problems.
Held-out problems are whole clusters, drawn in a random order from a fixed seed until 20% of the problems are held out; the split file is hashed.
Leakage is measured directly: for every held-out problem, the largest cosine and the largest Jaccard to any training problem; the fraction above each threshold is reported.
Also written: the 20 nearest problems of every problem by cosine (for gate 7) and the standardised embeddings.
    python3 gate6_embed_split.py PROBLEMS_GATE1_ALL.jsonl PARENTS.jsonl OUT_DIR
"""
import collections, hashlib, json, os, random, re, sys, zlib
import numpy as np
import torch

problems_path, parents_path, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
MODEL, LAYER, MAXTOK = "Qwen/Qwen2.5-Coder-7B", 14, 1024
TAUS = [0.95, 0.90, 0.85, 0.80, 0.75, 0.70, 0.65, 0.60]
JACC, MAXSHARE, HELD, SEED = 0.3, 0.05, 0.20, 20261125
COS_T = [0.95, 0.90, 0.85, 0.80, 0.75, 0.70, 0.65, 0.60]
JAC_T = [0.3, 0.5, 0.7]

uids, stmts, src, tsrc = [], [], [], []
for line in open(problems_path):
    r = json.loads(line)
    uids.append(r["uid"]); stmts.append(r["statement"]); src.append(r["source"]); tsrc.append(r["test_source"])
N = len(uids)
print("problems", N, flush=True)

# ---- embeddings
from transformers import AutoModel, AutoTokenizer
tok = AutoTokenizer.from_pretrained(MODEL)
model = AutoModel.from_pretrained(MODEL, dtype=torch.bfloat16, attn_implementation="sdpa").to("cuda").eval()
enc = [tok(s, truncation=True, max_length=MAXTOK)["input_ids"] for s in stmts]
order = sorted(range(N), key=lambda i: len(enc[i]))
E = np.zeros((N, model.config.hidden_size), dtype=np.float32)
BS = 16
with torch.no_grad():
    for b in range(0, N, BS):
        idx = order[b:b + BS]; L = max(len(enc[i]) for i in idx)
        ids = torch.full((len(idx), L), tok.pad_token_id or 0, dtype=torch.long); mask = torch.zeros((len(idx), L), dtype=torch.long)
        for r, i in enumerate(idx):
            ids[r, :len(enc[i])] = torch.tensor(enc[i]); mask[r, :len(enc[i])] = 1
        hs = model(input_ids=ids.cuda(), attention_mask=mask.cuda(), output_hidden_states=True).hidden_states[LAYER].float()
        m = mask.cuda().float(); m[:, 0] = 0
        pooled = (hs * m.unsqueeze(-1)).sum(1) / m.sum(1, keepdim=True).clamp(min=1)
        E[idx] = pooled.cpu().numpy()
        if (b // BS) % 100 == 0: print("embedded", b, flush=True)
del model; torch.cuda.empty_cache()
E = (E - E.mean(0)) / (E.std(0) + 1e-6)
E /= np.linalg.norm(E, axis=1, keepdims=True) + 1e-9
np.save(out + "/embeddings_standardised_fp16.npy", E.astype(np.float16))
json.dump(uids, open(out + "/uids.json", "w"))
Et = torch.tensor(E).cuda()
C = (Et @ Et.T)
C.fill_diagonal_(-1)
print("cosine matrix done", flush=True)

# ---- word 3-gram Jaccard, exact up to hash collisions, all pairs (dense 0/1 matrix on the GPU, 2^18 buckets)
NB = 1 << 18
def grams(s):
    w = re.findall(r"\w+", s.lower())
    return sorted({zlib.crc32(" ".join(w[i:i + 3]).encode()) % NB for i in range(max(1, len(w) - 2))})
Mg = torch.zeros((N, NB), dtype=torch.float32, device="cuda")
for i, s in enumerate(stmts):
    Mg[i, torch.tensor(grams(s), device="cuda")] = 1.0
sizes = Mg.sum(1)
J = np.zeros((N, N), dtype=np.float16)
for a in range(0, N, 500):
    inter = Mg[a:a + 500] @ Mg.T
    union = sizes[a:a + 500, None] + sizes[None, :] - inter
    J[a:a + 500] = (inter / union.clamp(min=1)).half().cpu().numpy()
del Mg; torch.cuda.empty_cache()
np.fill_diagonal(J, -1)
print("jaccard done", flush=True)
jedges = np.argwhere(np.triu(J >= JACC, 1))

# ---- clusters
def components(tau):
    parent = list(range(N))
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    ce = torch.nonzero(torch.triu(C >= tau, 1)).cpu().numpy()
    for a, b in list(ce) + list(jedges):
        ra, rb = find(int(a)), find(int(b))
        if ra != rb: parent[ra] = rb
    comp = collections.defaultdict(list)
    for i in range(N): comp[find(i)].append(i)
    return list(comp.values())
sweep = []
chosen = None
for tau in TAUS:
    cl = components(tau); sz = sorted((len(c) for c in cl), reverse=True)
    row = {"tau": tau, "clusters": len(cl), "largest": sz[0], "largest_share": sz[0] / N, "singletons_share": sum(1 for s in sz if s == 1) / N, "top5": sz[:5]}
    sweep.append(row); print(row, flush=True)
    if row["largest_share"] <= MAXSHARE: chosen = (tau, cl)
if chosen is None:
    chosen = (TAUS[0], components(TAUS[0])); print("no tau met the largest-cluster criterion; using", TAUS[0], flush=True)
tau, clusters = chosen
print("locked tau", tau, flush=True)

# ---- split
cl_sorted = sorted(clusters, key=lambda c: min(c))
rnd = random.Random(SEED); rnd.shuffle(cl_sorted)
held_idx, target = [], HELD * N
for c in cl_sorted:
    if len(held_idx) + len(c) <= target * 1.02: held_idx += c
    if len(held_idx) >= target: break
held = np.zeros(N, dtype=bool); held[held_idx] = True
cid = {}
for n, c in enumerate(sorted(clusters, key=lambda c: min(c))):
    for i in c: cid[i] = n
split = {uids[i]: {"cluster": cid[i], "role": "heldout" if held[i] else "train"} for i in range(N)}
blob = json.dumps(split, sort_keys=True).encode()
sha = hashlib.sha256(blob).hexdigest()
open(out + "/split.json", "wb").write(blob)
open(out + "/split_sha256.txt", "w").write(sha + "\n")
json.dump({"tau": tau, "jaccard": JACC, "seed": SEED, "layer": LAYER, "model": MODEL, "held_fraction": HELD, "sweep": sweep}, open(out + "/lock.json", "w"), indent=1)

# ---- leakage
tr = torch.tensor(~held).cuda(); hd = torch.tensor(held).cuda()
Ch = C[hd][:, tr]; maxc = Ch.max(1).values.cpu().numpy(); del Ch
Jh = J[held][:, ~held].astype(np.float32); maxj = Jh.max(1); del Jh
leak = {"cosine": {str(t): float((maxc >= t).mean()) for t in COS_T}, "jaccard": {str(t): float((maxj >= t).mean()) for t in JAC_T}}
json.dump(leak, open(out + "/leakage.json", "w"), indent=1)

# ---- neighbours
top = torch.topk(C, 20, dim=1)
vals, ids = top.values.cpu().numpy(), top.indices.cpu().numpy()
with open(out + "/neighbours.jsonl", "w") as f:
    for i in range(N):
        f.write(json.dumps({"uid": uids[i], "nn": [[uids[int(j)], round(float(v), 4), round(float(J[i, int(j)]), 4)] for v, j in zip(vals[i], ids[i])]}) + "\n")

# ---- report
hp = {json.loads(l)["uid"] for l in open(parents_path)}
cnt = lambda arr, f: collections.Counter(f(i) for i in arr)
w = ["# Gate 6: statement similarity, clusters, the locked split and leakage\n",
     "Problems: %d. Encoder: %s, layer %d, mean over tokens without the first, at most %d tokens, standardised per dimension over all problems. Link: cosine at least tau, or word 3-gram Jaccard at least %.1f. Seed %d.\n" % (N, MODEL, LAYER, MAXTOK, JACC, SEED),
     "## Sweep of tau\n\n| tau | clusters | largest cluster | share of problems | singletons share | five largest |\n|---|---|---|---|---|---|"]
for r in sweep:
    w.append("| %.2f | %d | %d | %.3f | %.3f | %s |" % (r["tau"], r["clusters"], r["largest"], r["largest_share"], r["singletons_share"], r["top5"]))
w.append("\nLocked tau: %.2f, the smallest tau whose largest cluster holds at most %.0f%% of the problems. Split file hash (sha256): `%s`.\n" % (tau, MAXSHARE * 100, sha))
nh = int(held.sum())
w.append("## The split\n\nHeld out: %d problems (%.3f) in %d clusters; training: %d problems. Held-out problems with at least one parent program: %d of %d; training problems with a parent: %d of %d.\n" % (
    nh, nh / N, len({cid[i] for i in held_idx}), N - nh, sum(1 for i in range(N) if held[i] and uids[i] in hp), nh, sum(1 for i in range(N) if not held[i] and uids[i] in hp), N - nh))
w.append("| source | all | held out | share held out |\n|---|---|---|---|")
for s in sorted(set(src)):
    a = sum(1 for x in src if x == s); b = sum(1 for i in range(N) if src[i] == s and held[i]); w.append("| %s | %d | %d | %.3f |" % (s, a, b, b / a))
w.append("\n| test source | all | held out | share held out |\n|---|---|---|---|")
for s in sorted(set(tsrc)):
    a = sum(1 for x in tsrc if x == s); b = sum(1 for i in range(N) if tsrc[i] == s and held[i]); w.append("| %s | %d | %d | %.3f |" % (s, a, b, b / a))
w.append("\n## Leakage, measured directly\n\nFor each held-out problem the largest similarity to any training problem. Fraction of held-out problems at or above each threshold (rule 2 keeps a claim only where this is below 10%%). Pairs at or above the locked tau, or at or above Jaccard %.1f, cannot cross the split, so those fractions are zero by construction.\n" % JACC)
w.append("| statement cosine | fraction at or above |\n|---|---|")
for t in COS_T: w.append("| %.2f | %.4f |" % (t, leak["cosine"][str(t)]))
w.append("\n| word 3-gram Jaccard | fraction at or above |\n|---|---|")
for t in JAC_T: w.append("| %.1f | %.4f |" % (t, leak["jaccard"][str(t)]))
ok = [t for t in COS_T if leak["cosine"][str(t)] < 0.10]
w.append("\nThresholds with leakage below 10%%: cosine %s." % (", ".join("%.2f" % t for t in ok) if ok else "none"))
open(out + "/report.md", "w").write("\n".join(w) + "\n")
print("\n".join(w))
