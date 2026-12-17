#!/usr/bin/env python3
"""P8 gate 31 copy of gate29_prep.py: split v3 (training role of split_v3.json) and the extra verified programs of later rounds (EXTRA env: comma-separated pairs QUEUE_DIR:VERDICT_DIR of gate 2 format; a program counts as a positive if its verdict string is all p). Statements are not written (the per-token features of all statements exist). Original: Gate 29 of package P7, step 1 (ALPS CPU, uenv): the tokenizer and the training data of decoder A. Definitions: docs/packages/P7_generation/DEFINITIONS_DECODER_A.md.
Reads the passing programs of the training-side problems (gate 2 verdicts and code), splits off the validation clusters (5% of training clusters, smallest blake2b-4 of `p7val|cluster`), fits a byte-level BPE of 16,000 tokens on the training programs,
encodes every program of 512 tokens at most, and writes the statements of all problems that decoder A will be trained on or evaluated on (for feature extraction).
    python3 gate29_prep.py OUT_DIR"""
import glob, hashlib, json, math, os, sys
import numpy as np
from tokenizers import Tokenizer, models, pre_tokenizers, decoders, trainers
C = "/path/to/codetlm_root"; out = sys.argv[1]; os.makedirs(out, exist_ok=True)
H4 = lambda x: int(hashlib.blake2b(x.encode(), digest_size=4).hexdigest(), 16)
split = json.load(open(C + "/gate30/split_v3.json")); role = {u: s["role"] for u, s in split.items()}
passing = set()
for fn in sorted(glob.glob(C + "/gate2/verdicts/verdicts_*.jsonl")):
    for line in open(fn):
        r = json.loads(line)
        if set(r["v"]) == {"p"} and role.get(r["uid"]) == "train": passing.add((r["uid"], r["lineage"], r["draw"]))
extra = [p.split(":") for p in os.environ.get("EXTRA", "").split(",") if p]
for qd, vd in extra:
    for fn in sorted(glob.glob(vd + "/verdicts_*.jsonl")):
        for line in open(fn):
            r = json.loads(line)
            if set(r["v"]) == {"p"} and role.get(r["uid"]) == "train": passing.add((r["uid"], r["lineage"], r["draw"]))
print("training passing programs", len(passing), flush=True)
progs = []
for fn in sorted(glob.glob(C + "/gate2/queue/out/*.jsonl")) + [f for qd, vd in extra for f in sorted(glob.glob(qd + "/out/*.jsonl"))]:
    for line in open(fn):
        if '"code"' not in line: continue
        r = json.loads(line); k = (r["uid"], r["lineage"], r["draw"])
        if k in passing: progs.append((r["uid"], r["code"]))
print("codes", len(progs), flush=True); assert len(progs) == len(passing)
# P8 titration of the variants of the decoder (VAR_SRC: comma-separated CODEDIR:METADIR pairs, CODEDIR holds jsonl records with uid, lineage, draw and code, METADIR/variants_meta.jsonl holds key, uid, kind and pass; VRATIO: per problem at most ceil(VRATIO x number of its passing training programs) passing variants are added, chosen by a hash of their key; VSPLIT: share of S1 (kind scan) among the variants kept of a problem, the rest S2 (kind lib), at the same total)
VRATIO = float(os.environ.get("VRATIO", "0")); VSPLIT = os.environ.get("VSPLIT", ""); n_prog = len(progs)
if VRATIO > 0:
    npos = {}
    for k in passing: npos[k[0]] = npos.get(k[0], 0) + 1
    cand = {}
    for cd, md in [x.split(":") for x in os.environ.get("VAR_SRC", "").split(",") if x]:
        for l in open(md + "/variants_meta.jsonl"):
            m = json.loads(l)
            if m["pass"] and role.get(m["uid"]) == "train" and m["uid"] in npos: cand[m["key"]] = (m["uid"], m["kind"])
    byu = {}
    for key, (u, kd) in cand.items(): byu.setdefault(u, []).append((H4("dcap|" + key), key, kd))
    keep = {}
    for u, lst in byu.items():
        cap = max(1, math.ceil(VRATIO * npos[u])); lst.sort()
        if VSPLIT == "": sel = lst[:cap]
        else:
            f1 = float(VSPLIT); n1 = int(round(f1 * cap)); s1 = [x for x in lst if x[2] == "scan"][:n1]; s2 = [x for x in lst if x[2] == "lib"][:cap - n1]; sel = s1 + s2
        for _, key, kd in sel: keep[key] = kd
    nvar = 0; kinds = {"scan": 0, "lib": 0}
    for cd, md in [x.split(":") for x in os.environ.get("VAR_SRC", "").split(",") if x]:
        for fn in sorted(glob.glob(cd + "/*.jsonl")):
            for line in open(fn):
                if '"code"' not in line: continue
                r = json.loads(line); key = "%s|%s|%d" % (r["uid"], r["lineage"], r["draw"])
                if key in keep: progs.append((r["uid"], r["code"])); nvar += 1; kinds[keep.pop(key)] += 1
    print("variants added", nvar, "S1", kinds["scan"], "S2", kinds["lib"], "problems with variants", len(byu), "ratio", VRATIO, "split", VSPLIT or "none", flush=True)
