#!/usr/bin/env python3
"""Convert the locked research checkpoints to safetensors and write the Hugging Face model-repository tree (no upload here).

Input : RAW  = folder with the checkpoints copied from the scratch file system, same relative paths (see raw_ckpt_list.txt)
Output: OUT  = hf_model_staging/ with global_pair_head/, global_pair_head_retrieval_diag/, per_test_head/, decoder_* folders,
        each with seed_N.safetensors, config.json (and tokenizer.json for decoders), plus checkpoint_manifest.json.

Every converted file is loaded back through the codetlm classes and compared with the research checkpoint (outputs must be identical);
parameter counts are asserted. The Lock hashes of the source files are asserted where the Lock lists them.

    python3 convert_checkpoints.py RAW OUT
"""
import hashlib, json, math, os, sys

import torch
from safetensors.torch import load_file, save_file

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "github_template", "src"))
from codetlm.decoder import CONFIGS, CrossAttentionDecoder  # noqa: E402
from codetlm.pair_head import GlobalPairHead  # noqa: E402
from codetlm.per_test_head import PerTestHead  # noqa: E402

RAW, OUT = sys.argv[1:3]
LOCK = {  # sha256 of the source files, from lock/LOCK_SHA256.txt
    "gate13/main4/p0/heads_full_s0_e3.pt": "e29cee7d91ccc4a8829a769b536e67b5b5e8975a9b5b27aad9cc6a77e1a8ab2a",
    "gate13/main4/p0/heads_full_s1_e3.pt": "7c663fa7c2fccc04453c46bf2f3a441a3426c305dcbb37904745d864abb22b57",
    "gate13/main4/p0/heads_full_s2_e3.pt": "bdf3f89720388fa3a9f9ecd9556e557e88552de068d4f197b024831bf7ea70b9",
    "gate9/final/heads_seed0.pt": "3be0124bf02e6b7d687e2c12fa4fc988519ccc4bb5da9c22815fb9960fefe579",
    "gate9/final/heads_seed1.pt": "424ac933dd36eaeb46fd49993620d37cdff3e32c49db84836ba847a0fc08e08c",
    "gate9/final/heads_seed2.pt": "ddcec6dbbbfb4c18247d4dd282f8dd56dbf3b766f6e398167862b7dbf09bec46",
}
nparams = lambda m: sum(p.numel() for p in m.parameters() if p.requires_grad)


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def save(model, path):
    sd = {k: v.detach().contiguous().clone() for k, v in model.state_dict().items()}
    os.makedirs(os.path.dirname(path), exist_ok=True)
    save_file(sd, path, metadata={"format": "pt"})


def write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(obj, open(path, "w"), indent=1)
    open(path, "a").write("\n")


manifest = []


def add(folder, seed, src_rel, model, loader, check, extra):
    src = os.path.join(RAW, src_rel)
    src_sha = sha(src)
    if src_rel in LOCK:
        assert src_sha == LOCK[src_rel], "source hash differs from the Lock: " + src_rel
    dst = os.path.join(OUT, folder, "seed_%d.safetensors" % seed)
    save(model, dst)
    back = loader(dst)
    check(model, back)
    manifest.append({"file": "%s/seed_%d.safetensors" % (folder, seed), "bytes": os.path.getsize(dst), "sha256": sha(dst), "trainable_parameters": nparams(model),
                     "source_sha256": src_sha, "source_in_lock": src_rel in LOCK, **extra})
    print("ok", folder, seed, nparams(model), flush=True)


torch.manual_seed(0)
X, Y = torch.randn(4, 3584), torch.randn(5, 3584)


def same_pair(a, b):
    a.eval(); b.eval()
    assert torch.equal(a.score(X, Y), b.score(X, Y)) and torch.equal(a.log_temp, b.log_temp)


def reload_pair(p):
    m = GlobalPairHead(); m.load_state_dict(load_file(p)); return m.eval()


