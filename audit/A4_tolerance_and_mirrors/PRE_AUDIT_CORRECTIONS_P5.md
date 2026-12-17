# Corrections before the freeze of audit A4, package P5 (gates 19 to 23)

Made on 29 November 2026 after the first drafting of `audit/A4/items_P5.md`, which found 17 discrepancies between the P5 documents and the committed outputs. The corrections are text corrections only: no number computed by a script was changed, no data output (npz, json, jsonl, csv, log) was edited, nothing that writes to `results/` was re-run, and the shared files named in the instruction (`docs/FIGURE_PLAN.md`, `docs/packages/README.md`, `ledger/*`, `audit/AUDIT_TEMPLATE.md`, anything under `lock/`, `results/*/HASHES*.txt`) were not touched. Where a statement was committed as a definition or as approved text before any result existed (`DEFINITIONS.md`, `GATE23_DEFINITIONS.md`, `P5_PACKAGE.md`), the original text is kept and a dated correction section is appended, as in the corrections section of `P4_PACKAGE.md`. Actions: corrected (the wrong or unstated statement was changed in place), disclosed (the missing statement was added with the number from the committed output), left (the file belongs to the coordinator). Rows E1 to E8 are further statements that the second reading found to be stronger than the output or to leave out a population; they are numbered apart from the 17.

Tally, numbered findings: 9 corrected (1, 2, 3, 4, 6, 11, 12, 14, 15; rows 3, 4 and 14 also need a line in a shared file), 7 disclosed (7, 8, 9, 10, 13, 16, 17) and 1 left (5, a shared file). Further rows: 5 corrected (E2 to E5 are weakenings in place, E8 is a docstring) and 3 disclosed (E1, E6, E7). All rows: 14 corrected, 10 disclosed, 1 left.

## Corrected before the freeze

