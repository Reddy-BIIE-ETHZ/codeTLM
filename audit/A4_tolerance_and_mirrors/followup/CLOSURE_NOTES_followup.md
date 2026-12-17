# Closure notes, follow-up audit A4

The auditor's files are `report_followup.md` and `verdicts_followup.csv` in this folder, unchanged (sha256 in `AUDITOR_FILES_SHA256.txt`). The follow-up audit ran on the frozen commit `2c8927ceacfff11b258baa708dd76813b65367ab` (tag `audit-A4-followup-frozen`) on 29 November 2026 and returned 630 rows. It re-graded the 52 rows of the first audit that were not PASS and graded six new items. No checksum mismatch was found (291 bundle payloads, 215 scripts in scope and four newly shipped inherited files all equal their recorded sha256; 16 P8 script entries are outside the audit), and no row is FAIL.

| Group | PASS | PARTIAL | FAIL | NOT AVAILABLE | Total |
|---|---:|---:|---:|---:|---:|
| 52 re-graded rows (P5 19, P6 13, P7 10, supplemental 10) | 34 | 12 | 0 | 6 | 52 |
| New items F-1 to F-6 | 4 | 1 | 0 | 1 | 6 |
| New chain-of-custody rows | 521 | 0 | 0 | 0 | 521 |
| Change and molecular checks | 45 | 3 | 0 | 3 | 51 |
| All rows | 604 | 16 | 0 | 10 | 630 |

The four FAIL rows of the first audit (P6-SA-13, P7-CL-2, P7-CL-3, P7-CL-9) all pass or are corrected in the follow-up. The compile check of F-1 reproduced the 2,011 changed parse flags under Python 3.12.16 with no program executed (356,622 variants, no duplicate key).

## Triage of the 26 rows that are not PASS (expert's decisions of 30 November 2026: correct what the auditor found wrong in the text, supply the missing record that exists, keep the accepted limits)

| Rows | Finding | Action |
|---|---|---|
| P6-CL-4-F, F-2, CH-018 | The sentence of `gate26_report.md` line 101 that the order of the selectors is unchanged is false at unrounded precision for one pair of scan rows: practice with the one-body ratio, centred, 0.5988262; practice with the parse check, centred, 0.5990972 (Python 3.6.15) and 0.5986672 (Python 3.12.12). Both round to 0.599 | Corrected: line 101 states the exception and the three values. The tables regenerate byte for byte and are unchanged |
| CH-CORRECTION-RECORD-P6, P6-CL-4-F | The correction record attributed a Python 3.12 compilation to the first audit, which reported only 3.9.6 (1,882 differences) and 3.14.5 (1,992); the 2,011 differences under Python 3.12 are the authors' compilation, reproduced by the follow-up under 3.12.16 | Corrected in `POST_AUDIT_CORRECTIONS_P6.md` (row P6-SA-13) and in `CLOSURE_NOTES.md` of the first audit |
| CH-OUTLINE-MOL-90 | The block states a fifth neutral and a fifth interface; those are the fractions of the classified positions (19.7% and 21.2%); over all positions they are 16.5% and 17.8%, and 797,659 positions are unclassified | Corrected in `docs/OUTLINE.md` line 91: the denominators and the unclassified count are stated |
| P7-SA-5-F | `DEFINITIONS_DECODER_A.md` line 11 said linear warm-up then cosine decay to 0; the code multiplies the cosine from the first step and decays to a floor of 0.1 of the peak rate (line 58 gives the formula) | Corrected in line 11 |
| F-6 (not available: job 4066560) | The accounting file of the preparation did not contain job 4066560 | The record is supplied as `prep_jobs_sacct.txt` (jobs 4066419, 4066493 and 4066560: 434, 245 and 32 seconds, one CPU node each, 711 seconds in all, 0.1975 node-hours x 4 = 0.79 GPU-hours, as in the ledger). The auditor's grade stays as returned |
| P5-SA-9-F | Five llr entries exceed the original relative tolerance (largest relative 0.00049, largest absolute 0.00017); `gate19_report.md` line 23 discloses it | Accepted: tolerance not widened, disclosure verified |
| P5-SA-26-F, P6-SA-23-F, P6-CL-9-F, P5-CL-6-F (original forecast), P5-CL-7-F (venue papers), CC-INHERITED-FEATURES-F, CC-INHERITED-SCAN-F, L0-P7-ORIGINAL-LETTERS-F | No invoice or usage export; no pair hash rule for the 500,000-pair sensitivity of gate 27; venue papers without an arXiv version; the full frozen features, the sixteen A1 scan files and the original per-test letters of decoder A are not shipped | Accepted limits, stated in the reports and in `MANIFEST_ALPS_PARTS.md` |
| P5-SA-27-F, CC-HISTORY-P5-23-F | The result files of the three high arms of gate 23 precede the analysis plan by 35, 4 and 3 seconds; commits and logs fix the order of events and cannot show when the author read the results | Accepted limit, stated at `gate23_report.md` line 3 and `GATE23_DEFINITIONS.md` line 61 |
| P6-SA-22-F | Labels of held-out rows are loaded and copied before the hashes are taken; none enters optimisation, standardisation or the choice of epoch; the intersections are 0 | Accepted: the disclosure is accurate, the literal criterion stays unmet |
| P7-SA-9-F, P7-SA-14-F, L0-P7-LETTERS-F | No program is re-executed in the follow-up (rule 4); the comments rule of the novelty measure differs for 391 train and 377 same-problem values under a Python lexer; the historical letter differences involve timeout letters and the class is unchanged | Accepted limits, disclosed |
| L2-P7-STANDARDISATION-F | The mean and standard deviation of the feature standardisation of the decoder cannot be recomputed without the full features; the buffers are present and finite in all three checkpoints | Accepted limit |
| CH-OUTLINE-MOL-76, CH-OUTLINE-MOL-100, CH-OUTLINE-MOL-182 | The three molecular statements of `docs/OUTLINE.md` that cite the six-SFMs paper cannot be checked, because that paper is not among the 26 PDFs of the bundle | Open: the paper has to be added to the bundle for a re-grade; no number was changed |

## Changes after the follow-up frozen commit

The five text corrections above, the file `prep_jobs_sacct.txt` and this note. No script, table or result changed; the P8 work (`docs/packages/P8_recursive_sdml/`, `scripts/gate30/`, `scripts/gate31/`, `results/gate31/`) is outside A4.

::: mol
In the laboratory: a second reviewer rechecked the 52 entries of the notebook that the first reviewer had marked as incomplete, and six new entries. Nothing was found altered. Four statements needed a correction (a ranking that flips in the fourth decimal, a version attributed to the wrong reviewer, a fifth of residues counted over the classified residues only, a learning-rate schedule described differently from the instrument's), one missing instrument record was supplied, and the rest are limits that the notebook already states: no invoice, no raw original traces, and three statements that cite a paper the reviewer was not given.
:::
