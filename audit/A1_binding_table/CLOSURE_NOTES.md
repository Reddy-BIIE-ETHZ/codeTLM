# Audit A1 (package P1): closure notes

The auditor's files (`report.md`, `verdicts.csv`) are kept unchanged; their hashes are in `AUDITOR_FILES_SHA256.txt`. This file records the expert's decision on each finding, item by item, and the commit that carries each correction. A verdict of the auditor is never edited; a re-grading is written here with its reason.

## Decisions of 27 November 2026: the two FAIL items

| Item | Finding of the auditor | Decision | Correction |
|---|---|---|---|
| CL-4-T28 | Stage 1 arm A totals stated as 6,743,761 and 3,725,772 (products of rounded shares); exact 6,744,693 and 3,726,566 | Corrected | `gate5_report.md`: exact counts from the cells table, with the final-library counts (6,960,153 and 3,937,530) |
| CL-4-P67 | Whole-interface level stated as 25 to 310 positions; it is 5 to 310 | Corrected | `gate5_report.md`: 5 to 310, with the reason (the level holds every interface size that is not a ladder level) |
| CL-7-R2-S5 | "At least 94% up to 6 edits" holds for the control arms only; arm A at 6 edits is 0.907 | Corrected; the rescue statement ("under 1.2%") dropped from the outline | `OUTLINE.md` R2: arm A 0.907 at 6 edits, control arms 0.994 at 2 and 0.941 at 6. A table of gate 5 counts by the number of edits that failed alone is added to the bundle (`tables/gate5_by_failing_alone.csv`, `scripts/audit/build_bundle_A1_failing_alone.py`) so that the rescue statement of the gate 5 report can be checked |
| CL-7-R2-S7 | 6.8 and 3.7 million mixed two snapshots | Corrected | `OUTLINE.md` R2: final library, 7.0 and 3.9 million passing arm A variants and those below Jaccard 0.8. The same pair in the reference values of the specification is corrected |

The aggregates CL-4 and CL-7 stay FAIL in the auditor's file. They are re-graded at closure only after the corrections are committed and checked.

## Check of the rescue statement with the added table (27 November)

`tables/gate5_by_failing_alone.csv` (all stages pooled) gives, for variants with at least one edit that failed alone, a passing share of at most 0.0122 up to 6 edits in arms B and C (arm B, 6 edits, one such edit: 10 of 823), and 0.0011 to 0.0049 in arm D. The gate 5 report said "fewer than 1.2%"; 1.22% is above that by rounding, so the sentence is corrected to "at most 1.22%". The table row ("0.012 or less") stands.

## Decisions of 27 November 2026: the ten PARTIAL items (all approved by the expert)

| Item | Decision | Done |
|---|---|---|
| SA-4 | The gate 4 adjudication sample is not in the bundle: recorded as a limit; Leg 0 in a container re-runs the gate 5 sample made by the same procedure | Limit recorded |
| SA-11 | Add the bge-base-en-v1.5 files so the independent embedding can be re-run on CPU | Bundle v2 `models/bge-base-en-v1.5/` |
| SA-13 | Neighbour lists do not reproduce exactly from float16 embeddings (136 order, 14 membership, gaps at most 0.00001): recorded as a limit; float32 from P2 on | `gate6_report.md`, `gate7_report.md` |
| CL-1 | Wilson interval 28 to 65% (was 27 to 66%); 28,829 s (was 28,830); raw downloads described by hashes and a fetch recipe | `gate1_report.md`; bundle v2 `raw/RAW_DATA.md` |
| CL-2 | Add the gate 4 per-variant table and the job accounting | Bundle v2 `tables/gate4_variants.csv.gz`, `jobs/sacct_P1.csv` |
| CL-3 | 10.5 GPU-hours per million for verification, 10.7 for the whole stage; factor 2.7 for verification, 2.8 for the whole; add the per-position pattern of essential positions | `gate4b_report.md`; bundle v2 `tables/position_patterns.csv.gz` |
| CL-5 | Add the encoder's configuration; re-draw the bge calibration with saved indices; write the classification of the reading | Bundle v2 `models/Qwen2.5-Coder-7B_config.json`, `calibration/`; `results/gate6/reading_classification.md`, `gate6_report.md` |
| CL-6 | Exact partial-binder counts (76,920); the verdict profile relabelled, with the profile over failing pairs added (rank 1: 0.053 pass); node count covered by the job accounting | `gate7_report.md` |
| CL-8 | Covered by CL-2 and CL-3 | Bundle v2 |
| CL-9 | Add the papers of Mason et al. (2021) and Taft et al. (2022) | Bundle v3 `refs/` (the PDFs were supplied by the expert on 27 November; this row said "waiting" until the follow-up audit flagged it, DIFF-CLOSURE-STATUS-F) |

