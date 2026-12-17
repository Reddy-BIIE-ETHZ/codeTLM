# Audit A2 (packages P2 and P3): closure notes

The auditor's files (`report.md`, `verdicts.csv`) are kept unchanged; their hashes are in `AUDITOR_FILES_SHA256.txt`. This file records the expert's decision on each finding and the commit that carries each correction. A verdict of the auditor is never edited; a re-grading is written here with its reason, and the follow-up audit re-grades the rows that are not PASS.

The audit ran on tag `audit-A2-frozen` (`346674a`) with the bundle of `BUNDLE_MANIFEST.md`. Tally of the 45 requested items: 22 PASS, 16 PARTIAL, 7 FAIL, 0 NOT AVAILABLE. Tally of all 4,048 rows: 3,557 PASS, 81 PARTIAL, 36 FAIL (21 of them single timeout letters of Leg 0), 374 NOT AVAILABLE (361 are chain-of-custody rows for the original files of A1, which the bundle did not ship). Every table of gates 10, 13 and 13b reproduced from the supplied scores; no leakage across the split was found (no cross-split pair, no variant crossing the problem split).

Decisions of 28 November 2026 (the expert's word, after reading the findings; computations that the decisions ordered are written into the packages before they ran).

## The seven FAIL items

| Item | Finding of the auditor | Decision | Correction or result |
|---|---|---|---|
| P3-SA-6 | Level 4 matching of the package (parent, token kind, edit distance) is not what the code does: single-token variants are pooled by parent, library variants by parent and number of edits | Compute the matched statistic and keep both | `P3_PACKAGE.md` decision 12 (written before the run); gate 13c (`gate13c_report.md`, `results/gate13/gate13c_tables.md`, `results/gate13/main5/`): full model 0.897 as implemented and 0.892 matched, program-only classifier 0.913 and 0.907; ordering unchanged at epochs 3, 5 and 10; the rerun reproduces the five metrics of gate 13b to 0.000000. `gate13_report.md` states that token kind was not used in level 4 as implemented |
| P3-SA-17 | Cost: gate 13 smoke tests 2.06 GPU-hours by the accounting against 1.88 in the ledger; P3 21.88 against 21.65; the one-body all-pairs cost 424.3 against 423 | Correct | The ledger value 1.88 was an arithmetic error (its own note adds to 2.07). Ledger rows of gates 11, 12 and 13 corrected to the accounting (6.39, 4.77, 2.06); P3 before the audit 21.88; reports of gates 11, 12, 13, 13b and `P3_PACKAGE.md` corrected (commit `3489a1f`). The ratio of about 5,100 stands (5,142 from the unrounded rates) |
| P2-SA-7 | The inner training masks of gates 9 and 9b admit 57,011 programs that gate 10 withholds (12,694 passing and 44,317 failing); 254 of the 2,480 programs of the first replayed batch are among them. The failing count 460,014 includes 6,913 failures of 70 problems that cannot train (453,101 for the 5,808). 304 eligible problems are dropped from the batches of every epoch and 182 to 188 are not sampled by epoch 3 | Re-run the selection; correct the descriptions | Gate 9c (decision 20 written before the run): the rule now gives layer 22 with 5e-4 in round 1 and layer 18 with 1e-3 in round 2, both at epoch 4, within 0.0011 of each other and of the recipe; layer 22 was not run at 1e-3. Decision 21: keep the recipe (layer 18, 5e-4, epoch 3), report gate 9c next to gate 9b, no re-run of gates 10 and 13. The counts and the batching facts are in `gate10_report.md`; the limit is in `gate8_gate9_report.md` |
| P2-CL-2 | The seed 0 interval of the shuffled problem-to-program R@10 (0.020 to 0.037) lies above 10/512, not around it; the bound of 0.012 on the spread of seeds holds out of distribution only (in distribution the R@1 range is 0.026, the shuffled same-problem accuracy 0.016) | Correct | `gate10_report.md` (the shuffled control is close to, and just above, the random level; the seed spread is stated by distribution) |
| P3-CL-2 | Gate 13 cost; "equal to three decimals" for the fixed temperature; "level with the full model" and "unchanged" where signed effects are shown; the epoch ordering is not invariant (the program-only classifier is 0.001 below the full model at epoch 10); the token kind omission | Correct | `gate13_report.md`: costs, wording with the signed values, the epoch statement, and the definition of level 4 (commit `3489a1f`) |
| P3-CL-3 | Gate 13b: the primary B-split counts need their denominator; the shuffled range excludes the program-only head (0.5) and JEPA-like (0.304); the heads of gate 13b are not the same physical run as gate 13; P3 total | Correct | `gate13b_report.md`: both denominators (29,619 and 148,357 among the primary pairs; 32,355 and 162,584 among all kept pairs), the shuffled values by arm, "second run with the same seeds", the total 21.88 (commit `3489a1f`) |
| P3-CL-4 | Package: the cost totals, the earlier feasibility paragraph (before the exclusion of the hidden positives), the token-kind prescription | Correct | `P3_PACKAGE.md`: totals, the shuffled statement, decision 12, the audit sections. The feasibility paragraph keeps its date and its stage (195,039 failures before the exclusion of the hidden positives; 194,939 pairs after it) |

## The sixteen PARTIAL items

| Item | Finding | Decision | Done |
|---|---|---|---|
| P2-SA-2 | The shards of gate 8 and the arrays of layers 10, 22 and the last token are not in the bundle | Recorded as a limit | Hashes of every shard are in `HASHES_ALPS.txt` |
| P2-SA-3 | The maximum 115.9 is at layer 22 and cannot be checked from the bundle | Add the maxima by layer and pooling | `results/gate8_statement_feature_maxima.json` (from the shards on ALPS); `gate8_gate9_report.md` states the layer |
| P2-SA-8 | The per-problem files of gate 9b are not in the bundle, so the standard errors cannot be regenerated | Ship them | `retest2_per_problem.json` of gates 9b and 9c in `results/gate9/` and in the follow-up bundle |
| P2-SA-9 | The export has no history, so the order of events cannot be checked | Ship the history | A git bundle in the follow-up workspace |
| P2-SA-14 | The independent encoder on CPU moves one problem across the 0.86 boundary (413, 561, 157, 19 against 413, 562, 156, 19) | Recorded as a limit of precision | The bin counts in `gate10_report.md` are those of the saved embeddings; the CPU counts are in the audit report |
| P2-CL-1, P2-CL-3 | Granular rows: the origin of 115.9, the 7.6 billion parameters of the encoder (7.07 billion for the transformer module, 7.62 billion with the output matrix), and sentences with causal wording | Correct | `P2_PACKAGE.md`, `gate8_gate9_report.md` |
| P3-SA-5 | 176,827 training variants descend from 2,465 parents in the 10% withheld by program; no variant crosses the problem split | Recorded | P3 has no in-distribution evaluation, so the withheld programs matter only to P2; stated in `P3_PACKAGE.md` and in the follow-up prompt |
| P3-SA-7 | One problem differs (calls 1.220 against 1.237) because two candidates score 6e-8 apart in the recomputation | Recorded as a limit | The ranking of tied float16 scores is not reproducible below 1e-7; the difference concerns one problem of 1,150 |
| P3-SA-12 | The B-split counts apply to the primary pairs only | Corrected | `gate13b_report.md` |
| P3-SA-16 | The shuffled range excludes the program-only head | Corrected | `gate13b_report.md`, `P3_PACKAGE.md` |
| P3-CL-1 | The average of 204 tokens is for the 131,758 ordinary programs; "only because they are shorter" is stronger than a comparison of means supports | Corrected | `gate12_report.md` states the populations (used and unused wrong-answer programs) |
| P3-CL-5 | The outline R3 still quotes split v1 | Corrected | `OUTLINE.md` states the scope; the text is rewritten from the audited tables when it is written (the figure rule: text after the audit) |
| P3-CL-6 | The GenLoop paper is not in `refs/` (7.5% to 36%); 0.006% is a calculation, not a quotation | Open | The expert supplies the paper or the sentence is dropped before the text is written |
| P3-CL-7 | The fixed-temperature equality and the epoch invariance are stronger than the numbers | Corrected | `gate13_report.md` |
| X-2 | The frozen commit cannot be authenticated without history | Ship the history | A git bundle in the follow-up workspace |

## Findings outside the item list

| Finding | Decision |
|---|---|
| Leg 0: 21,850 test results, 21 timeout differences in 2 programs, 0 non-timeout differences, 0 class differences in 300 variants | Accepted as in A1; not repeated in the follow-up |
| Leakage: functional leakage 0, no crossing variant; independent encoder fractions above 10% at cosine 0.86 and 0.85 (14.8% and 21.7% of the held-out problems) | These are the measurements of A1 (`gate6_report.md`); the retrieval figures use the novelty bins, not a threshold |
| Chain of custody: 361 rows NOT AVAILABLE: 290 for the original files of A1, 31 for derived or copied files of the A1 bundle without a per-file digest, and 40 for the metadata and self-manifest group of the current list (the first version of this table said 321 and 40 and described the 40 wrongly) | The follow-up bundle ships `originals/` and `gate1/` of the A1 bundle (their digests before compression are in `HASHES_A1.txt`), and the follow-up audit closed the 290 |
| No `.git` in the export, so the freeze identity and the order of events cannot be checked | The history is shipped as a git bundle |
| Gate 12 scored 38,837 wrong-answer programs of the 711 held-out problems without a passing program | Stated in `gate12_report.md` (about 0.5 GPU-hours) |

## Follow-up audit

A scoped follow-up audit of the rows above (verdict, suffix `-F`), of the corrections (every file changed between `346674a` and the follow-up tag) and of the new gates 9c and 13c precedes the Lock. Its prompt is `docs/packages/P3_ablation/AUDIT_PROMPT_A2_followup.md`; the closure of A2 is recorded here after it.

## Follow-up audit of A2 (28 November 2026): findings and decisions

Auditor's files: `followup/verdicts_followup.csv`, `followup/report_followup.md`, with `followup/AUDITOR_FILES_SHA256.txt`. The audit ran on tag `audit-A2-followup-frozen` (`ec9ec76`) with bundle version 2. Re-graded rows of the first audit: 470 (353 PASS, 32 PARTIAL, 5 FAIL, 80 NOT AVAILABLE). New items F-1 to F-7: 3 PASS (F-2, F-4, F-6), 2 PARTIAL (F-1, F-3), 2 FAIL (F-5, F-7). All rows: 2,398 PASS, 123 PARTIAL, 16 FAIL, 132 NOT AVAILABLE. No custody hash mismatch. The gate 9c and gate 13c results reproduce (the corrected mask leaves 0 of 2,466 withheld programs in the first batch against 254 of 2,480; the token kinds and the new statistic reproduce; the 650 arrays of gate 13c equal those of gate 13b; billed totals match; the order of the decisions and the runs is supported by the history). The remaining findings are about my corrections and are corrected as follows (commit of the corrections after `b73683d`).

| Finding | Decision | Correction |
|---|---|---|
| F-5, gate 13c report: "no ordering changes" and "the same ordering at epochs 5 and 10" are false (JEPA-like and the frozen model swap at epoch 3; pairs swap between epochs; the arm without verifier labels rises past JEPA-like) | Correct | `gate13c_report.md`: the exact swaps, and the molecular sentence ("swaps only two models that differ by less than 0.005") |
| F-5, gate 13 report: the epoch statement misses other level 3 reversals (CLM-like and JEPA-like) | Correct | `gate13_report.md`: reversals among arms within 0.017 of each other, with the numbers |
| The all-pairs cost 423 was reported as corrected and was not (424.3 with the unrounded rate 0.02813) | Correct | `gate13b_report.md`: 424 GPU-hours, ratio about 5,100 (5,142) |
| Ledger row of gate 13 still described the smoke tests as 1.88 | Correct | `ledger/spend_ledger.csv`: 2.06 |
| Corrected batching wording (5,504 sampled, 304 left out every epoch) holds for most seeds and epochs only: 5,499 to 5,504 and 304 to 309 | Correct | `gate10_report.md` |
| "Every configuration changes by at most 0.0017" is too broad: 0.0019 at the best epoch, 0.0045 at a fixed epoch | Correct | `gate8_gate9_report.md` |
| The mean number of parents with a matched stratum prints 4.25 (exact 4.2513) | Correct to three decimals | `gate13c_tables.md` (regenerated), `gate13c_report.md` |
| Fixed-temperature effects "not detectable": the seed-0 paired interval for the program-to-problem retrieval excludes zero by a hair | Correct | `gate13_report.md`: less than 0.002 on every metric, no practical size |
| The runs and the decision of the specification test are dated 28 November; the jobs and the commits are of the evening of 27 November | Correct the dates | `gate13b_report.md`, `P3_PACKAGE.md`, `README.md` of P3, and the three ledger rows |
| Status lines still said "auditor not yet run" | Correct | `FIGURE_PLAN.md`, the READMEs of P2 and P3 |
| F-7: the export differs from the tag tree by empty Mac `Icon` metadata files (93 tracked) | Untrack them | `git rm --cached` on all `Icon` files, `.gitignore`; a new tag after the closure |
| F-1: decision 21 keeps the old recipe, which the corrected rule does not choose | Recorded as the expert's decision (28 November), with gate 9c reported in full | None |
| Custody categories in the closure of the first audit | Correct | The table above |
| Not authenticated by the history: private expert approvals, absence of unrecorded executions | Accepted limit | None |
| 31 derived or copied files of the A1 bundle have no per-file digest of A1 | Accepted limit | Their current digests are in `bundle/HASHES.txt` |
| The 500-parent sample of variants allows 13 complete problems for the recomputation of the new statistic | Accepted limit (all 13 pass; the per-problem arrays of main5 reproduce main4) | None |
| The GenLoop paper is not in the bundle's `refs/` (it is in the paper folder, `refs/Reddy_GenLoop_2026_bioRxiv.pdf`); the outline R3 still quotes split v1 | GenLoop: checked by the author on 28 November 2026 against the paper, which gives strict site-C match of 7.5% (n = 842, combinatorial round) rising to 36.0% (n = 89, LoRA-refined round), a 4.8-fold enrichment, so the outline sentence "7.5% to 36%" is supported; not checked by the auditor. R3 is rewritten from the audited tables before the text is written | None to the outline sentence |

## Closure

All findings of the follow-up are corrected or recorded as limits; none changes a result. The expert approved the closure on 28 November 2026. The repository is tagged `audit-A2-closed` at the commit that carries these notes. The numbers of P2 and P3 are audited under the limits recorded above (no arm retrained in the audit, second runs of the authors' code in place of an independent extraction, private approvals and unrecorded executions not authenticated, the sample of variants for the new statistic, the 31 derived files of A1 without a per-file digest). The Lock (gate 14) is not started and waits for the expert's word; it freezes the heads, the checkpoint, the layer and the metric definitions of P2 and P3, and a change to any hash that this closure records reopens it.

