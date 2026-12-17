# Audit records

Orthogonal verification of every number, split-hygiene check, equation and source-data table of the paper. The auditor was a second large language model (ChatGPT 6.1, OpenAI), working in a clean session with access only to a frozen bundle of artifacts and no access to the development sessions. There is one folder per figure package (A1 to A5) with the frozen specification and bundle manifest, the auditor's report and verdict table, the closure notes (the author's decision on every finding and the commit that carries the correction), and the follow-up audits that re-checked the non-PASS rows. See `AUDIT_TEMPLATE.md` for the protocol.

## Tally

Rows of the auditors' own verdict files (`verdicts*.csv`, kept byte for byte; their SHA-256 values are in each `AUDITOR_FILES_SHA256.txt`). A row is one checked claim, file hash or re-execution; the files include chain-of-custody rows and re-executions of the verifier.

| Folder | Closing tag | First audit: PASS / PARTIAL / FAIL / NOT AVAILABLE | Follow-up audits: PASS / PARTIAL / FAIL / NOT AVAILABLE |
|:---|:---|:---|:---|
| `audit/A1_binding_table/` | `audit-A1-closed` | 2276 / 31 / 6 / 64 | 2465 / 37 / 1012 / 25 |
| `audit/A2_retrieval_and_ablations/` | `audit-A2-closed` | 3557 / 81 / 36 / 374 | 2398 / 123 / 16 / 132 |
| `audit/A3_scaling_and_screening/` | `audit-A3-closed` | 1250 / 45 / 7 / 21 | 747 / 43 / 0 / 5 |
| `audit/A4_tolerance_and_mirrors/` | `audit-A4-closed`, `audit-A4-followup2-closed` | 576 / 34 / 4 / 14 | 903 / 18 / 0 / 10 |
| `audit/A5_decoder_and_manuscript_pack/` | `audit-A5-closed`, `audit-A5-followup1-closed` | 32 / 11 / 0 / 1 | 24 / 4 / 3 / 0 |

All audits together: **14,228 PASS, 427 PARTIAL, 1,084 FAIL, 646 NOT AVAILABLE**.

**How to read the FAIL rows.** The auditors' verdicts are never edited. Most FAIL rows in the first follow-up of A1 are runtime differences between two executions of generated programs (timeouts and memory limits at the edge of the limits); the closure notes show that none of them changes a pass/fail bit. The FAIL items that concern a statement of the paper (a wrong count, a wrong denominator, a claim stronger than the evidence) were corrected, resolved by measurement or recorded as a limit, one by one, in the closure notes of each folder, and the correcting commit is named there. The corrections were made by the author; no auditor has re-graded them, and several rows remain PARTIAL or NOT AVAILABLE because a file was not in the bundle (checkpoints, raw logs, API invoices). These are stated as limits in the paper.

## Files

- `audited_fact_sheet.md`: every audited number with its interval, numerator and denominator, split and backing file.
- `methods_from_code.md`: the equations, shapes and hyperparameters read from the code, with `script:line` pointers and the discrepancies found.
- `lock/`: the lock of heads, checkpoints and thresholds (hashes of every locked artifact).
- `bundle_scripts/`: the scripts that built the audit bundles.
- `tally.json`: the numbers of the table above.

Provenance labels in these folders (`gate N`, `P1` to `P8`) are internal names of the build; `../docs/reproducing_paper_claims.md` maps them to figures and tables.
