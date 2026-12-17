#!/usr/bin/env python3
"""Maintainer script: build the small fixture of scripts/verify_public_release.py (under 2 MB, no Qwen model needed to use it).

    python3 build_verify_fixture.py RAW_CKPT_DIR P5_FEATS_DIR REPERTOIRE_DIR RS20_DIR OUT_DIR

RAW_CKPT_DIR   the research checkpoints (same relative paths as raw_ckpt_list.txt), read with the legacy loaders, i.e. independently of the published safetensors files
P5_FEATS_DIR   layer-18 mean-pooled Qwen2.5-Coder-7B features of problems and programs (statements_L18.npy, programs_L18.npy and their key files)
REPERTOIRE_DIR the `repertoire` config of the dataset (verdict class of every program)
RS20_DIR       per-token layer-18 features of the problem texts of 20 problems (the memory of the decoder)

The fixture holds the features of 3 held-out problems and 18 programs (3 passing and 3 non-passing for each), the pair scores of the three Lock heads, the logits of the three per-test
heads on fixed random inputs, and the next-token logits of the 27.6M decoder (split v3, seed 0) on a fixed prefix and the memory of one problem, all computed from the research checkpoints.
"""
import hashlib, json, os, sys

import torch  # first: the OpenMP runtime of torch must be loaded before pyarrow
import numpy as np
import pyarrow.parquet as pq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("CODETLM_SRC", os.path.join(HERE, "github_template", "src")))
from codetlm.decoder import CONFIGS, CrossAttentionDecoder  # noqa: E402
from codetlm.pair_head import GlobalPairHead  # noqa: E402
from codetlm.per_test_head import PerTestHead  # noqa: E402

RAW, P5, REP, RS20, OUT = sys.argv[1:6]
H4 = lambda s: int(hashlib.blake2b(s.encode(), digest_size=4).hexdigest(), 16)
os.makedirs(OUT, exist_ok=True)
sel = json.load(open(os.path.join(P5, "..", "selection_100.json")))["uids"]
stm = np.load(os.path.join(P5, "statements_L18.npy")); prg = np.load(os.path.join(P5, "programs_L18.npy"))
sk = {k: i for i, k in enumerate(json.load(open(os.path.join(P5, "statements_L18_keys.json"))))}
pk = {k: i for i, k in enumerate(json.load(open(os.path.join(P5, "programs_L18_keys.json"))))}
rep = pq.read_table(REP, columns=["program_uid", "problem_uid", "outcome_class"]).to_pydict()
cls = dict(zip(rep["program_uid"], rep["outcome_class"]))
by = {}
for k in pk:
    u = k.split("|")[0]
    if u in sk and u in set(sel): by.setdefault(u, {"pass": [], "fail": []})["pass" if cls.get(k) == "binder" else "fail"].append(k)
uids = [u for u in sorted(by, key=lambda u: H4("verify_fixture|" + u)) if len(by[u]["pass"]) >= 3 and len(by[u]["fail"]) >= 3][:3]
progs, label, owner = [], [], []
for j, u in enumerate(uids):
    for kind in ("pass", "fail"):
        for k in sorted(by[u][kind], key=lambda k: H4("verify_fixture|" + k))[:3]:
            progs.append(k); label.append(kind == "pass"); owner.append(j)
Q = torch.tensor(stm[[sk[u] for u in uids]]); P = torch.tensor(prg[[pk[k] for k in progs]])
pair = {}
for s in (0, 1, 2):
    m = GlobalPairHead.from_legacy_checkpoint(os.path.join(RAW, "gate13/main4/p0/heads_full_s%d_e3.pt" % s))
    pair["pair_scores_s%d" % s] = m.score(Q, P).numpy().astype(np.float32)
rng = np.random.RandomState(1)
pv = rng.randn(2, 3584).astype(np.float16); pt_t = rng.randn(2, 5, 3584).astype(np.float16)
pert = {}
for s in (0, 1, 2):
    m = PerTestHead.from_legacy_checkpoint(os.path.join(RAW, "gate27/heads/heads_pertest_s%d.pt" % s))
    pert["pertest_logits_s%d" % s] = m.logits(torch.tensor(pv), torch.tensor(pt_t)).detach().numpy().astype(np.float32)
ix = json.load(open(os.path.join(RS20, "rs20_index.json")))["index"]; first = sorted(ix)[0]
off, n, _ = ix[first]; MEM = 48
mem = np.load(os.path.join(RS20, "rs20_feats.npy"), mmap_mode="r")[off:off + MEM].astype(np.float16)
from tokenizers import Tokenizer
tok = Tokenizer.from_file(os.path.join(RAW, "gate31/r0/prep/tokenizer.json"))
ids = [1] + tok.encode("def solve():\n    n = int(input())\n    a = list(map(int, input().split()))\n").ids[:15]
dec = CrossAttentionDecoder.from_legacy_checkpoint(os.path.join(RAW, "gate31/r0/dec/decoderA_s0.pt"), size="27.6M").eval()
with torch.no_grad():
    lg = dec(torch.tensor([ids]), torch.tensor(mem)[None], torch.tensor([MEM]))[0].float()
dec_out = {"decoder_argmax": lg.argmax(-1).numpy().astype(np.int32), "decoder_max_logit": lg.max(-1).values.numpy().astype(np.float32), "decoder_logsumexp": torch.logsumexp(lg, -1).numpy().astype(np.float32)}
np.savez_compressed(os.path.join(OUT, "verify_fixture.npz"), problem_feats=Q.numpy(), program_feats=P.numpy(), program_label=np.array(label), program_problem_index=np.array(owner),
                    pertest_program=pv, pertest_tests=pt_t, decoder_ids=np.array(ids, dtype=np.int32), decoder_memory=mem, **pair, **pert, **dec_out)
json.dump({"problems": uids, "programs": progs, "decoder_problem_text_of": first, "decoder_memory_tokens": MEM,
           "built_from": "research checkpoints gate13 (Lock heads), gate27 (per-test heads), gate31/r0 (27.6M decoder, split v3, seed 0); features: layer 18 of Qwen2.5-Coder-7B, mean over tokens without the first"},
          open(os.path.join(OUT, "verify_fixture.json"), "w"), indent=1)
print("fixture", os.path.getsize(os.path.join(OUT, "verify_fixture.npz")), "bytes; problems", uids, "programs", len(progs))
