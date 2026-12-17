# Audit bundle for A3 (package P4, scaling): manifest

Status: built on 28 November 2026 on the Mac with `scripts/audit/assemble_bundle_A3.sh` from the repository at the frozen commit, the A2 bundle (files inherited unchanged) and the parts fetched from ALPS (token files, tokenizer, accounting). Nothing in the bundle was built on a GPU node: the grids and the extractions of P4 ran in gates 16 and 17 and their per-run files are the evidence; gates 15 and 18 ran on the Mac.

Why a bundle: the heads, the 67 GB of frozen features and the scores of the grids stay on the scratch file system of ALPS. The per-run files of the grids (the per-problem values of every metric) and the tables of gates 15 to 18 are small enough to ship, and they are what the numbers of the reports are computed from. The reports can therefore be recomputed from the per-problem values, and the nested subsets, the counts and the measures of diversity can be recomputed from the audited table. The heads cannot be retrained from the bundle; the one link back to trained heads is the reproduction of an arm of gate 13 by the endpoint cell (item P4-SA-7).

## Content

| Path in the bundle | Content | Size |
|---|---|---|
| `HASHES.txt` | sha256 of every file of the assembled bundle | small |
| `split/` | Split v1 and v2 with hashes (copied unchanged from the A2 bundle, which copied them from the A1 bundle, version 3). The split of P4 is v2 (`split_v2.json`, sha256 `2f15ecc7409e39d2fbf80a0f0c5380fadaaefbe3eb5799ad0b9ada0c91acee96`) | 1.4 MB |
| `statements/statements.jsonl` | The 11,065 problem statements | 19 MB |
| `tables/programs.csv.gz`, `problems.csv`, `passing_programs.jsonl.gz` | The audited table of A1: one row per program with its verdict string (`programs.csv.gz`, 1,239,280 rows), the problems with role, cluster and counts (`problems.csv`), and the code of the passing programs (`passing_programs.jsonl.gz`) | 28 MB |
| `gate13/spec_meta.npz`, `gate13/held_problems.json` | Index and metadata of the 194,939 pairs of the specification test; the 1,150 held-out problems | small |
| `gate13/perproblem/main4/p0/perproblem_minus_variants_s{0,1,2}_e3.npz` | The per-problem values of the arm without variants of gate 13 (seeds 0, 1, 2, epoch 3), which the endpoint cell of gate 16 must reproduce | small |
| `gate13/perproblem/main4/p3/perproblem_ref_frozen_s0_e0.npz` | The per-problem values of the no-training reference (frozen features) of gate 13, the baseline of the curves | small |
| `p4/gate15/` | `cells.json` (the rungs with their problem lists and the 36 cells; sha256 `b0170f1db49b3acaf5ddfbcbe39ba781f321518ac5c501cfe6d215abb09d92e8`), `cells_gate17.json` (the five cells of gate 17), `gate15_cells.csv` | 0.8 MB |
| `p4/gate16/main/` | The per-run files of the grids: for each of the 198 runs a `cell_<cell>_s<seed>_<mode>.json` (steps, schedule, training time, temperature, parameters, summary) and the `.npz` with the per-problem arrays; the logs of the four workers; `held_problems.json`; `failed_w*.json` | 142 MB |
| `p4/gate16/gate16_tables.md`, `gate16_cells_results.csv`, `cells.json` | The tables of gate 16 as committed, and a copy of the cells | small |
| `p4/gate17/heads_15/`, `heads_32/` | The per-run files of the heads of gate 17 on the features of the 1.5B and 32B encoders (for each encoder 15 runs, 5 cells and three seeds, as json and npz, and the no-training `cell_frozen` result; the logs of the four workers, `failed_w*.json`, `held_problems.json` and `spec_meta.npz`) | 25 MB |
| `p4/gate17/gate17_tables.md`, `sacct.txt` | The committed tables of gate 17 and the elapsed times of its jobs | small |
| `p4/gate18/` | `cell_costs.csv`, `cost_model.json`, `cost_curve.csv`, `gate18_tables.md` and `logs/` (the finished lines of the extraction logs of gate 8 (7B, 32 shards of programs and the shards of statements) and gate 17 (1.5B and 32B)) | 0.1 MB |
| `p4/ntok/programs/`, `p4/ntok/problems/` | For the extraction of gate 17: `keys_*.json` (the program keys or the problem uids of each shard) and `ntok_*.json` (the token count of each, at most 1,024) | 35 MB |
| `tokenizer/` | The Qwen2.5-Coder-7B tokenizer files (`tokenizer.json`, `vocab.json`, `merges.txt`, `tokenizer_config.json`, `config.json`); the three sizes share one tokenizer | 11 MB |
| `jobs/sacct_P4.csv` | The Slurm accounting of the jobs of gates 16 and 17 (ids, start, end, elapsed, nodes, state) | small |

## What is not in the bundle, and why

- The trained heads of the grids (198 runs of gate 16 and 30 of gate 17) were not saved by the scripts; the per-run npz files hold per-problem metrics.
- The frozen features (67 GB of the 7B encoder, and those of the 1.5B and 32B encoders), the scores, and the code of failing programs (the table has verdict strings; the code of the passing programs is in `passing_programs.jsonl.gz`).
- The raw downloads of the problem sources (as for A1 and A2) and the `refs/` folder of the A2 bundle (P4 has no number attributed to a paper; the pilot values are deck figures and are labelled as pointers).

## Hash lists

`HASHES.txt` lists the sha256 of every file of the bundle. The archive `A3_bundle.tar` has its own sha256 in `A3_bundle.sha256` in the workspace. The files copied unchanged from the A2 bundle have the hashes of the A2 bundle's `HASHES.txt` (and so of the A1 bundle, version 3).

## What the authors checked before the freeze

The commands listed in `docs/packages/P4_scaling/AUDIT_PROMPT.md` were run on the assembled bundle, and the outputs were identical to the committed ones: `cells.json` (byte for byte, sha256 above), `gate16_tables.md`, `gate17_tables.md`, `cell_costs.csv`, `gate18_tables.md` and `cost_curve.csv`. This is an author's check and is not audit evidence.
