# Audit bundle for A2 (packages P2 and P3): manifest

Status: built on 28 November 2026. The new parts were built on ALPS by `scripts/audit/build_bundle_A2.py` (job 4058669, 18 min 34 s, 1.24 GPU-hours billed; the second runs of `author_checks/` ran in the same job), copied to the Mac and assembled with `scripts/audit/assemble_bundle_A2.sh` together with the files inherited from the A1 bundle (version 3) and the results of gate 13 that are in the repository. The assembled bundle is 3.3 GB (`audit_workspace_A2/bundle/`; the archive and its sha256 are at the end of this file). The bundle is not committed to the repository.

Why a bundle: the heads, the features, the pools and the scores of P2 and P3 are tens of gigabytes on the scratch file system of ALPS. The committed reports let an auditor read each number but not recompute it. The bundle holds the smallest set of files from which the numbers of the two packages can be recomputed, and a sample from which the verifier can be re-run. Large files that stay on ALPS are listed with their sha256 in `HASHES_ALPS.txt`.

## Content

| Path in the bundle | Content | Size |
|---|---|---|
| `HASHES.txt` | sha256 of every file of the assembled bundle | small |
| `HASHES_ALPS.txt` | sha256 of the files built on ALPS and of the large files that stay there: the 64 program shards and 4 statement shards of gate 8 (67 GB), the variant features of gate 11 (30 GB), the variants and the scores of gates 11, 12 and 12b, every file of `gate9/final/`, every head and per-problem file of gate 13b | 84 KB |
| `HASHES_A1.txt` | The hash list of the A1 bundle (version 3), for the files copied unchanged | small |
| `HEADS_SHA256.txt` | sha256 of the three heads of gate 10, of every head of gate 13b (on ALPS and in the bundle), of the sorted list of head hashes, and of the scripts of gates 8 to 13b and of the audit scripts at the frozen commit | small |
| `split/`, `statements/`, `embeddings/`, `tables/`, `models/`, `refs/` | Copied unchanged from the A1 bundle (version 3): split v1 and v2 with hashes, the 11,065 statements, the gate 6 embeddings (layer 14 of the code model, and bge-base-en-v1.5), the tables (`problems.csv`, `programs.csv.gz` with writer, temperature and verdict string, `gate7_runs.csv.gz`, `gate7_pairs.csv`, `neighbours.jsonl`, `parents.jsonl.gz`, and the gate 4b and gate 5 tables), the bge model files and the five reference papers | 0.65 GB |
| `features/problems_layer14_mean.npy`, `problems_layer18_mean.npy`, `problems_keys.json` | Frozen statement features (mean pooling without the first token, float16, 11,065 x 3,584) in the order of the sorted keys | 80 MB each |
| `features/programs_sample.jsonl`, `programs_sample.npz` | 200 programs drawn by the smallest blake2b hash of `a2prog\|` and the key, with code, and layer 14 and layer 18 features from the gate 8 shards | small |
| `features/heldout_candidates_layer18.npy`, `heldout_candidates_meta.json` | Layer 18 features of the held-out candidates of the matched pools: the 25,737 passing and the 67,184 wrong-answer failing programs of the 1,150 held-out problems with a passing program (92,921 x 3,584, float16), with keys, kind and problem | 0.67 GB |
| `features/spec_programs_layer18.npy`, `spec_programs_keys.json` | The 4,907 programs of the specification test | 35 MB |
| `gate10/` | `heads_seed{0,1,2}.pt`, `embeddings_seed0_float32.npz` (rows of `programs.json`), `pools_*_ood*.npz` (all seeds), `pools_seed0_id.npz` and `pools_baseline_id.npz`, `per_problem_*.json`, `final_results.json`, `programs.json`, `problems.json`. The float32 embeddings of seeds 1 and 2 and the in-distribution pools of seeds 1 and 2 are not shipped | 1.0 GB |
| `gate11/variants_meta.jsonl.gz`, `summary.json` | One row per sampled variant (2,182,130): key, problem, parent, kind (library or scan), pass, role, arm, edits, Jaccard, stage | 18 MB |
| `variants/variants_sample_codes.jsonl.gz` | All 30,675 variants of the 429 parents of 100 problems (50 held out and 50 training, drawn by the smallest hash of `a2var\|` and the problem), with the saved code and the metadata | part of 266 MB |
| `variants/selection_inputs/` | For the same parents: the gate 5 records (182,513), the gate 4b verdict records and the proposals (the positions and replacement strings), from which the selection of gate 11 and the codes can be re-derived. The keys of the chosen variants follow from the order of selection: per parent, passing then failing, library then scan, by increasing blake2b-8 hash, numbered from 0 | part of 266 MB |
| `variants/heldout_sample_layer18.npy`, `heldout_sample_meta.jsonl.gz` | Layer 18 features and metadata of the 36,275 variants of 500 held-out parents (smallest hash of `a2hp\|` and the parent) | part of 266 MB |
| `gate12/scores.jsonl.gz` | The 488,380 scores of gate 12: key, kind, cond, unc, n | 12 MB |
| `gate12b/pairs.jsonl.gz`, `gate12b/scores.jsonl.gz` | The 194,939 pairs of the specification test and their conditional log-likelihoods given the statement of B. Row i of `spec_diff` in the per-problem files, and of `gate13/spec_meta.npz`, is line i of `pairs.jsonl.gz` | 5.7 MB |
| `gate13/perproblem/{main,main2,main3,main4}/` | Every `perproblem_*.npz` and `result_*.json`, the logs, `failed.json` and `held_problems.json` of the runs of gate 13 (`main`, `main2`, `main3`) and gate 13b (`main4`; its partitions p0 to p3 hold different arms) | 0.19 GB |
| `gate13/spec_meta.npz`, `gate13/held_problems.json` | Program index, problem index, kind, cosine, role and split of B of the 194,939 pairs; the 1,150 held-out problems | small |
| `gate13/heads/` | `heads_<arm>_s0_e3.pt` for the 14 trained arms: the full model, the eight removals, the four named architectures and the program-only classifier (seed 0, epoch 3) | 0.33 GB |
| `reexec_variants/problems.jsonl` | Leg 0: 300 variants (100 surviving and 100 killed of the library of gate 5, 50 and 50 of the scan of gate 4b, drawn by hash) in 90 problems, with the tests, time limits and recorded verdict letters, and the parents of the library variants with their recorded letters. Run with `scripts/audit/leg0_variants.py` | 4 MB |
| `author_checks/` | `programs_sample_rerun.npz` (a second run of `gate8_extract.py` on the 200 sampled programs), `gate12_rescore_sample.jsonl` and `gate12b_rescore_sample.jsonl` (a second scoring with `gate12_score.py` of 200 candidates and 200 pairs), `selection_check.json` (the authors' replay of the selection of gate 11 on the sampled parents), `heads_list_hash.txt`. These are runs of the authors' code, not audit evidence | 2.8 MB |
| `jobs/sacct_P2_P3.csv` | SLURM accounting of the codetlm jobs from 26 November 2026: job id, name, submit, start, end, elapsed, nodes, resources, state | 12 KB |

## Checks made by the authors while building (not audit evidence)

| Check | Result |
|---|---|
| Replay of the selection rule of gate 11 on the 429 sampled parents | 30,675 variants replayed, 30,675 saved; keys, codes, pass flags and kinds equal in all (`author_checks/selection_check.json`) |
| Second extraction of the features of 200 programs | Cosine 1.00000 at layers 14 and 18 (minimum and mean) |
| Second scoring of 200 candidates (gate 12) and 200 pairs (gate 12b) | Largest absolute difference of the summed log-probability: 1.36 (cond), 0.74 (unc), 0.73 (gate 12b cond); mean 0.067, 0.014 and 0.013. The batches differ between runs, and bf16 arithmetic depends on the batch |
| Score differences of the full model, seed 0, epoch 3, recomputed from the saved head and features | All 194,939 pairs within 0.00003 of the stored `spec_diff`; signs equal |
| Counts of held-out programs by class | 25,737 passing, 67,184 wrong-answer failing and 35,879 other failing programs in the 1,150 problems with a passing program (128,800 = 1,150 x 112). The first version of the gate 11 report gave 106,021 and 76,674, which are the counts over all 1,861 held-out problems; corrected in the gate 11 and 12 reports before the freeze |
| Training problems of gate 10 | 5,878 with a passing program, 5,808 after the 10% withheld programs are removed; stated in the gate 10 report before the freeze |

## Not in the bundle, by design

| Artifact | Consequence |
|---|---|
| The training features: the layer 18 features of the 592,176 training programs (4.2 GB) and of the 1.83 million training variants (13 GB) | No arm is retrained in the audit. The saved heads are audited against the saved features of the held-out items, and gate 13b reproduces gate 13 from the same seeds. A limit of the audit |
| The weights of Qwen2.5-Coder-7B (15 GB) | The auditor cannot re-extract features or re-score likelihoods. The authors' second runs compare two runs of the authors' code, and the items say so |
| The raw downloads of the three problem sources | Hashes and the fetch recipe are in the A1 bundle |
| The heads of seeds 1 and 2 of the ablation arms and of epochs 5 and 10; the float32 embeddings of seeds 1 and 2 of gate 10; the in-distribution pools of seeds 1 and 2 | Their sha256 are in `HASHES_ALPS.txt` and `HEADS_SHA256.txt`; the per-problem results of all seeds and epochs are in the bundle |

## Cost

| Step | GPU-hours billed |
|---|---|
| Bundle build: smoke run, full build, second runs of gates 8, 12 and 12b (job 4058669, one node, 18 min 34 s) | 1.24 (estimate before the build: 0.8 to 1.5) |

## Archive

`A2_bundle.tar` (uncompressed tar of the folder `bundle/`, 3,501,139,968 bytes), sha256 `7b1f90ba88ea91efa2584dfa8143117ebd9b8aa2e01ef8854524d2b259a8eedc`. The archive is made after the hash files `HASHES.txt` and `HEADS_SHA256.txt` are written; the scripts hashed in `HEADS_SHA256.txt` are those of commit `3d21ec9`, which are unchanged at the frozen commit.

## Version 2 (28 November 2026, for the follow-up audit)

Built on the Mac from a copy of version 1 (`audit_workspace_A2_followup/bundle/`), after the corrections, gates 9c and 13c, and the decisions recorded in `CLOSURE_NOTES.md`. The hash files `HASHES.txt` and `HEADS_SHA256.txt` are rewritten for all 1,261 files (the scripts hashed are read from the committed blobs of the follow-up tag); `HASHES_ALPS.txt` and `HASHES_A1.txt` are as before. Archive `A2_followup_bundle.tar` (uncompressed tar, 4,102,947,328 bytes), sha256 `f1480d5324a42f9ade490233fa63f0134880846acb24be17beb8ce2259ab73e9`. Additions:

| Path | Content |
|---|---|
| `gate9/retest/`, `retest2/`, `retest2b/`, `retest3/`, `retest3b/` | The selection of gates 9, 9b and 9c: `retest.json` or `retest2.json`, `gate9b_selection.md`, `gate9b_choice.json` and, for 9b and 9c, `retest2_per_problem.json` (the per-problem accuracies at every epoch); the logs of 9c |
| `gate13c/l4kind.json`, `l4kind_summary.json` | The token kind of each of the 605,733 single-token variants of the sample of gate 11 (key to kind) and the counts by role, outcome and kind |
| `gate13/perproblem/main5/` | The per-problem files and logs of the rerun of the arms with level 4 matched by token kind (gate 13c); no heads were saved |
| `features/statement_feature_maxima.json` | The largest absolute statement feature by layer and pooling, from the shards of gate 8 (the 115.9 is layer 22 with mean pooling) |
| `originals/`, `gate1/` | The original files of A1 (verdicts of gates 2, 4, 4b, 5 and 7, the problem file of gate 1, the parent file of gate 3, the interface map), gzip-compressed, from the A1 bundle (version 3). Their sha256 before compression are in `HASHES_A1.txt`: 275 of the 291 compressed files were checked against it by the authors; the 16 scan verdict files of gate 4 have their digests in `audit/A1/GATE4_SCAN_VERDICTS_SHA256.txt` |
| `jobs/sacct_P2_P3.csv` | The accounting again, with the jobs of the bundle build (4058669, completed in 18 min 34 s), gate 9c (4058837, 21 min 18 s) and gate 13c (4058839, 32 min 43 s) |

The history of the repository up to the follow-up tag is in `repo.bundle`, in the workspace folder beside `repo/` and `bundle/`.