| No. | Finding | Action | File and line after the change |
|---|---|---|---|
| 1 | `gate20_report.md` gave 393 programs per second for the rest of the run; `meta.json` gives 149,950 programs in 373.4 s, 401.6 per second | corrected; the 20-input estimate is restated as about 13 minutes and about 1 GPU-hour, labelled an estimate | `docs/packages/P5_screening/gate20_report.md:7` |
| 2 | The calibration note called pooled AUC values (0.97, 0.92, 0.91, 0.94) within-problem; the within-problem means are 1.00, 0.97, 0.96, 0.97; no committed script computes either | corrected; both values given and the wording weakened to what the output shows | `docs/packages/P5_screening/gate23_calibration.md:18` |
| 3 | Calibration cost: note and ledger 2.56 USD, recomputed 2.599; cumulative after gate 23 would be 676.73 | corrected in the P5 text (2.60, 676.73); the ledger row and the figure in `FIGURE_PLAN.md` are left for the coordinator | `docs/packages/P5_screening/gate23_calibration.md:3`; `docs/packages/P5_screening/gate23_report.md:3`; `docs/packages/P5_screening/README.md:4`; `docs/packages/P5_screening/P5_PACKAGE.md:127` |
| 4 | Sonnet spend 111.57 in report and ledger, recomputed 111.5621 (111.56); per-model values added to 674.14 against the total 674.13 | corrected to 111.56 (the three values now add to 674.13; the arm amounts in `gate23_tables.md` stay rounded as printed); the ledger row text is left for the coordinator | `docs/packages/P5_screening/gate23_report.md:3` |
| 5 | `HASHES_SAMPLE.txt` says `judge_inputs.json` is not committed; it is tracked and has the recorded hash | left (the file is shared); the coordinator corrects the words | `results/gate23/HASHES_SAMPLE.txt` (last line) |
| 6 | `gate19_report.md` said the head hashes were checked before use; no committed script or log does it | corrected; the sentence now states what is recorded and that no comparison is recorded; the comparison itself is left for the coordinator | `docs/packages/P5_screening/gate19_report.md:10` |
| 7 | `DEFINITIONS.md` names the mean of the three seeds as the headline TLM value; gates 21 to 23 use seed 0 | disclosed; the committed definition is kept and a correction note added; the mean of the three seeds is given | `docs/packages/P5_screening/DEFINITIONS.md:31`; `docs/packages/P5_screening/gate21_report.md:3, 7, 8` |
| 8 | 192 of 1,150 problems have no generated input and 9 have 6 to 8 after the truncation to 10; no report said so | disclosed | `docs/packages/P5_screening/gate20_report.md:17`; `docs/packages/P5_screening/gate21_report.md:21`; `docs/packages/P5_screening/gate22_report.md:21`; `docs/packages/P5_screening/DEFINITIONS.md:35`; `docs/packages/P5_screening/P5_PACKAGE.md:125` |
| 9 | `DEFINITIONS.md` defines the cascade behind the TLM, which was not computed; the tables hold `tlm_prefilter_then_cascade`, which is not defined and not discussed | disclosed, with its numbers (2.69 calls, 0.809 solved at the first call against 2.32 and 0.793 for the cascade) | `docs/packages/P5_screening/gate21_report.md:23, 24`; `docs/packages/P5_screening/DEFINITIONS.md:33` |
| 10 | `GATE23_DEFINITIONS.md` lists four metrics that the analysis does not compute | disclosed | `docs/packages/P5_screening/gate23_report.md:48`; `docs/packages/P5_screening/GATE23_DEFINITIONS.md:63` |
| 11 | `gate23_report.md` omitted the top 8 prefilter rows (all three intervals exclude zero) and described the loss for the top 16 of Fable only | corrected; a top 8 column added to the table, the paragraph and the molecular block rewritten with the numbers | `docs/packages/P5_screening/gate23_report.md:23 to 27, 29, 40` |
| 12 | The report stated that effort changed output tokens only slightly (Fable 175 and 210) and that effort did not change the compute; on identical programs Opus rises 56%, Sonnet 15%, Fable 2%; the 175 is a mean over all 44,800 requests | corrected (weakened to the measured changes); the calibration note had the same overstatement for Opus (+42%) | `docs/packages/P5_screening/gate23_report.md:35, 47`; `docs/packages/P5_screening/gate23_calibration.md:16` |
| 13 | `P5_PACKAGE.md` gives 63.5% as the ceiling; gate 21 reports 0.618 of the 1,861 held-out problems; different populations | disclosed (the approved text is kept; a corrections section and a sentence in the gate 21 header state the difference); the 63.5% itself is not recomputed | `docs/packages/P5_screening/P5_PACKAGE.md:122`; `docs/packages/P5_screening/gate21_report.md:3` |
| 14 | `docs/packages/README.md` lists `P5_screening_composition/` as not started; the folder is a stub and the work is in `P5_screening/` | corrected in the stub folder (it now points to `P5_screening/`); the line of `docs/packages/README.md` is left for the coordinator | `docs/packages/P5_screening/../P5_screening_composition/README.md:3` |
| 15 | `README.md` and `gate20_report.md` called the 20-input rerun a follow-up for the expert; the sensitivity note says it was not run | corrected; both state that it was prepared, not run, and that the sensitivity analysis was run in its place | `docs/packages/P5_screening/README.md:3`; `docs/packages/P5_screening/gate20_report.md:7` |
| 16 | Rounded count of programs (gate 21) and fractional quota (gate 22) for the top fraction q; plan asked for pools of 10^3 to 10^6 | disclosed, with the likelihood ratios of both and the delivered projection | `docs/packages/P5_screening/gate21_report.md:25`; `docs/packages/P5_screening/gate22_report.md:20`; `docs/packages/P5_screening/P5_PACKAGE.md:123` |
| 17 | 1,603,089 test runs include the extra inputs of the 3,000 calibration programs; the analysis uses 1,576,449 | disclosed, with the letter counts of the runs used | `docs/packages/P5_screening/gate20_report.md:11` |
| E1 | Further wording corrections found while checking: control values on the first 100 problems differ from those on all 300 (population not stated) | disclosed; the values on the 100 problems are added | `docs/packages/P5_screening/gate23_report.md:15` |
| E2 | `gate23_report.md` said the two scorers use different information; the judges lose all advantage with a wrong statement and the TLM about 60% of it | weakened to a statement about how much each relies on the statement | `docs/packages/P5_screening/gate23_report.md:15` |
| E3 | `gate23_report.md`: tie-break "no extra cost" and "cheaper at every price" leave out the compute of the TLM and its features | weakened; the scope of the cost columns is stated | `docs/packages/P5_screening/gate23_report.md:19, 29` |
| E4 | `gate23_report.md`: the share of tied top scores "does not explain" the gain, from three judges | weakened to the comparison of the two orders | `docs/packages/P5_screening/gate23_report.md:19` |
| E5 | `gate23_report.md` limits: judge accuracy "is an upper bound" for unseen problems | weakened to "may be higher" | `docs/packages/P5_screening/gate23_report.md:45` |
| E6 | Projections of $770 and $661 were not set beside the measured spend; 62 refusals not described as refusals; Spearman medians not in the report | disclosed | `docs/packages/P5_screening/gate23_report.md:3, 49`; `docs/packages/P5_screening/GATE23_DEFINITIONS.md:64, 65` |
| E7 | Tie-break draws are one matrix shared by all problems, while the bootstrap treats problems as independent; the definitions said 200 draws per problem | disclosed | `docs/packages/P5_screening/gate21_report.md:26`; `docs/packages/P5_screening/DEFINITIONS.md:32` |
| E8 | Docstring of `scripts/gate23/gate23_judge.py` listed two models; the full run used three | corrected (text of a docstring only; the sha256 of the script changes to `cf31c95ab924d8dc7812cdde6178eee5cb826a2f5ba87f7ee5c573c4e61a2411`) | `scripts/gate23/gate23_judge.py`, usage lines of the docstring |

