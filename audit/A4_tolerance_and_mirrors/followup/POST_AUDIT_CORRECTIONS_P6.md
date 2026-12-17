# Post-audit corrections, package P6 (29 November 2026, after audit A4)

Scope: text corrections to the P6 documents (package, definitions, gate reports, literature note, folder README) and one line of `docs/OUTLINE.md`, made after the A4 auditor returned (`audit/A4/report.md`, `audit/A4/verdicts.csv`, both unchanged). No number computed by a script was changed by this pass, no data file was edited, no script was edited and nothing was run against `results/`. The numbers quoted from the new gate 26 tables come from the regenerated `results/gate26/gate26_tables.md` and `gate26_summary.json`; numbers marked "A4 auditor" are the auditor's own computations, quoted with their source. The auditor's P6 rows: 26 PASS, 10 PARTIAL, 1 FAIL, 2 NOT AVAILABLE; this pass answers the 13 rows that are not PASS.

## Table

Actions: corrected (a wrong, stale or overstated statement was changed), disclosed (a missing statement was added), shipped in the follow-up (a file or result was added by the expert in the repository, the documents were updated to name it), accepted limit (stated as a limit, no change to results).

| Id | Finding | Action | File and line after the change |
|---|---|---|---|
| P6-SA-12 | The item said no committed script performs the one-body merge; `gate26_merge_onebody.py` exists (after the fact) and reproduces every array | Shipped in the follow-up (script); corrected (text) | `gate26_report.md` line 69 |
| P6-SA-13 | The parse flags did not reproduce under Python 3.9 or 3.14 in the first audit (1,882 and 1,992 differences); the authors' compilation under Python 3.12.12 differs in 2,011 flags, which the follow-up reproduced under 3.12.16; the first run used the login-node Python 3.6.15 (rerun under 3.6.15: 0 differences) | Shipped in the follow-up (flags recomputed with Python 3.12.12, old file kept as `parse_py36.npz`, tables regenerated); corrected (every parse-dependent number); disclosed (both sets side by side) | `gate26_report.md` lines 3, 22, 35, 36, 38, 63, 70, 75 and section from line 77; `DEFINITIONS_LEVEL2A.md` line 37 |
| P6-SA-20 | The 62% failure fraction belongs to all 13,129 partial held-out variants (0.623 mean, 0.625 pooled); 0.627 and 0.629 are the 6,539 evaluation variants | Disclosed | `gate27_report.md` line 9 |
| P6-SA-22 | The training script loads all labels at line 13 and copies the held-out labels at line 37, so the criterion "no held-out label read" is not literal; no held-out label is used in loss, standardisation or epoch choice | Disclosed; the validation rule difference disclosed | `gate27_report.md` lines 55 and 56 |
| P6-SA-23 | The 500,000-pair hash selection has no pair hash defined, so the sensitivity cannot be reconstructed; the structure fit is not centred (AUC 0.6858 uncentred, 0.6867 centred) | Disclosed | `DEFINITIONS_LEVEL2B.md` lines 39 and 41; `gate27_report.md` lines 57 and 58 |
| P6-SA-26 | Stale statements that hashes are absent (gate 24 line 47, gate 26 line 70, gate 27 line 52); all are recorded; 17 scripts at the freeze (the merge reproducer was added) | Corrected | `gate24_report.md` line 47; `gate26_report.md` line 70; `gate27_report.md` line 52 |
| P6-CL-2 | Gate 24 lines 20 and 41 described the primary level 1 measure as the share of tests passed and not binary; the primary gate 25 AUC and hit at 3 are binary (share above 0 against 0), Spearman is separate | Corrected | `gate24_report.md` lines 20 and 41 |
| P6-CL-4 | Parse numbers not reproducible; stale hash wording at line 70; merge script not named at line 69 | Corrected (as P6-SA-13 and P6-SA-26); the program-only signal is 0.9585 unrounded and 0.957 rounded, both 96%, no change to the text | `gate26_report.md` lines 22, 35, 36, 38, 63, 69, 70 |
| P6-CL-5 | Stale hash statement (line 52); "about 92% of the tests must be run" does not follow from the 62% fraction alone; change recall gains at 3 and 5 tests have intervals containing zero that the write-up lacked | Corrected (line 52, line 29, mol line 35); disclosed (the auditor's paired intervals) | `gate27_report.md` lines 29, 35, 52 and 59 |
| P6-CL-6 | Two undisclosed differences between definitions and scripts: validation clusters (smallest 5% of hashes against hash modulo 20 equal to 0); structure model not centred; source tag 2 is broader than "original, public, strengthened" | Disclosed (addenda) | `DEFINITIONS_LEVEL2B.md` lines 38, 39 and 40; `gate27_report.md` lines 56 and 57 |
| P6-CL-8 | `gate26_report.md` line 56 attributed AUC 0.60 to the position and rank practice model, whose AUC is 0.594; the model with the parse and likelihood features is 0.60. The dtSFM 0.006% matrix density is a derivation (714,747 / (522,776 x 22,964) = 0.00595%), not a figure printed in the paper | Corrected (0.59); disclosed (derivation) | `gate26_report.md` line 56; `docs/OUTLINE.md` line 155 |
| P6-CL-9 | Venue papers of the literature note are not in the bundle (the arXiv papers are, and the numbers checked there agree) | Accepted limit | `literature_selection.md` line 42; `gate27_report.md` line 60 |
| P6-CL-11 | `P6_PACKAGE.md` line 101 still said `FIGURE_PLAN.md` claims no new artifact; the shared status rows are already updated; gate reports kept stale hash statements | Corrected | `P6_PACKAGE.md` line 101; as P6-SA-26 |

Other statements of the auditor's report and what was done with them:

| Finding | Action | File and line after the change |
|---|---|---|
| Binder endpoint with negatives restricted to share passed 0: TLM hit at 3 0.800 (0.717), AUC 0.951 (0.943); statement similarity AUC 0.9785 (0.9784) | Disclosed | `gate25_report.md` line 58 |
| Paired intervals of head minus practice and of the change recall differences | Disclosed | `gate27_report.md` line 59 |
| Random-order row depends on the seed (scan AUC 0.497 with seed 1, 0.504 with seed 0) | Disclosed | `gate26_report.md` line 73 |
| Gate 24 and 25 cosine bands from the stored float32 cosine move 85 training-near pairs across 0.7 (raw text against npz) | No action: no reported number is affected (held-out restricted counts unchanged) | none |
| The library ablation item lists five feature sets where it says six | No action: item text only, the five values were confirmed | none |
| The Lock heads in `gate19/lock_heads/` have the recorded hashes (`audit/A4/FREEZE.md`) | Corrected (stale sentence: no hash of the folder was recorded) | `gate25_report.md` line 53; `gate26_report.md` line 71 |

Counts of the 13 non-PASS rows: corrected 6 (SA-26, CL-2, CL-4, CL-8, CL-11, CL-5 in part), disclosed 4 (SA-20, SA-22, SA-23, CL-6), shipped in the follow-up with corrected text 2 (SA-12, SA-13), accepted limit 1 (CL-9). Rows with two actions are counted once, under their first action; CL-5 and SA-13 also carry a disclosure.

## Parse flags

The parse flag of a variant is whether `compile(code, "<variant>", "exec")` succeeds. The first flags came from the login-node Python 3.6.15; the committed flags now come from Python 3.12.12, the interpreter that runs the tests. 2,011 of 356,622 flags differ (0.56%): 2,010 variants that fail under 3.6.15 compile under 3.12.12, and one that passes fails. The auditor's compilations differed from the first file in 1,992 flags under Python 3.14.5 and 1,882 under 3.9.6.

| Class | Variants | Fail, Python 3.6.15 | Fail, Python 3.12.12 | Fail, Python 3.14.5 (A4 auditor) | Fail, Python 3.9.6 (A4 auditor) |
|---|---|---|---|---|---|
| Killed scan | 49,070 | 17 | 0 | 0 | 0 |
| Surviving scan | 49,066 | 39 | 0 | 0 | 1 |
| Killed library | 111,571 | 16,035 | 14,940 | 14,952 | 15,037 |
| Surviving library | 146,915 | 858 | 0 | 7 | 31 |

Line-by-line difference between `gate26_tables_parse_py36.md` and `gate26_tables.md` (the diff shows lines 25 to 27, 33, 56 to 63 and 65):

| Table line | Python 3.6.15 | Python 3.12.12 |
|---|---|---|
| 25, scan, practice with a parse check, centred | 0.599 (0.594 to 0.604) | 0.599 (0.594 to 0.603) |
| 26, scan, with a parse check and the one-body ratio | 0.598 (0.593 to 0.603) | 0.598 (0.593 to 0.602) |
| 27, scan, the same, centred | 0.599 (0.594 to 0.604) | 0.599 (0.594 to 0.603) |
| 33, scan, paired differences | centred with parse check and one-body ratio +0.2953 (+0.2897 to +0.3010); pooled +0.2460 (+0.2417 to +0.2504) | +0.2957 (+0.2902 to +0.3014); +0.2463 (+0.2420 to +0.2508) |
| 56, library, with a parse check | 0.862 (0.859 to 0.866) | 0.864 (0.861 to 0.868) |
| 57, library, the same, centred | 0.861 (0.858 to 0.865) | 0.863 (0.860 to 0.867) |
| 58, library, with a parse check and the one-body ratio | 0.864 (0.860 to 0.867) | 0.866 (0.862 to 0.869) |
| 59, library, the same, centred | 0.863 (0.859 to 0.866) | 0.865 (0.861 to 0.868) |
| 60, library, with a parse check and the TLM | 0.875 (0.871 to 0.878) | 0.877 (0.874 to 0.880) |
| 61, library, the same, centred | 0.873 (0.869 to 0.876) | 0.875 (0.871 to 0.878) |
| 62, library, with a parse check, the one-body ratio and the TLM | 0.875 (0.872 to 0.878) | 0.877 (0.874 to 0.880) |
| 63, library, the same, centred | 0.873 (0.870 to 0.876) | 0.875 (0.872 to 0.878) |
| 65, library, paired differences | centred with parse check and one-body ratio +0.0105 (+0.0087 to +0.0121) | +0.0105 (+0.0087 to +0.0122) |

In the summary files the AUC of the scan parse rows is lower by at most 0.0004 and the AUC of the library parse rows is higher by 0.0019 to 0.0022; selection rates at 0.95 recall move by at most 0.001. The selection-rate columns of the tables show the same values at two decimals, except interval ends in the library rows (for example 0.72 (0.72 to 0.72) against 0.72 (0.71 to 0.72)).

Check of the conclusions against the two tables: the order of the selectors in every table is the same; the gains of the TLM over practice are the same (library +0.011 pooled and centred, scan +0.25 pooled and +0.30 centred); the library parse practice rows stay below practice with the TLM; the share of the signal independent of the statement (96%), the one-body and rank results, the natural-share rates and every row without a parse feature are identical. No sentence of `gate26_report.md` changes truth value. One wording moved: the scan parse check separates almost nothing under Python 3.6.15 and nothing under Python 3.12 (every scan variant compiles). The numbers that changed in the report text are the library parse rows (0.864 to 0.866 and 0.875 to 0.877), the scan paired differences (+0.295 to +0.296 centred, upper end of the pooled interval +0.250 to +0.251) and the failure shares (killed library 14.4% to 13.4%, surviving library 0.6% to none, scan 0.03% and 0.08% to none).

## Lines that depend on the shared files

- `docs/FIGURE_PLAN.md`: no line of the P6 row quotes a parse-dependent number (the P6 row at line 40 and the A4 row at line 56 are current). No change needed.
- `docs/packages/README.md` line 15 is current ("Gates 24 to 27 run and reported; figure not started").
- The hash files `results/gate24/HASHES.txt`, `results/gate26/HASHES.txt`, `results/gate27/HASHES_DATA.txt` and `HASHES_HEADS.txt` are the ones now cited by the reports; they were not edited.