# ---- global pair head: the full model of the Lock (split v2, 5,808 training problems), epoch 3, seeds 0-2
for s in (0, 1, 2):
    rel = "gate13/main4/p0/heads_full_s%d_e3.pt" % s
    ck = torch.load(os.path.join(RAW, rel), map_location="cpu", weights_only=False)
    assert float(ck["bias"]) == 0.0, "the full model has no bias"
    m = GlobalPairHead.from_legacy_checkpoint(os.path.join(RAW, rel))
    assert nparams(m) == 6294017 and nparams(m.hq) + nparams(m.hp) == 6294016
    add("global_pair_head", s, rel, m, reload_pair, same_pair,
        {"kind": "GlobalPairHead", "training_split": "v2", "training_problems": 5808, "epoch": 3, "learned_temperature": math.exp(float(m.log_temp))})
# ---- diagnostic retrieval heads of the Figure 3 package (standardisation over 5,878 problems)
for s in (0, 1, 2):
    rel = "gate9/final/heads_seed%d.pt" % s
    m = GlobalPairHead.from_legacy_checkpoint(os.path.join(RAW, rel))
    add("global_pair_head_retrieval_diag", s, rel, m, reload_pair, same_pair,
        {"kind": "GlobalPairHead", "training_split": "v2", "standardisation_problems": 5878, "epoch": 3, "learned_temperature": math.exp(float(m.log_temp))})
# ---- per-test head (kept validation epochs differ by seed)
for s in (0, 1, 2):
    rel = "gate27/heads/heads_pertest_s%d.pt" % s
    ck = torch.load(os.path.join(RAW, rel), map_location="cpu", weights_only=False)
    m = PerTestHead.from_legacy_checkpoint(os.path.join(RAW, rel))
    assert nparams(m) == 6294018

    def same_pt(a, b):
        t = torch.randn(4, 7, 3584); assert torch.equal(a.logits(X, t), b.logits(X, t))

    def reload_pt(p):
        mm = PerTestHead(); mm.load_state_dict(load_file(p)); return mm.eval()

    add("per_test_head", s, rel, m, reload_pt, same_pt, {"kind": "PerTestHead", "training_split": "v2", "kept_epoch": int(ck["epoch"]), "validation_auc": float(ck["val_auc"])})


# ---- decoders
def dec_family(folder, size, seeds, rel_fmt, tok_rel, split, problems, extra):
    for s in seeds:
        rel = rel_fmt % s
        ck = torch.load(os.path.join(RAW, rel), map_location="cpu", weights_only=False)
        m = CrossAttentionDecoder.from_legacy_checkpoint(os.path.join(RAW, rel), size=size)
        expect = {"7.5M": 7514368, "27.6M": 27631104, "92M": 91836672}[size]
        assert nparams(m) == expect, (nparams(m), expect)

        def reload_dec(p, size=size):
            mm = CrossAttentionDecoder(CONFIGS[size]); mm.load_state_dict(load_file(p)); return mm.eval()

        def same_dec(a, b):
            ids = torch.randint(3, 16000, (2, 12)); f = torch.randn(2, 9, 3584).half(); ml = torch.tensor([9, 5])
            a.eval(); assert torch.equal(a(ids, f, ml), b(ids, f, ml))

        add(folder, s, rel, m, reload_dec, same_dec, {"kind": "CrossAttentionDecoder", "size": size, "training_split": split, "training_problems": problems,
                                                    "epoch": int(ck["epoch"]), "validation_cross_entropy": float(ck["val_ce"]), **extra})
    tok_dst = os.path.join(OUT, folder, "tokenizer.json")
    os.makedirs(os.path.dirname(tok_dst), exist_ok=True)
    open(tok_dst, "wb").write(open(os.path.join(RAW, tok_rel), "rb").read())
    cfg = CONFIGS[size]
    write_json(os.path.join(OUT, folder, "config.json"), {"model_type": "codetlm-cross-attention-decoder", "size": size, "layers": cfg.layers, "d_model": cfg.d_model, "heads": cfg.heads,
                                                         "d_ff": cfg.d_ff, "vocab_size": 16000, "max_program_tokens": 512, "max_problem_positions": 1024, "memory_dim": 3584,
                                                         "trainable_parameters": expect, "training_split": split, "training_problems": problems, "tokenizer": "tokenizer.json (byte-level BPE, <pad>=0 <bos>=1 <eos>=2)"})