The classification of the reading changed a count in the gate 6 report: of the 11 closest pairs, 2 are a rule change or a sequel and 3 share a story with a different task (the report had said four siblings). It also found one pair of held-out problems that appear to be the same problem in two sources (`taco:train:00003:1711`, `code_contests:train:00009:340`), both held out.

## Decisions of 27 November 2026: the NOT AVAILABLE items (approved by the expert: items 5 to 9, and route (a) for Leg 0)

| Group | Rows | Decision | Done |
|---|---|---|---|
| Re-execution (Leg 0) | L0-*, SA-2, SA-9, CL-1 controls, CL-4 adjudication rows, CL-6-P31, CL-7-R2-S8 | Route (a): a Linux container with no network on the expert's Mac (Docker Desktop or OrbStack), run by the auditor | `scripts/audit/leg0_container.sh`; `leg0_rerun.py` extended to the re-run adjudications |
| Gate 4 per-variant verdicts | CL-2 rows, CL-8-figS5 | In bundle v2 | Re-checked in the follow-up audit |
| Independent re-embedding | L2-B-CPU | bge files in bundle v2 | Follow-up audit |
| Citations | CL-9 | Mason et al. 2021 and Taft et al. 2022 added | Bundle v2 and v3 `refs/` |
| Gate 4 adjudication records | SA-4-ADJ, CL-2-R07, CL-3-P06, CL-8-figS1 | Re-run with every pair recorded | Bundle v3 `adjudication/`; reproduces the original (425 against 422 in one stratum, identical in six) |
| The 24-edit difference | SA-9-RECORDED-24 | The full gate 5 adjudication re-run with every pair recorded | Bundle v3 `adjudication/`; 708 of 2,744 against 709 originally. The 38% of the 100-pair sample of bundle v1 was a fluctuation of that smaller sample (the full-sample interval is 0.242 to 0.275) | Superseded: see the follow-up section; the follow-up audit found that the two samples are different populations, and the word fluctuation is withdrawn. |
| Original files | CC-* | Shipped compressed | Bundle v3 `originals/` |
| Gate 1 provenance | CL-1-P02, P04, P08 | Controls and strengthening records shipped | Bundle v3 `gate1/` |
| Generation cost per program, interface map | CL-2-P01, CL-3-P07 | GPU seconds per program added; interface map shipped | Bundle v3 |
| Raw downloads | SA-1-RAW | Limit | Recipe and hashes in bundle v2 `raw/` |

## Decision of 27 November 2026: the duplicate held-out problem

`taco:train:00003:1711` and `code_contests:train:00009:340` appear to be one problem in two sources that deduplication did not merge; both are held out in split v1 and v2. Decision of the expert: report it, do not merge. Split v2 and its hash stay unchanged; the held-out set counts this problem twice, and every evaluation on split v2 states it.

## Follow-up audit of A1 (27 November 2026): findings and decisions

Auditor's files: `followup/verdicts_followup.csv`, `followup/report_followup.md`, with `followup/AUDITOR_FILES_SHA256.txt`; the Leg 0 differences are in `followup/leg0.csv`. The audit ran on tag `audit-A1-followup-frozen` (`df4942e`). Scoped re-grades of the first audit's non-PASS rows: 62 PASS, 32 PARTIAL, 1 FAIL, 6 NOT AVAILABLE (101 rows); with the new rows of the follow-up the file has 2,465 PASS, 37 PARTIAL, 1,012 FAIL (1,010 of them single Leg 0 differences) and 25 NOT AVAILABLE.

### The two FAIL items