clus = lambda u: str(split[u]["cluster"]); valc = {clus(u) for u, _ in progs if H4("p7val|" + clus(u)) % 20 == 0}
is_val = np.array([clus(u) in valc for u, _ in progs]); print("validation clusters", len(valc), "validation programs", int(is_val.sum()), flush=True)
# P8 part 2, scaling of decoder A (30 November 2026): SCALE_FRAC keeps the validation programs (clusters chosen above on all programs, so every arm has the same validation set) and the training programs of the clusters whose hash H4("p8scale|" + cluster) is below SCALE_FRAC x 2^32 (nested subsets of clusters)
SCALE_FRAC = float(os.environ.get("SCALE_FRAC", "1"))
if SCALE_FRAC < 1:
    keepm = [bool(v) or H4("p8scale|" + clus(u)) < SCALE_FRAC * 2 ** 32 for (u, _), v in zip(progs, is_val)]
    progs = [p for p, k in zip(progs, keepm) if k]; is_val = np.array([v for v, k in zip(is_val, keepm) if k]); n_prog = len(progs)
    print("scale fraction", SCALE_FRAC, "programs kept", len(progs), "training programs", int((~is_val).sum()), "training problems", len({u for (u, _), v in zip(progs, is_val) if not v}), flush=True)
if os.environ.get("TOKENIZER_FROM"): tok = Tokenizer.from_file(os.environ["TOKENIZER_FROM"]); tok.save(out + "/tokenizer.json"); print("vocabulary (from file)", tok.get_vocab_size(), flush=True)
else:
    tok = Tokenizer(models.BPE()); tok.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=False); tok.decoder = decoders.ByteLevel()
    tr = trainers.BpeTrainer(vocab_size=16000, special_tokens=["<pad>", "<bos>", "<eos>"], initial_alphabet=pre_tokenizers.ByteLevel.alphabet(), min_frequency=2)
    tok.train_from_iterator((c for i_, ((u, c), v) in enumerate(zip(progs, is_val)) if not v and i_ < n_prog), tr); tok.save(out + "/tokenizer.json"); print("vocabulary", tok.get_vocab_size(), flush=True)
BOS, EOS = tok.token_to_id("<bos>"), tok.token_to_id("<eos>"); ids = []; keep = []
for i, (u, c) in enumerate(progs):
    e = tok.encode(c).ids
    if len(e) + 2 <= 512: ids.append(np.array([BOS] + e + [EOS], np.uint16)); keep.append(i)
print("programs of at most 512 tokens", len(keep), "of", len(progs), "mean length %.1f" % np.mean([len(a) for a in ids]), flush=True)
off = np.cumsum([0] + [len(a) for a in ids]); np.save(out + "/prog_ids.npy", np.concatenate(ids)); np.save(out + "/prog_offsets.npy", off)
json.dump({"uid": [progs[i][0] for i in keep], "is_val": [bool(is_val[i]) for i in keep]}, open(out + "/prog_meta.json", "w"))
json.dump(sorted(valc), open(out + "/val_clusters.json", "w")); print("finished")