dec_family("decoder_27.6M_split_v2", "27.6M", [0], "gate29/heads/decoderA_s%d.pt", "gate29/prep/tokenizer.json", "v2", 5474, {"note": "trained on 138,771 passing programs of 5,474 training problems of split v2 (after the validation split and the 512-token cap)"})
dec_family("decoder_27.6M_split_v3", "27.6M", [0, 1, 2], "gate31/r0/dec/decoderA_s%d.pt", "gate31/r0/prep/tokenizer.json", "v3", 6222, {})
dec_family("decoder_7.5M_split_v3", "7.5M", [0, 1, 2], "gate31/rscale_size_small_f1/dec/decoderA_s%d.pt", "gate31/r0/prep/tokenizer.json", "v3", 6222, {})
dec_family("decoder_92M_split_v3", "92M", [0, 1, 2], "gate31/rscale_size_large_f1/dec/decoderA_s%d.pt", "gate31/r0/prep/tokenizer.json", "v3", 6222, {})
# the quarter-data rung (1,930 problems) of the two size arms, kept in a subfolder
dec_family("decoder_7.5M_split_v3/rung_1930_problems", "7.5M", [0, 1, 2], "gate31/rscale_size_small_f0.25/dec/decoderA_s%d.pt", "gate31/r0/prep/tokenizer.json", "v3 (nested rung)", 1930, {})
dec_family("decoder_92M_split_v3/rung_1930_problems", "92M", [0, 1, 2], "gate31/rscale_size_large_f0.25/dec/decoderA_s%d.pt", "gate31/r0/prep/tokenizer.json", "v3 (nested rung)", 1930, {})

# ---- config.json of the head folders and of the repository (the Hub counts downloads through config.json)
write_json(os.path.join(OUT, "global_pair_head", "config.json"), {"model_type": "codetlm-global-pair-head", "d_in": 3584, "d_hidden": 768, "d_out": 512, "dropout": 0.1,
                                                                 "trainable_parameters_pair": 6294016, "trainable_parameters_with_log_temperature": 6294017,
                                                                 "training_split": "v2", "training_problems": 5808, "epoch": 3, "encoder": "Qwen/Qwen2.5-Coder-7B, hidden_states[18], mean pool without the first token, bf16, at most 1,024 tokens",
                                                                 "buffers": "mu and sd of each tower are the per-dimension statistics of the 5,808 training problems (problem tower) and of the training programs (program tower)"})
write_json(os.path.join(OUT, "global_pair_head_retrieval_diag", "config.json"), {"model_type": "codetlm-global-pair-head", "note": "heads of the retrieval experiments (Figure 3); standardisation over the 5,878 training problems that have a passing program; use global_pair_head for downstream work"})
write_json(os.path.join(OUT, "per_test_head", "config.json"), {"model_type": "codetlm-per-test-head", "d_in": 3584, "d_hidden": 768, "d_out": 512, "trainable_parameters": 6294018,
                                                              "logit": "exp(log_t) * cos(program, test) + bias", "test_text": "input:\\n<input[:6000]>\\noutput:\\n<output[:2000]>"})
write_json(os.path.join(OUT, "config.json"), {"model_type": "codetlm", "library": "codetlm", "see": "README.md"})
write_json(os.path.join(OUT, "checkpoint_manifest.json"), manifest)
print("files:", len(manifest), "total bytes:", sum(m["bytes"] for m in manifest))