| Item | Finding | Decision | Correction |
|---|---|---|---|
| DIFF-SPEC-STALE | The row above the corrected one in the specification repeated "at least 0.94; under 0.012" | Corrected | `SPECIFICATION.md` and `SPEC_STARTER_PROMPT.md`: 0.907 (1,060,742 of 1,169,456); 10 of 823 (0.012) |
| SA-9-RECORDED-24 | The 100-pair sample at 24 edits (33 of 86, interval 0.288 to 0.489) does not contain the report value 0.258 | The two samples are different populations; the word "fluctuation" in the notes above is withdrawn | `scripts/audit/a1_stage_split_24.py` replays the sampler over the bundle's gate 5 originals: the 100 slots are 70 from stage 1, 6 from stage 2 and 24 from stage 3 (86 usable pairs: 60, 6, 20), the replayed parents match all recorded parents, and the number of variants seen (600,602) equals the recorded one. Stages 1 and 2 give 19 of 66 = 0.288 (0.193 to 0.406), which contains 0.258. Stage 3 gives 14 of 20 = 0.700 (0.481 to 0.855), from 20 different parents |

The 8-edit level also changed by one pair in the full re-run (341 against 340), which the notes above did not say.

### Stage 3

The original adjudication drew from stages 1 and 2 only; the gate 5 report says so. The 24 stage 3 variants in the old sample show a share not equivalent of 0.70, against 0.29 for stages 1 and 2. Stage 3 holds 120,414 of the 600,602 passing arm A variants at 24 edits and belongs to the final library. Decision of the expert: adjudicate stage 3 (same procedure and seed, stage 3 files only, every pair recorded). Run on ALPS (job 4053165, one node, 1 min 51 s; `scripts/audit/adj_s3.sbatch`, `build_bundle_A1_adjud.py` with ONLY_S3=1; N=3000, 500 controls). Stage 3 holds variants at two levels only, 24 edits (120,414 passing) and the whole interface (42,280 passing). Result (`stage3/adjudication_sample.md`; the pair records, 51 MB, are in `data/A1_adj_s3/adjudication_pairs.jsonl`, sha256 in `stage3/SHA256.txt`):

| Level | Sampled | Adjudicated | Not equivalent | Share (95% interval) |
|---|---|---|---|---|
| 24 edits | 3,000 | 2,745 | 713 | 0.260 (0.244 to 0.276) |
| whole interface | 3,000 | 2,527 | 400 | 0.158 (0.145 to 0.173) |
| control, a parent against itself | 500 | 419 | 1 | 0.002 (0.000 to 0.013) |

The stage 3 variants behave like those of stages 1 and 2: 0.260 against 0.258 at 24 edits (708 of 2,744) and 0.158 against 0.152 at the whole interface (383 of 2,521). By Jaccard to the parent the share at 24 edits is flat (0.22 to 0.28 for every bin between 0 and 1.0). The report value and the final library are therefore not affected by stage 3. The control has one parent of 419 that differs from itself on a fresh input (0.002), against none of 1,626 in the original; this is a nondeterministic program or a timeout, and the interval contains zero.

Unexplained: the 20 stage 3 pairs of the old 100-pair sample have 14 not equivalent (0.70). If they were a uniform draw from the stage 3 variants at 24 edits (share 0.260), 14 or more of 20 has probability 5e-5. The replay of the sampler matches the recorded parent of all 86 usable slots, and the Jaccard of the 20 variants (0.48 to 0.76) lies inside the range where the new sample shows 0.22 to 0.28. The explanation that the old sample mixed populations stands for the difference between 38% and 26% only in part: stages 1 and 2 of that sample (19 of 66, 0.288) contain the report value, but the stage 3 slice is an outlier that this note does not explain.

### The PARTIAL items

Corrected (decision of the expert, 27 November):

| Item | Correction |
|---|---|
| SA-13 | "cosine gaps at most 0.00001" is 0.000011 (measured 1.0997e-5): `gate6_report.md`, `gate7_report.md` |
| CL-5-T17 | Three runs of the main script, not four (job accounting: two FAILED, one COMPLETED), plus three short jobs of about 35 seconds: `gate6_report.md` |
| CL-9-P1-Taft | The molecular sentence said Taft found rescue at two positions. Taft kept positions 486 and 496 fixed because single mutations lost ACE2 binding; both are mutated in Omicron, which the authors cite as an effect of epistasis; the paper does not test rescue there. Rewritten in `P1_PACKAGE.md` |
| CL-3-P01 | The 300 GPU-hour extrapolation and the 980 GPU-hour estimate are labelled as figures of the day whose rates and counts were not saved: `gate4b_report.md` |
| Manifest hash row | The 16 gate 4 scan verdict files were not in `HASHES.txt`. Their sha256, taken after the fact and checked against the shipped copies (16 of 16 match), are in `GATE4_SCAN_VERDICTS_SHA256.txt`; `BUNDLE_MANIFEST.md` says so |
| CL-4-T49, T52, P57, CL-6-P31 | The full re-run differs from the printed table by one pair at 8 edits (341 against 340), at 24 edits (708 against 709), in the generated stratum (625 against 624) and the unlabelled stratum (324 against 325; share 0.415 against the printed 0.417), and in two clonotype counters. A paragraph in `gate5_report.md` states this; the printed values are those of the original run |
| DIFF-CLOSURE-STATUS | The row that said "waiting for the PDFs" now says they were supplied |
| F-CLOSURE-G5-POPULATION | Answered by the stage split above |

