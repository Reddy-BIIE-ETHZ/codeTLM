# Audit bundle for A1 (package P1): manifest

Status: built on 26 November 2026 on ALPS (jobs 4044129 and 4044131) and unpacked locally in `data/A1_bundle/bundle/` (archive `A1_bundle.tar.gz`, about 180 MB; sha256 `022662f4a77e7f7d7106682403da4da6fca84903b133ba01caa5877f44fd6539`; the archive was re-made locally after the three reference papers were added under `refs/`). Builders: `scripts/audit/build_bundle_A1.py`, `build_bundle_A1_adjud.py`, `build_bundle_A1_extra.py`. The bundle is not committed to the repository (it is large); the audit uses the archive beside the checkout.

Why a bundle: the committed reports let an auditor read each number but not recompute it, because the verdicts, programs and features are tens of gigabytes on the scratch file system of ALPS. The bundle holds the smallest tables from which the numbers of the package can be recomputed, and a sample from which the verifier can be re-run. Large files that stay on ALPS are listed with their sha256 in `HASHES.txt`.

| Path in the bundle | Content |
|---|---|
| `split/` | `split_v1.json` and `split_v2.json` with their sha256, `moved.json` |
| `statements/statements.jsonl` | The 11,065 statements (for the independent encoder) |
| `embeddings/` | Standardised TLM-encoder embeddings (11,065 x 3,584, float16), the independent-encoder embeddings (bge-base-en-v1.5, 768, float16) and `uids.json` |
| `tables/problems.csv` | One row per problem: source, test source, certified, recovered, stratum, tests, time limit, role in v1 and v2, cluster, programs and passing programs |
| `tables/programs.csv.gz` | One row per program (1,239,280): lineage, temperature, draw, new tokens, verdict string per test |
| `tables/passing_programs.jsonl.gz` | The 172,619 passing programs with their code (for the clonotype step) |
| `tables/parents.jsonl.gz` | The 30,294 parents with their code and clonotype size |
| `tables/clonotype_levels.jsonl` | Clonotypes per problem at three levels and three thresholds, among all, passing and failing programs |
| `tables/position_classes.csv.gz` | Per parent: positions, alternatives, alternatives passing every test, counts by class, and per position alternatives/passing |
| `tables/gate5_cells.csv`, `gate5_by_parent.csv.gz` | Variants and passing variants by stage, arm and edit distance, with the basin and additivity tallies; the same by parent |
| `tables/gate5_by_failing_alone.csv` | Added after the audit (27 November): variants and passing variants by stage, arm, edit distance and the number of edits that failed alone |
| `tables/neighbours.jsonl`, `gate7_runs.csv.gz`, `gate7_pairs.csv`, `gate7_bins.csv` | Gate 6 nearest-problem lists; the 1,211,760 gate 7 runs; the passing cross-problem pairs; tallies by bin |
| `reexec/problems.jsonl` | Re-execution sample: 150 problems (by hash) with tests, time limit, reference programs, the control record of gate 1, and 20 generated programs each with the recorded verdict letters |
| `reexec/adjudication_pairs.jsonl`, `adjudication_sample.md` | About 900 pairs of parent and variant (100 per edit-distance level, arm D and control) with the fresh inputs and the recorded verdicts and output hashes |
| `refs/` | The three papers in the paper folder that the molecular mirror may cite: dtSFM, vibe coding SFMs, Vaswani et al. 2017 |
| `HASHES.txt` | sha256 of the verdict files, program files, proposals, parent and problem files, and the gate 6 outputs left on ALPS. Not in it: the 16 gate 4 scan verdict files; their sha256, taken after the fact on 27 November 2026 and checked against the shipped copies, are in `audit/A1/GATE4_SCAN_VERDICTS_SHA256.txt` |

Not in the bundle: the raw downloads of APPS, TACO and CodeContests (hashes in `results/gate1/data_manifest.json`), the gate 4 adjudication sample, and the gate 4b proposal files. Items that need them are NOT AVAILABLE by design and are recorded as limits of the audit.

## Version 2 (27 November 2026, after the review of the first audit)

Built by `scripts/audit/build_bundle_A1_v2.py` on ALPS (job 4052105) from a copy of version 1, with `refs/` added locally; unpacked in `data/A1_bundle_v2/bundle_v2/`; archive `A1_bundle_v2.tar.gz`, sha256 `4ecb2a72168172ebe5508ce3bdce70aa6e97185c670564ec931741bed4a67066`. Additions:

| Path | Content |
|---|---|
| `tables/gate4_variants.csv.gz` | Gate 4, 3,698,849 variants: operator, declared effect, position, number of edits, verdict string |
| `tables/position_patterns.csv.gz` | Gate 4b, one character per position: E essential with every alternative failing every test, e essential with some test passed, N neutral, I interface, U unclassified |
| `tables/gate5_by_failing_alone.csv` | Gate 5 counts by the number of edits that failed alone |
| `models/bge-base-en-v1.5/` | The independent encoder's files, for the CPU re-embedding of Leg 2 (b) |
| `models/Qwen2.5-Coder-7B_config.json` | The configuration of the TLM's encoder (not its weights) |
| `calibration/bge_random_pairs.npz`, `bge_random_pairs_summary.json` | 2,000,000 random pairs with saved indices and their bge cosine |
| `jobs/sacct_P1.csv` | SLURM accounting of the 329 codetlm jobs from 21 to 27 November |
| `raw/RAW_DATA.md` | The raw downloads: hashes in `results/gate1/data_manifest.json` and the fetch recipe |

The papers of Mason et al. (2021) and Taft et al. (2022) were added to `refs/` locally on 27 November.

## Version 3 (27 November 2026, for the NOT AVAILABLE items)

Built by `scripts/audit/build_bundle_A1_v3.py` on ALPS (job 4052155) from a copy of version 2, with `refs/` (five papers) added locally; unpacked in `data/A1_bundle_v3/bundle_v3/`; archive `A1_bundle_v3.tar` (uncompressed tar, 1.6 GB), sha256 `13cdb4d0af1cecd09eef3c6c9fb24f348023bb074d660d4fbf3721b971d713b3`. Additions:

| Path | Content |
|---|---|
| `originals/` | The original files, gzip-compressed: verdicts of gates 2, 4, 4b, 5 and 7, the problem file of gate 1, the parent file of gate 3, the interface map of gate 4b. Their sha256 before compression are in `HASHES.txt` |
| `gate1/` | `controls.jsonl.gz` and `strengthen.jsonl.gz`: the full control, mutant and strengthening records |
| `tables/programs.csv.gz` | Rewritten with the model, the GPU seconds and the task of each program |
| `adjudication/adjudication_pairs.jsonl` | The gate 5 adjudication re-run on 27 November with the same reservoir seed, sample sizes and files as the original (stages 1 and 2): 25,916 pairs, every pair recorded |
| `adjudication/adjudication_pairs_gate4.jsonl`, `verifier_error_strata.*` | The gate 4 adjudication by suite stratum re-run with the same seed and sample size, every pair recorded |

The re-runs reproduce the originals: the same variants were sampled at every level (passing variants seen per level identical, 25,916 pairs), and the counts of pairs not equivalent are identical at every level except 24 edits (708 against 709 of 2,744); in gate 4 they are identical in six strata and 425 against 422 in the stratum `generated`. The small differences are verdicts near the time limit.
