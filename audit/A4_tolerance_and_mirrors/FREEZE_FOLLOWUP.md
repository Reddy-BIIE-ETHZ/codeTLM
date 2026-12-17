# Freeze of the A4 follow-up audit (packages P5, P6 and P7)

Frozen on 29 November 2026: commit `2c8927ceacfff11b258baa708dd76813b65367ab`, tag `audit-A4-followup-frozen` (local only, not pushed). The workspace `audit_workspace_A4_followup/` next to the repository holds `repo/` (a checkout of the tag, `git archive`), `bundle/` (version 2: the files of version 1 plus `inherited/`, `p5/gate23_logs/`, `p5/gate23_file_times.txt`, `p5/seed_sensitivity_work/`, `p6/parse_diagnosis/` and `jobs/sacct_A4_followup.csv`, listed in `followup/FOLLOWUP_BUNDLE.md`; 291 files, `HASHES.txt` and `HASHES_SCRIPTS.txt` inside), `A4_bundle_v2.tar` (1,898,489,856 bytes) with sha256 `dbc89445dfd7a6c75c31a1dd2eabd644d994e154cc6f12339b3df6338b7e0b8e` in `A4_bundle_v2.sha256`, `repo.bundle` (the history up to both A4 tags and the tags `audit-A3-closed`, `audit-A3-followup-frozen` and `lock-v1`, verified with `git bundle verify`: complete history, sha1) and `AUDIT_PROMPT_A4_followup_ready_to_paste.md`. After the audit the two files go to `audit/A4/followup/` (`verdicts_followup.csv`, `report_followup.md`).

## Author's checks before the freeze (not audit evidence)

Run on the checkout of the tag and the bundle:

| Check | Result |
|---|---|
| Compile of the 356,622 variants under Python 3.12.16 (offline container, no execution) against the new `parse.npz` | 0 differences |
| The two flag files `parse.npz` (3.12) and `parse_py36.npz` (3.6.15) | differ in 2,011 rows: 2,010 recorded failures that compile under 3.12, 1 recorded pass that does not |
| Gate 26 tables and summary regenerated from `parse.npz`, and the `_parse_py36` versions from `parse_py36.npz` | all four files identical |
| Gate 22 tables and summary regenerated | identical |
| Gate 29 tables regenerated | one line differs, the interval ends of the gate 23 sample row, which depend on `PYTHONHASHSEED` (stated in the report) |
| The four inherited files of `bundle/inherited/` | the sha256 values recorded in the repository (checked on arrival) |

Cost: 0 GPU-hours on GPU nodes; the three CPU jobs of the parse diagnosis used 0.20 GPU-hours as billed in the ledger (node-hours x 4).
