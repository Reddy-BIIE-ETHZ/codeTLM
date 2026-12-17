# Audit A4, follow-up 2 (scoped): items

Scope: two things only. (1) The three molecular statements of `docs/OUTLINE.md` that cite the six-SFMs ("vibe-coding") paper, left NOT AVAILABLE by the A4 follow-up (rows CH-OUTLINE-MOL-76, -100 and -182 of `audit/A4/followup/verdicts_followup.csv`) because the paper was not in the bundle; it is now in `bundle/refs/`. (2) A new table for Figure 7a: the pairwise rank correlation of seven selectors among the failing programs of the 300 problems of the gate 23 sample (`docs/packages/P5_screening/PAIRWISE_DEFINITIONS.md`, `scripts/gate23/gate23_pairwise.py`, `results/gate23/pairwise_spearman.json` and `.md`). Everything else of A1 to A5 is closed and out of scope.

Pre-freeze correction (history, not evidence): line 77 of `docs/OUTLINE.md` named a "tolerance head"; there is none (mutational tolerance is a readout of the two Lock heads), and the sentence was corrected on 1 December 2026 before the freeze, marked in the text.

## Terms

- Failing program: a program of the pool of 112 that is not correct (`correct` of `results/gate19/pools_scores.npz`).
- The seven selectors and their scores are defined in `PAIRWISE_DEFINITIONS.md`; judge scores are parsed from the text of each result as `gate23_analyse.py` does (the last `SCORE: n` on the last line, else the last anywhere; capped at 100; no score, no value).
- Median, quartiles: over problems with a value; the 95% interval is a percentile bootstrap of the median over problems.

## Items

| ID | Type | Claim or check | Source artifact | Method | Pass criterion |
|---|---|---|---|---|---|
| F2-1 | Claim-level (molecular mirror) | `docs/OUTLINE.md` line 77: the six SFMs of the vibe-coding paper have two frozen encoders, a feedforward head on each, a cosine score and a learned temperature that plays the role of kT, 5 to 7 million trainable parameters and train in under an hour on one GPU; the per-test head corresponds to dtSFM's interface head, and mutational tolerance is a readout of the Lock heads without parameters of its own | `bundle/refs/Reddy_VibeCoding_SFM_2026.pdf`, `bundle/refs/Reddy_dtSFM_bioRxiv_2026.pdf`, `docs/OUTLINE.md` | Find each quantity and each architectural statement in the paper (pdftotext); for the last clause check `scripts/gate27/` (the per-test head) and the Lock record (`lock/`) that no separate tolerance head exists | Each statement found in the paper or the repository; quote page and line |
| F2-2 | Claim-level (molecular mirror) | Line 101: dtSFM held out whole protein clusters at 80% sequence identity, verified directly that no protein or cluster is shared, and graded pairs into Classes A, B and C; the construction of six SFMs measured leakage directly for every split and dropped any threshold above 10% | the two PDFs | As F2-1 | As F2-1 |
| F2-3 | Claim-level (molecular mirror) | Line 183: six SFMs were built with an independent audit of every number; the audit found a degenerate validation split in 5 of the 6 and leakage at nominal thresholds in 4 of the 6 | the vibe-coding PDF | As F2-1 | As F2-1 |
| F2-4 | Sandbox-auditable | The 21 pairs of `results/gate23/pairwise_spearman.json`: median, 25th and 75th percentiles and number of problems of Spearman's correlation among the failing programs, at least 5 failing programs with values and both selectors varying; and the 95% interval of the median | `PAIRWISE_DEFINITIONS.md`, `results/gate19/pools.json`, `pools_scores.npz`, `visible.json`, `decoys.json`, `results/gate20/meta.json`, `suite_shape.json`, `runs.jsonl`, `results/gate23/sample.json`, `results/gate23/runs/full_{model}_low/requests.json` and `results.jsonl` | Re-implement from the definitions before reading `gate23_pairwise.py` (the execution-agreement score as `Data.cluster_size` of `scripts/gate21/p5_common.py`, which was audited in A4); compare every value; then run the committed script from the repository root and compare its output with the committed files | Medians, quartiles and counts exact to 1e-9 (counts exact); interval ends within 0.01 of the committed ones with your own resamples, identical with the committed script |
| F2-5 | Sandbox-auditable | Consistency with audited numbers on overlapping pairs: TLM and Sonnet 5.5 (0.30 over 299 problems in `results/gate23/gate23_tables.md`), TLM and Opus 5.5 (0.22, 297), TLM and Fable 5.2 (0.20, 281); TLM and execution agreement on all 1,150 pool problems 0.27 (`results/gate22/gate22_tables.md`) | the tables named | Compare; explain any difference by the rule (at least 4 against at least 5 failing programs) or the population (300 against 1,150) | Differences explained by the stated rule or population |
| F2-6 | Sandbox-auditable | Order of events: the definitions (`PAIRWISE_DEFINITIONS.md`) were committed before the script and its results | `repo.bundle` history | `git log` times of the two commits | Definitions commit earlier |

## Chain of custody

`bundle/HASHES.txt` (every file of the bundle) and `bundle/HASHES_SCRIPTS.txt` (every file under `scripts/` at the frozen commit); `git bundle verify repo.bundle`; the committed inputs of F2-4 are in the repository at the frozen commit.

## Limits accepted as stated

The judge outputs are the committed `results.jsonl` (the model payloads were not kept, as stated in A4); no API call is made; correlations among failing programs measure shared ranking beyond correctness and are descriptive.
