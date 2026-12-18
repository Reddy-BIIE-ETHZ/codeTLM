#!/usr/bin/env python3
"""Write README.md of the Hugging Face model repository from checkpoint_manifest.json (private staging; placeholders from release_metadata.yaml).

    python3 build_hf_model_card.py HF_MODEL_STAGING_DIR
"""
import json, os, re, sys

D = sys.argv[1]
man = json.load(open(os.path.join(D, "checkpoint_manifest.json")))
fam = {}
for m in man:
    fam.setdefault(os.path.dirname(m["file"]), []).append(m)
LABEL = {
    "global_pair_head": ("`global_pair_head`", "GlobalPairHead (ranking, zero-shot mutational survival)", "split v2: 5,808 training problems", "the heads used throughout the paper (Figures 3 to 8)"),
    "global_pair_head_retrieval_diag": ("`global_pair_head_retrieval_diag`", "GlobalPairHead, retrieval experiments", "split v2: standardised over 5,878 training problems", "diagnostic copy; use `global_pair_head` for downstream work"),
    "per_test_head": ("`per_test_head`", "PerTestHead (edited program against each test)", "split v2: partial variants of training parents", "kept validation epoch per seed"),
    "decoder_27.6M_split_v2": ("`decoder_27.6M_split_v2`", "CrossAttentionDecoder 27.6M", "split v2: 5,474 training problems (138,771 passing programs)", "novelty and unrelated-problem specificity arm (Figure 9a); one seed"),
    "decoder_27.6M_split_v3": ("`decoder_27.6M_split_v3`", "CrossAttentionDecoder 27.6M", "split v3: 6,222 training problems", "scaling and throughput arm (Figure 9b to 9d, Figure S8)"),
    "decoder_7.5M_split_v3": ("`decoder_7.5M_split_v3`", "CrossAttentionDecoder 7.5M", "split v3: 6,222 training problems", "size arm"),
    "decoder_92M_split_v3": ("`decoder_92M_split_v3`", "CrossAttentionDecoder 92M", "split v3: 6,222 training problems", "size arm"),
    "decoder_7.5M_split_v3/rung_1930_problems": ("`decoder_7.5M_split_v3/rung_1930_problems`", "CrossAttentionDecoder 7.5M", "split v3 nested rung: 1,930 training problems", "size arm at a quarter of the data"),
    "decoder_92M_split_v3/rung_1930_problems": ("`decoder_92M_split_v3/rung_1930_problems`", "CrossAttentionDecoder 92M", "split v3 nested rung: 1,930 training problems", "size arm at a quarter of the data"),
}
rows = []
for f, ms in fam.items():
    name, arch, split, note = LABEL[f]
    params = ms[0]["trainable_parameters"]
    rows.append("| %s | %s | %s | {:,} | %s | %s |".replace("{:,}", "{:,}".format(params)) % (name, arch, split, ", ".join(str(int(m["file"].split("seed_")[1].split(".")[0])) for m in ms), note))