Recorded as limits, because the records no longer exist:

| Item | Limit |
|---|---|
| CL-1-P04 | The early-stage gate 1 problem files (`problems_gate1.jsonl`, `problems_included.jsonl`) are absent; only the final combined file is shipped |
| CL-1-P05 | The candidate denominators 2,000 and 1,451 and the looser counts 603 and 818 cannot be recomputed from the controls and strengthening files, which cover original problems only; the 24 statement snippets have no saved judgement labels |
| CL-2-P03, CL-3-T01 | The proposal logits, the token ranks and the compilation checks of gate 4 and 4b were not kept, so the highest-ranked replacements cannot be regenerated |
| CL-5-T32 | The first calibration draw (99.9th percentile 0.812) is absent; the re-draw with saved indices gives 0.811 |
| F-G5-SELECTION | The edit-index to replacement mapping files are not shipped, so the variant code cannot be rebuilt from the original edit lists |
| CL-2-R07, CL-7-R2-S1, SA-4-ADJ, CL-8-figS5 | The per-variant records of the original 20,000-variant gate 4 adjudication (0.107, 14,777, 1,772, 3,411, 40) were not kept. The value stays in the reports, labelled as the original measurement; the stratified re-run in the bundle reproduces its own strata and is a different sample |
| CL-6-P31 | The share of parents that pass the tests of another problem without being equivalent was not measured |
| CL-1-T04, L0-SANDBOX | The hostile-program probes of gate 1 are not repeated by the container runner, and no individual probe record exists |
| CL-1-P07 | The raw paired verdicts of the runner calibration (1,431 of 1,431) are absent |
| SA-1-RAW | The raw downloads are not in the bundle (hashes and fetch recipe only) |
| CC-ARCHIVE | The original audit archive cannot be authenticated from its unpacked files |
| DIFF-README-ALPS-TEST | The numbers of the earlier ALPS test of the Leg 0 runner have no retained log and are removed from the README |
| AUD-OUTPUT-TAILS | Adjudication outputs are kept to 200,000 characters; 242 fields reach the cap in 64 pair records (52 judged equivalent on equal capped prefixes); whether any suffix differs is unknown |

### Leg 0 in the container

