#!/usr/bin/env python3
"""Gate 29 of package P7, step 1 (ALPS CPU, uenv): the tokenizer and the training data of decoder A. Definitions: docs/packages/P7_generation/DEFINITIONS_DECODER_A.md.
Reads the passing programs of the training-side problems (gate 2 verdicts and code), splits off the validation clusters (the training clusters with blake2b-4 of `p7val|cluster` modulo 20 equal to 0, about 5% of them), fits a byte-level BPE of 16,000 tokens on the training programs,
encodes every program of 512 tokens at most, and writes the statements of all problems that decoder A will be trained on or evaluated on (for feature extraction).
    python3 gate29_prep.py OUT_DIR"""
import glob, hashlib, json, os, sys
import numpy as np
from tokenizers import Tokenizer, models, pre_tokenizers, decoders, trainers
C = "/path/to/codetlm_root"; out = sys.argv[1]; os.makedirs(out, exist_ok=True)
H4 = lambda x: int(hashlib.blake2b(x.encode(), digest_size=4).hexdigest(), 16)
split = json.load(open(C + "/gate6/out_v2/split_v2.json")); role = {u: s["role"] for u, s in split.items()}
passing = set()
for fn in sorted(glob.glob(C + "/gate2/verdicts/verdicts_*.jsonl")):
    for line in open(fn):
        r = json.loads(line)
        if set(r["v"]) == {"p"} and role.get(r["uid"]) == "train": passing.add((r["uid"], r["lineage"], r["draw"]))
print("training passing programs", len(passing), flush=True)
progs = []
for fn in sorted(glob.glob(C + "/gate2/queue/out/*.jsonl")):
    for line in open(fn):
        if '"code"' not in line: continue
        r = json.loads(line); k = (r["uid"], r["lineage"], r["draw"])
        if k in passing: progs.append((r["uid"], r["code"]))
print("codes", len(progs), flush=True); assert len(progs) == len(passing)
clus = lambda u: str(split[u]["cluster"]); valc = {clus(u) for u, _ in progs if H4("p7val|" + clus(u)) % 20 == 0}
is_val = np.array([clus(u) in valc for u, _ in progs]); print("validation clusters", len(valc), "validation programs", int(is_val.sum()), flush=True)
tok = Tokenizer(models.BPE()); tok.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=False); tok.decoder = decoders.ByteLevel()
tr = trainers.BpeTrainer(vocab_size=16000, special_tokens=["<pad>", "<bos>", "<eos>"], initial_alphabet=pre_tokenizers.ByteLevel.alphabet(), min_frequency=2)
tok.train_from_iterator((c for (u, c), v in zip(progs, is_val) if not v), tr); tok.save(out + "/tokenizer.json"); print("vocabulary", tok.get_vocab_size(), flush=True)
BOS, EOS = tok.token_to_id("<bos>"), tok.token_to_id("<eos>"); ids = []; keep = []
for i, (u, c) in enumerate(progs):
    e = tok.encode(c).ids
    if len(e) + 2 <= 512: ids.append(np.array([BOS] + e + [EOS], np.uint16)); keep.append(i)
print("programs of at most 512 tokens", len(keep), "of", len(progs), "mean length %.1f" % np.mean([len(a) for a in ids]), flush=True)
off = np.cumsum([0] + [len(a) for a in ids]); np.save(out + "/prog_ids.npy", np.concatenate(ids)); np.save(out + "/prog_offsets.npy", off)
json.dump({"uid": [progs[i][0] for i in keep], "is_val": [bool(is_val[i]) for i in keep]}, open(out + "/prog_meta.json", "w"))
need = {u for u, _ in progs} | {u for u, r in role.items() if r == "heldout"}; n = 0; fh = [open("%s/statements_%d.jsonl" % (out, k), "w") for k in range(4)]
for line in open(C + "/gate1/final/problems_gate1_all.jsonl"):
    r = json.loads(line)
    if r["uid"] in need: fh[H4(r["uid"]) % 4].write(json.dumps({"uid": r["uid"], "statement": r["statement"]}) + "\n"); n += 1
for f in fh: f.close()
print("statements written", n, "of", len(need), flush=True); json.dump(sorted(valc), open(out + "/val_clusters.json", "w")); print("finished")