inv = ["| Folder | Architecture | Training data | Trainable parameters | Seeds | Note |", "|:---|:---|:---|---:|:---|:---|"] + rows
sha = ["| File | Bytes | SHA-256 |", "|:---|---:|:---|"] + ["| `%s` | %d | `%s` |" % (m["file"], m["bytes"], m["sha256"]) for m in man]
REPO = "SFM-BIIE-ETHZ/codeTLM-v1"
card = """---
license: mit
base_model: Qwen/Qwen2.5-Coder-7B
library_name: safetensors
datasets:
  - SFM-BIIE-ETHZ/codeTLM-binding-table-v1
tags:
  - thermodynamic-language-model
  - code
  - verification
  - retrieval
---

# codeTLM v1 (weights)

Paper: *Training Thermodynamic Language Models for Code by Semantic Mutational Learning* ([arXiv:2612.29391](https://arxiv.org/abs/2612.29391)). Companion theory paper: Reddy, *Boltzmann Is All You Need* ([arXiv:2612.22072](https://arxiv.org/abs/2612.22072)). Data: [SFM-BIIE-ETHZ/codeTLM-binding-table-v1](https://huggingface.co/datasets/SFM-BIIE-ETHZ/codeTLM-binding-table-v1). Code: [Reddy-BIIE-ETHZ/codeTLM](https://github.com/Reddy-BIIE-ETHZ/codeTLM).

**Sai T. Reddy, Evangelos Stamkopoulos, Th\u00e9o Schifferli, Thomas Bikias**. Department of Biosystems Science and Engineering, ETH Zurich, and Botnar Institute of Immune Engineering (BIIE), Basel.

codeTLM scores a **problem** and a candidate **program** as a pair. A frozen Qwen2.5-Coder-7B reads both (layer 18, mean over the tokens without the first token); two small heads project them to a shared 512-dimensional space and the score is their cosine. The same representation conditions a small cross-attention decoder that writes programs. The heads and decoders here were trained on a binding table built with verified programs, counter-selection, a mutational scan and focused libraries; the table is in [SFM-BIIE-ETHZ/codeTLM-binding-table-v1](https://huggingface.co/datasets/SFM-BIIE-ETHZ/codeTLM-binding-table-v1), the code in [Reddy-BIIE-ETHZ/codeTLM](https://github.com/Reddy-BIIE-ETHZ/codeTLM).

## Checkpoints

All files are `safetensors`, converted from the research checkpoints and checked to reproduce their outputs exactly. Three seeds (0, 1, 2) unless noted.

__INVENTORY__

Splits: **v2** (5,808 trainable training problems; 1,861 held-out problems, 1,150 with at least one binder) was used for the ranker and the per-test head (Figures 3 to 8). **v3** (6,222 training problems, nested whole-cluster rungs of 378, 1,163, 1,930, 3,387 and 6,222 problems; evaluated on 460 held-out problems: 100 easy, 120 medium, 120 hard, 120 unsolved) was used for the decoder scaling (Figure 9b to 9d, Figure S8). They are different corpora; never interchange them. Pass@k is reported **population-weighted** (0.1107, 0.1972, 0.3100, 0.3821 for easy, medium, hard, unsolved) or **equal-weighted** (0.25 each); say which.

**Not yet uploaded.** The intermediate data-scaling rungs of the 27.6M decoder (378, 1,163, 1,930 and 3,387 training problems, three seeds each) will be added in a minor update; the metrics that were evaluated on them are in the source data of Figure 9 and Figure S8 (`splits_and_source_data/source_data/P7/fig9_data.csv` and `splits_and_source_data/source_data/supp/figS8_data.csv` in the dataset repository, and `source_data/` in the code repository). The 7.5M and 92M decoders are here at 1,930 and 6,222 problems.

### SHA-256 of every file

__SHA__

## Quick start

```bash
pip install "codetlm @ git+https://github.com/Reddy-BIIE-ETHZ/codeTLM"
```

**1. Within-problem virtual screening** (rank candidate programs for one problem; about 0.019 GPU-seconds per program, almost all of it the frozen encoder)

```python
from codetlm import GlobalPairHead
from codetlm.encoder import FrozenEncoder

enc  = FrozenEncoder(device="cuda")                       # Qwen/Qwen2.5-Coder-7B, frozen, bf16
head = GlobalPairHead.from_pretrained("SFM-BIIE-ETHZ/codeTLM-v1", seed=0, device="cuda")
q = enc.encode([problem_text]).cuda()                      # (1, 3584)
P = enc.encode(candidate_programs).cuda()                  # (n, 3584)
scores = head.score(q, P)[0]                               # cosine, higher = more likely to pass every test
order = scores.argsort(descending=True)                    # run the top of this list first
```

**2. Zero-shot mutational survival** (does an edited program still keep the tests?)

```python
variant_scores = head.score(q, enc.encode(variants).cuda())[0]   # the same cosine, no retraining; compare variants of one parent
```

**3. Per-test failure localisation** (which test does an edited program fail?)

```python
from codetlm import PerTestHead, format_test
pt = PerTestHead.from_pretrained("SFM-BIIE-ETHZ/codeTLM-v1", seed=0, device="cuda")
T = enc.encode([format_test(i, o) for i, o in tests]).cuda()[None]        # (1, K, 3584)
logits = pt.logits(enc.encode([edited_program]).cuda(), T)                # (1, K); low = likely to fail that test
```

**4. Generate programs** (batched sampling from the 27.6M decoder; about 0.0044 GPU-seconds per sample)

```python
from codetlm import CrossAttentionDecoder
dec = CrossAttentionDecoder.from_pretrained("SFM-BIIE-ETHZ/codeTLM-v1", subfolder="decoder_27.6M_split_v3", seed=0, size="27.6M", device="cuda")
tok = CrossAttentionDecoder.load_tokenizer("SFM-BIIE-ETHZ/codeTLM-v1", subfolder="decoder_27.6M_split_v3")
programs = dec.generate(enc, tok, problem_text, n=16, temperature=0.8, top_p=0.95)   # run every program in a sandbox (codetlm.sandbox)
```

Check a download in about 30 seconds on a CPU, without the 15 GB Qwen model: `python scripts/verify_public_release.py` of the code repository loads the checkpoints from this repository, checks the parameter counts (6,294,017, 6,294,018 and 27,631,104), the split hashes, and the scores of a three-problem fixture of layer-18 features.

## Reading the score: read this before ranking anything

1. **Rank candidates within a target problem.** Never apply one raw cosine cutoff across problems: the cosine does not transfer between problems. Compare across problems through ranks or background percentiles.
2. **Pair every local metric with a global one.** A head that reads the program alone (`program-only head (1-body)`) reaches 0.666 pass-vs-fail accuracy within a problem (lineage-matched, mean of three seeds) and 0.000 program-to-problem retrieval at rank 1 among 512 problems. A local metric alone cannot show that a head has learned the problem.
3. **Compose, do not duplicate.** Combine codeTLM with orthogonal execution screens (`visible examples`, `execution agreement`) or a frontier judge, not with another one-body language-model likelihood such as `Qwen-7B (1-body)`, which adds nothing where the pair score already works.
4. **Never mix split v2 and split v3.** 5,808 ranker problems and 6,222 decoder problems are different corpora; the 460 evaluation problems belong to split v3.

## What it is not

The 1-body score (`Qwen-7B (1-body)`, the frozen language model on the program alone) and the trained program-only head are controls, not products. API costs in the paper are estimates reconstructed from logged token rates; no invoice was checked. The Qwen2.5-Coder training-token count used for the FLOPs axis (5.5 trillion) is an external input from the Qwen2.5-Coder technical report. "Random initialisation" of the codeTLM decoder refers to the decoder weights; the decoder is conditioned on representations of the frozen Qwen2.5-Coder-7B.

## Computational disclosures

All code, figures, and data analyses for this manuscript were written with LLM assistance using Claude Sonnet 5.5 (Anthropic), followed by orthogonal auditing with ChatGPT 6.1 (OpenAI). Manuscript text was written using LLM assistance as one-body proposal generators with Gemini Carbon (Google), with human verification at every step. Microsoft Word was used for final manuscript formatting and compilation.

## Citation

```bibtex
@article{reddy2026codetlm,
  title   = {Training Thermodynamic Language Models for Code by Semantic Mutational Learning},
  author  = {Reddy, Sai T. and Stamkopoulos, Evangelos and Schifferli, Th{\'e}o and Bikias, Thomas},
  year    = {2026},
  journal = {arXiv},
  eprint  = {2612.29391},
  url     = {https://arxiv.org/abs/2612.29391},
  note    = {ETH Zurich and Botnar Institute of Immune Engineering}
}
@article{reddy2026boltzmann,
  title   = {Boltzmann Is All You Need},
  author  = {Reddy, Sai T.},
  year    = {2026},
  journal = {arXiv},
  eprint  = {2612.22072},
  url     = {https://arxiv.org/abs/2612.22072}
}
```

## License

MIT License (see the GitHub repository). Qwen2.5-Coder-7B, which the heads and decoders read, is distributed by its authors under its own licence and is not relicensed here.
""".replace("__INVENTORY__", "\n".join(inv)).replace("__SHA__", "\n".join(sha))
assert "statement" not in card.lower() and "—" not in card, "terminology or em-dash"
open(os.path.join(D, "README.md"), "w", encoding="utf-8").write(card)
print("wrote README.md", len(card), "bytes")
