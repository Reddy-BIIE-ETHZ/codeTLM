# codeTLM: a thermodynamic language model for code

**Sai T. Reddy, Evangelos Stamkopoulos, Théo Schifferli, Thomas Bikias** · Department of Biosystems Science and Engineering, ETH Zurich · Botnar Institute of Immune Engineering (BIIE), Basel

Code and data of *Training Thermodynamic Language Models for Code by Semantic Mutational Learning* (Reddy, Stamkopoulos, Schifferli, Bikias; [arXiv:2612.29391](https://arxiv.org/abs/2612.29391)). Companion theory paper: Reddy, [*Boltzmann Is All You Need*](https://arxiv.org/abs/2612.22072) (arXiv:2612.22072).

[![codeTLM paper](https://img.shields.io/badge/arXiv-2612.29391-b31b1b)](https://arxiv.org/abs/2612.29391)
[![Theory paper](https://img.shields.io/badge/arXiv-2612.22072-b31b1b)](https://arxiv.org/abs/2612.22072)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE.md)
[![Weights on HF](https://img.shields.io/badge/🤗%20Weights-SFM--BIIE--ETHZ%2FcodeTLM--v1-yellow)](https://huggingface.co/SFM-BIIE-ETHZ/codeTLM-v1)
[![Binding table on HF](https://img.shields.io/badge/🤗%20Data-codeTLM--binding--table--v1-yellow)](https://huggingface.co/datasets/SFM-BIIE-ETHZ/codeTLM-binding-table-v1)

---

![Figure 1 | codeTLM](figures/P0/final/fig1.png)

---

## Overview

A **thermodynamic language model (TLM)** scores a *problem* and a candidate *program* as a pair, instead of scoring the program alone. **codeTLM** reads both with a frozen Qwen2.5-Coder-7B, projects them with two small heads and scores them by a cosine. It is trained on a **binding table** that borrows its methods from protein engineering: verified programs (binders), counter-selection (the failing programs of the same problem), a single-token mutational scan, and focused combinatorial libraries. The same representation conditions a small cross-attention decoder (the **codeTLM decoder**) that writes programs, which are then verified by execution.

The companion theory paper (*Boltzmann Is All You Need*, [arXiv:2612.22072](https://arxiv.org/abs/2612.22072)) explains why a pair score of this kind is a free-energy-like quantity; this repository is its empirical counterpart in a domain with a cheap verifier.

| Use | Direction | What codeTLM does | Audited result |
|:---|:---|:---|:---|
| **Virtual screening** | problem to programs | rank candidate programs within a problem before running them | first correct program after 4.8 verifier calls (95% interval 4.2 to 5.4) instead of 15.5 in random order, among 112 programs |
| **Zero-shot mutational survival** | program to edits | score single-token edits of a verified program, without retraining | AUC 0.896 (0.892 to 0.900) for the pair score against 0.508 for `Qwen-7B (1-body)`, over 98,136 variants of 4,907 parents |
| **Generation** | problem to programs | sample programs from the codeTLM decoder (27.6M parameters) | 8.4% equal-weighted pass@100 on 460 held-out problems at the full training set; a value per verified hit and per GPU-second, not per program |

Every number is traceable to a source-data CSV and a script (`docs/reproducing_paper_claims.md`), and was re-derived by an independent auditor (see *Orthogonal verification* below).

## Modules

| Module | What it is | Trainable parameters |
|:---|:---|---:|
| `Qwen-7B (1-body)` | frozen Qwen2.5-Coder-7B scored on the program alone (log-likelihood ratio of the program given the problem against the program given an end-of-text token) | 0 (7,615,616,512 frozen) |
| frozen Qwen-7B | the same model's layer-18 vectors (mean over the tokens without the first token), cosine after standardisation | 0 |
| **codeTLM** (global pair head) | two towers 3,584 to 768 to 512 (GELU, dropout 0.1) and a learned temperature | 3,147,008 per tower, 6,294,016 per pair, 6,294,017 with the temperature |
| **codeTLM per-test head** | edited-program tower and test tower, learned log-scale and bias | 6,294,018 |
| **codeTLM decoder** | pre-norm cross-attention decoder, 16,000-token BPE, at most 512 tokens | 7,514,368 (7.5M), 27,631,104 (27.6M, default), 91,836,672 (92M) |

All three trained modules read the same frozen representation and are small enough to train on one GPU. The decoder's weights are trained from random initialisation on verified passing programs; it is conditioned on representations of the frozen Qwen2.5-Coder-7B.

## Install and verify

```bash
git clone https://github.com/Reddy-BIIE-ETHZ/codeTLM && cd codeTLM
pip install -e ".[verify]"             # the codetlm package (src/codetlm); needs Python 3.10+ and PyTorch
python scripts/verify_public_release.py   # about 30 seconds on a CPU, no 15 GB Qwen download
```

The check downloads the public checkpoints and compares them with the paper: the SHA-256 of all 25 files, the parameter counts (6,294,017 pair head, 6,294,018 per-test head, 7,514,368, 27,631,104 and 91,836,672 decoders), the SHA-256 of `split_v2.json`, `split_v3.json` and `E.json`, the row count of every configuration of the dataset, and the scores and logits of the heads and the decoder on a three-problem fixture of layer-18 features (`tests/fixtures/`), which must equal the values the research checkpoints gave. Use `--deep` to also rebuild the code of one variant from the dataset.

Usage statistics: `from_pretrained` also fetches the few-byte `config.json` of the weights repository, once per process, because that is the file the Hugging Face Hub counts as a model download. Nothing else is sent.

## Quick start

```python
from codetlm import GlobalPairHead
from codetlm.encoder import FrozenEncoder

enc  = FrozenEncoder(device="cuda")                                   # Qwen/Qwen2.5-Coder-7B, frozen, bf16
head = GlobalPairHead.from_pretrained("SFM-BIIE-ETHZ/codeTLM-v1", seed=0, device="cuda")
q = enc.encode([problem_text]).cuda()
P = enc.encode(candidate_programs).cuda()
order = head.score(q, P)[0].argsort(descending=True)      # run the top of this list first (about 0.019 GPU-seconds per program)
```

`python examples/quickstart_end_to_end.py` runs the whole path on one example problem: it ranks candidate programs, scores edits zero-shot, localises the failing test of an edit, samples programs from the decoder (about 0.0044 GPU-seconds per sample) and runs them in the sandbox. `--fixture` exercises the heads and the decoder without the Qwen model. The model card of the weights shows each use and explains how to read the score: **rank within a problem, never across problems with one cutoff**.

Load the evaluation sets of the paper without the 78 million training variants (a few megabytes each):

```python
from datasets import load_dataset
scan = load_dataset("SFM-BIIE-ETHZ/codeTLM-binding-table-v1", "eval_single_token_heldout", split="train")      # 98,136 held-out single-token variants
```

## Vibe coding starter prompt

Paste this into Claude Code (or another coding agent) in an empty working folder to reproduce codeTLM or to build a TLM for your own domain. The specification it points to is [`docs/build_your_own_tlm_starter.md`](docs/build_your_own_tlm_starter.md).

```text
You are my AI coding agent. I am a domain expert (an immunologist), not a programmer: explain each step in plain language before you run it, and ask me for the decisions that are scientific
(the verifier, the library design, the negatives, the evaluation, the leakage axis).
Clone https://github.com/Reddy-BIIE-ETHZ/codeTLM and read README.md and docs/build_your_own_tlm_starter.md in full, then read audit/audited_fact_sheet.md.
Choose with me one of two tasks.
A. Reproduce codeTLM: run python scripts/verify_public_release.py, then rebuild one result at a time from pipelines/ and compare it with source_data/ and audit/audited_fact_sheet.md.
B. Build a thermodynamic language model for my domain: fill in the contract table of the specification (target source, proposal agents, external verifier), lock the cluster-disjoint splits and
record their SHA-256 before any training, state the verifier's error rate, train the two small heads on frozen intermediate-layer features, and report every result next to its random level.
Rules: labels come only from the verifier; rank within a target, never across targets with one cutoff; report unfavourable results in the same words as favourable ones; never tune on held-out
data; keep a log of what was verified and what was assumed.
```

## Documentation and supplementary files

- [Supplementary File S3: complete 1-to-1 bilingual code and molecular recognition manuscript (PDF, 42 pages)](supplementary/Supplementary_File_S3_Bilingual_Manuscript.pdf)

## Repository structure

```
codeTLM/
├── src/codetlm/            model code: encoder, pair_head, per_test_head, decoder, sandbox, variants
├── pipelines/              the pipeline scripts, one folder per stage (see below)
├── figures/                locked figure scripts, figure_style.py, PNG and PDF of Figures 1 to 9 and S1 to S8
├── source_data/            the 40 audited CSVs behind every panel
├── audit/                  the audit records A1 to A5, the lock, the audited fact sheet, the methods read from the code
├── docs/                   claim-to-file map, guardrails, build-your-own-TLM recipe
├── supplementary/          Supplementary File S3 (PDF)
├── scripts/                verify_public_release.py, export_binding_table/ (including the evaluation slices), convert_checkpoints_to_safetensors.py, release_tooling/
├── examples/               quickstart_end_to_end.py
├── tests/fixtures/         the three-problem layer-18 fixture of the verification script
├── CITATION.cff   LICENSE.md   environment.yml   pyproject.toml
```

| `pipelines/` | Stage |
|:---|:---|
| `01_table_and_strengthening/` | corpus curation, test strengthening, fresh-input adjudication, the sandboxed verifier |
| `02_repertoire_dms_library/` | 7-LLM repertoire, clonotypes, single-token mutational scan, 4-arm combinatorial library |
| `03_splits_and_neighbors/` | layer-14 and 3-gram clustering, neighbour-problem panel, features, split v2 and v3 |
| `04_ranker_ablations_scaling/` | partner retrieval, 15-arm ablations, 40-decoy specification test, scaling grid |
| `05_screening_and_judges/` | virtual screening, filter orthogonality, Claude judge cascades |
| `06_tolerance_and_per_test/` | zero-shot survival readout, per-test head, cross-reactivity |
| `07_generative_decoder/` | decoder training, 5-gram novelty, split v3 scaling, GPU-second throughput |

The scripts keep the structure they had on the research cluster; paths and account codes are replaced by placeholders (`/path/to/codetlm_root`, `<SLURM_ACCOUNT>`), and no logic was changed.

## Data

The binding table is in `SFM-BIIE-ETHZ/codeTLM-binding-table-v1` , one configuration per table: `problems` (11,065), `repertoire` (1,239,280 programs of 7 open-weight models), `dms_positions` (4,969,097), `dms_variants` (78,184,337), `combinatorial_library` (12,923,568), `adjudication`, `neighbour_runs`, `cross_passing_pairs`, `neighbours`, and the held-out evaluation slices `eval_single_token_heldout` (98,136), `eval_combinatorial_heldout` (228,556), `eval_per_test_heldout` (6,539), `per_test_history_half` (6,590) and `eval_neighbours_heldout` (196,280). The repository also holds the split files (`split_v2.json`, `split_v3.json`, `E.json`) and the 40 source-data CSVs. The 91.1 million minimal-pair variants (78.2 million single-token, 12.9 million combinatorial) and their per-test verdicts were generated in this study and did not exist online before, which makes them a benchmark free of pretraining contamination. Problems come from CodeContests, TACO and APPS under their own licences, recorded per row.

Two splits are used and must not be interchanged. **Split v2** (5,808 trainable training problems; 1,861 held-out problems, 1,150 with at least one binder) is the ranker's (Figures 3 to 8). **Split v3** (6,222 training problems; 460 held-out evaluation problems: 100 easy, 120 medium, 120 hard, 120 unsolved) is the decoder scaling's (Figure 9b to 9d, Figure S8). Pass@k is reported population-weighted (0.1107, 0.1972, 0.3100, 0.3821) or equal-weighted (0.25 each).

## Reproducibility

Heads: AdamW, learning rate 5e-4, weight decay 0.01, cosine schedule over 10 epochs with 5% warm-up, batch of 128 problems from 128 different clusters, symmetric InfoNCE with up to 4 passing positives and up to 16 failing programs of the same problem plus in-batch negatives, learned temperature (initial 0.07), seeds 0, 1 and 2, epoch 3 used downstream. Frozen encoder: bf16, at most 1,024 tokens. The exact equations, shapes and hyperparameters, with `script:line` pointers, are in `audit/methods_from_code.md`. API costs in the paper are estimates reconstructed from logged token rates (no invoice was checked), and the Qwen2.5-Coder training-token count (5.5 trillion) behind the FLOPs axis is an external input from the Qwen2.5-Coder technical report.

## Orthogonal verification: two independent referees

1. **Executable referee (sandboxed, strengthened test suites).** Every program was verified by execution in an isolated sandbox (`src/codetlm/sandbox.py`). The table holds 11,065 deduplicated problems; the test suites were strengthened with 122,148 perturbed-input tests (113,409 for 5,817 of the 6,961 certified problems and 8,739 for 455 of the 549 recovered problems) whose expected output all passing references agree on. Among adjudicated variants that pass every test, the false-pass error is 7.9% to 10.0% for the strengthened suites (estimated suite error 0.70% to 0.93%), and 0 of 8,635 token-shuffled references pass every test. Over the 1,211,760 executions of the neighbour-problem panel, 2,089 ordered pairs of a program and a different problem it passes exist; 51 of them crossed the first split between training and held-out problems and none crosses split v2.
2. **Numerical referee (ChatGPT 6.1, OpenAI).** Every numerical claim, split-hygiene check, equation and source-data CSV was independently audited in clean sessions with no access to the development chats. 14,228 PASS, 427 PARTIAL, 1,084 FAIL, 646 NOT AVAILABLE over all audits and follow-ups; the table below gives the rows of the auditors' own files. The FAIL rows concern corrections that were made and are recorded in the closure notes (most are runtime differences between two executions of generated programs at the edge of the limits that never change a pass/fail bit). No auditor has re-graded the corrections; the limits that remain are stated in the paper.

| Folder | Closing tag | First audit: PASS / PARTIAL / FAIL / NOT AVAILABLE | Follow-up audits: PASS / PARTIAL / FAIL / NOT AVAILABLE |
|:---|:---|:---|:---|
| `audit/A1_binding_table/` | `audit-A1-closed` | 2276 / 31 / 6 / 64 | 2465 / 37 / 1012 / 25 |
| `audit/A2_retrieval_and_ablations/` | `audit-A2-closed` | 3557 / 81 / 36 / 374 | 2398 / 123 / 16 / 132 |
| `audit/A3_scaling_and_screening/` | `audit-A3-closed` | 1250 / 45 / 7 / 21 | 747 / 43 / 0 / 5 |
| `audit/A4_tolerance_and_mirrors/` | `audit-A4-closed`, `audit-A4-followup2-closed` | 576 / 34 / 4 / 14 | 903 / 18 / 0 / 10 |
| `audit/A5_decoder_and_manuscript_pack/` | `audit-A5-closed`, `audit-A5-followup1-closed` | 32 / 11 / 0 / 1 | 24 / 4 / 3 / 0 |

Records: [`audit/`](audit/) (read `audit/README.md` first), claim-to-file map: [`docs/reproducing_paper_claims.md`](docs/reproducing_paper_claims.md).

## Computational disclosures

All code, figures, and data analyses for this manuscript were written with LLM assistance using Claude Sonnet 5.5 (Anthropic), followed by orthogonal auditing with ChatGPT 6.1 (OpenAI). Manuscript text was written using LLM assistance as one-body proposal generators with Gemini Carbon (Google), with human verification at every step. Microsoft Word was used for final manuscript formatting and compilation.

## Citation

```bibtex
@article{reddy2026codetlm,
  title  = {Training Thermodynamic Language Models for Code by Semantic Mutational Learning},
  author = {Reddy, Sai T. and Stamkopoulos, Evangelos and Schifferli, Th{\'e}o and Bikias, Thomas},
  year   = {2026},
  journal = {arXiv},
  eprint = {2612.29391},
  url    = {https://arxiv.org/abs/2612.29391},
  note   = {ETH Zurich and Botnar Institute of Immune Engineering; code at https://github.com/Reddy-BIIE-ETHZ/codeTLM}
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

See also `CITATION.cff`.

## License

Released under the **MIT License** (see [LICENSE.md](LICENSE.md)). Third-party material keeps its own licence: the problems, tests and generated programs of the binding table carry the licence of their source in the column `source_license` (CodeContests CC-BY-4.0, TACO Apache-2.0, APPS MIT), and Qwen2.5-Coder-7B is distributed by its authors under its own licence. For enquiries: sai.reddy@ethz.ch