Reference programs: 20,880 test results, 0 differences. Generated programs: 3,000 programs, 152,240 test results, 761 differ in 39 programs, all in the direction of timeout or runtime error; one pass/fail bit of 3,000 changes (`code_contests:train:00008:323|phi4|2`, 6 timeouts of 40 tests). Adjudication pairs: 0.24% to 0.27% of the test results differ, 6 programs differ in output text only. The detail run (`scripts/audit/leg0_detail.py`, an author's check, not audit evidence) re-ran each differing program three times, one at a time, with the same limits, and recorded the run time and exit status of every test. It was stopped after 10 of the 39 generated programs (the first 10 of the list, `followup/leg0_detail/leg0_detail.jsonl`), on the expert's decision that the pass/fail bit of the binding table is verified well enough (1 of 3,000 programs flips) and that waiting about 1.5 more hours would only refine four PARTIAL rows. What the 10 show:

| Programs | Container, three runs, against the letters recorded on ALPS | Reading |
|---|---|---|
| 4 (`code_contests:train:00033:18` draws 9 and 15, `code_contests:test:00000:19`, `code_contests:train:00012:330`) | Recorded timeout, runtime error after 0.001 s (16 MB) at the same tests in every run | The program stops at once in the container's Python 3.12 and hangs on ALPS: a difference of interpreter version, deterministic |
| 2 (`code_contests:train:00000:219`, `code_contests:train:00023:40`) | All 40 to 60 letters identical in all three runs | Reproduced exactly; the single test that differed in the audit's run did not recur |
| 4 (`code_contests:train:00028:182`, `code_contests:train:00020:96`, two programs of `code_contests:train:00027:115`) | Programs that run close to the time limit (up to 4.02 s of 4 s; one at 1.9 GB resident against the 2 GB limit): tests recorded as timeout now crash, complete with output or pass, and in two runs one or two tests that were crashes or completed now time out | Timeouts and completions exchange places in both directions among the ALPS record, the audit's run and these runs: the verdict of a program at the time limit depends on the speed of the machine |

None of the 10 changes the pass/fail bit: each has timeouts or crashes in the record. The differences of the audit run are of two kinds, a program that fails in either of two ways (interpreter version, memory limit) and a program that sits at the time limit; a program can cross the line between passing every test and failing one only if it has a test near the limit, and one of 3,000 did (the program named above, which passed all 40 tests on ALPS and timed out on 6 under the audit's load).

The 20 stage 3 pairs of the old sample were re-run in the container (`scripts/audit/leg0_pairs_check.py`): the equivalence call of all 20 reproduces (14 not equivalent, 6 equivalent) with no status difference. The old record is therefore right and the oddity of that slice (0.70 against 0.260 in the adjudication of stage 3) lies in the draw, not in the execution.

The runner now also regenerates the determinism check, the shuffled-token negative control and the four mutants of gate 1 from the uid (`gate1_controls_portable.py`, a verbatim copy of the generators); they are run as an author's check, and the auditor of A2 repeats them.

## Controls of gate 1 in the container (author's check, 27 November 2026)

`leg0_rerun.py` with the added controls, run on the first 20 problems of the re-execution sample (`followup/leg0_controls.csv`): the first reference run again (determinism) reproduces the recorded verdicts and output hashes for 14 problems (560 test results, 0 differences); the shuffled-token negative control, regenerated from the uid, was run for 14 problems and none passes every test (560 results, 0 differences from the record); the four mutants per problem, regenerated from the uid, reproduce the recorded verdicts exactly (2,240 results, 0 differences); the reference programs reproduce (2,800 results, 0 differences). The generated programs of these 20 problems show 212 differing results in 4 of 400 programs (the same two kinds of difference as above). The auditor of A2 repeats this run on the full sample.

## Closure of A1 (27 November 2026)

| Run | Items | PASS | PARTIAL | FAIL | NOT AVAILABLE |
|---|---|---|---|---|---|
| First audit (frozen `f059ed7`), top-level items | 23 | 9 | 10 | 2 | 2 |
| First audit, all rows | 2,377 | 2,276 | 31 | 6 | 64 |
| Follow-up audit (frozen `df4942e`), re-graded rows of the first audit | 101 | 62 | 32 | 1 | 6 |
| Follow-up audit, all rows (1,010 of the 1,012 FAIL rows are single Leg 0 differences) | 3,539 | 2,465 | 37 | 1,012 | 25 |

State at closure, author's reading (the auditor's verdicts are not edited and no auditor has re-graded the corrections):

- Both FAIL items of the follow-up are dealt with: the stale specification row is corrected; the 24-edit sample is explained for stages 1 and 2, stage 3 is adjudicated (0.260) and the one slice of 20 stage 3 pairs that stays an outlier (0.70) is stated as unexplained, with the record shown to reproduce 20 of 20.
- The PARTIAL items are text corrections, applied, or limits, listed above with the reason the records no longer exist.
- The NOT AVAILABLE items are limits: raw downloads, hostile-program probes, the gate 1 runner calibration, the original unstratified gate 4 adjudication, the original archive bytes, output tails beyond 200,000 characters.
- Leg 0 in the container: references and controls reproduce exactly; of 3,000 generated programs, 39 differ in some test (interpreter version, memory limit, time limit), and one of 3,000 changes the pass/fail bit.
- The binding table stands as measured, with these limits stated in the reports. Open for the paper: none of the corrections changes a number in a figure of P1 except those already applied.

The closure is tagged `audit-A1-closed`. Packages P2 and later cite A1 by that tag.

## Still to decide

Nothing for A1. The next audit is A2 (packages P2 and P3, closing at the Lock).