## Changes of the strength of a claim

- `gate23_report.md:35` and `:47`, `gate23_calibration.md:16`: "effort changed the output tokens only slightly" and "the effort setting did not change the compute used" are replaced by the measured changes on identical programs (Sonnet +15%, Opus +56%, Fable +2%; calibration Fable -10%, Opus +42%). The statement that arm B measures only the repeatability of a judge is limited to Fable.
- `gate23_calibration.md:18`: the AUC called within-problem is a pooled AUC; both values are given.
- `gate23_report.md:15`: "the two scorers use different information" becomes a statement about how much each scorer relies on the statement.
- `gate23_report.md:19` and `:29`: "no extra cost" and "cheaper at every price" are scoped to the cost columns (judge calls and verifier calls; the TLM's own compute is outside them).
- `gate23_report.md:19`: "the share of tied top scores does not explain the gain" becomes a comparison of the two orders over three judges.
- `gate23_report.md:45`: judge accuracy "is an upper bound" becomes "may be higher than on unseen problems".
- `gate19_report.md:10`: "hashes checked ... before use" becomes a statement that no comparison is recorded.
- `gate23_report.md:23` to `:29` and `:40`: the loss in accuracy of the prefilter is stated for the top 8 (all three judges) and the top 16 (Fable); this strengthens an unfavourable statement.
- `gate21_report.md:23`: the row `visible_B` is stated to mix a filter with the absence of one for 348 of 1,150 problems.
- `gate21_report.md:3`, `DEFINITIONS.md:31`: the TLM headline is stated to be seed 0, with the three-seed mean beside it.

## Open at the freeze

- `ledger/spend_ledger.csv`, row `P5 gate 23 calibration`: amount 2.56 and cumulative 2.56 against the recomputed 2.599 (2.60). Row `P5 gate 23`: the note gives Sonnet 111.57 (recomputed 111.56); cumulative 676.69 against 2.599 + 674.1309 = 676.73. Every later row that carries the cumulative figure (676.69 for P6 and P7, 678.77 for the P8 rows) moves by 0.04.
- `docs/FIGURE_PLAN.md` line 39: "676.69 USD of API" would read 676.73.
- `docs/packages/README.md` line 14: the row `P5_screening_composition/` says "Not started"; the work is in `P5_screening/` (the stub folder now says so).
- `results/gate23/HASHES_SAMPLE.txt`, last line: "not committed: 25 MB" is wrong; `results/gate23/inputs/judge_inputs.json` is tracked since commit `1a997be` and has the recorded sha256.
- The comparison of the sha256 of the three Lock head files used by the gate 19 job (`$G/lock_heads/heads_full_s{0,1,2}_e3.pt` on ALPS) with `lock/LOCK_SHA256.txt` lines 2 to 4 is to be run by the coordinator; its result is not recorded anywhere yet.
- Recorded hashes that do not exist: `results/gate19/scores_tlm.npz`, `results/gate19/onebody/scores_00{0,1,2,3}.jsonl`, `results/gate19/pools_scores.npz` (recorded in `gate19_report.md` only), `results/gate20/meta.json`, `suite_shape.json`, `generated_inputs.json`, the tables of gates 21 to 23 and `results/gate23/runs/*`. The sha256 of the committed files can be taken from the repository at the freeze.
- `scripts/gate23/gate23_judge.py` changed (docstring only); `HASHES_SCRIPTS.txt` at the freeze takes its hash from the frozen commit (`cf31c95a...` at the drafting of this note).
- The 63.5% of `P5_PACKAGE.md` line 39 is not recomputed (needs the programs table; item P5-CL-1).
- The statement "correct programs 92 to 99" in `gate23_calibration.md:18` was not recomputed.
- The shared tie-break draws and the independent-problem bootstrap (`gate21_report.md:26`) are disclosed and not changed; the effect of independent draws on the intervals is not measured.
- No invoice or usage export of the API account is in the repository (item P5-SA-26).

## Lines to change in shared files (for the coordinator)

1. `ledger/spend_ledger.csv`: calibration row amount 2.56 to 2.60 and cumulative 2.56 to 2.60 (recomputed 2.599); gate 23 row note "Sonnet 111.57" to "111.56"; gate 23 row cumulative 676.69 to 676.73; every later row with 676.69 to 676.73 and with 678.77 to 678.81.
2. `docs/FIGURE_PLAN.md` line 39: 676.69 to 676.73.
3. `docs/packages/README.md` line 14: replace the row `P5_screening_composition/` ... "Not started" by `P5_screening/` with the status of gates 19 to 23.
4. `results/gate23/HASHES_SAMPLE.txt` last line: remove "not committed: 25 MB" (the file is committed).
5. `results/gate19/HASHES_PREP.txt` and the other hash files: add the sha256 of the files listed under "Open at the freeze"; run the head hash comparison against `lock/LOCK_SHA256.txt`.
