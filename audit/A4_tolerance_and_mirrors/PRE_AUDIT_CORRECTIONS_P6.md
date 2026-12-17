# Pre-audit corrections, package P6 (29 November 2026, before the freeze of audit A4)

Scope: text corrections to the P6 documents (package, definitions, gate reports, literature note, folder README) and one docstring (`scripts/gate26/gate26_score.py`), made after the drafting of `audit/A4/items_P6.md` found 15 discrepancies. No number computed by a script was changed, nothing that writes to `results/` was run, and no data output (npz, json, csv, pt) or hash file was edited. The approved text of `P6_PACKAGE.md` and of the definitions files is kept; statements were added as addenda or corrections sections, and one qualifier was added in place at `P6_PACKAGE.md` line 30. No `::: mol` block needed a number change; the block of gate 26 (line 56) held an overstated claim and was reworded. The 866 problems of the `::: mol` block of `gate24_report.md` (line 36) are the problems with a partial pair below cosine 0.8 and stay.

## Table

| No. | Finding | Action | Place after the change |
|---|---|---|---|
| 1 | Gate 24 paired "866 problems" with the 3,273 parents of gate 25, which come from 868 problems | Corrected | `gate24_report.md` line 41 |
| 2 | The package's "76,920 partial passes" counts the pairs with the 20 nearest problems; with the 20 random ones the total is 112,410 | Corrected | `P6_PACKAGE.md` line 30; corrections section lines 91 to 101 |
| 3 | "Balanced by construction" holds for the scan only; 1,002 of 4,902 held-out library parents have survivors only and the library rows use 3,900 parents and 228,556 of 258,486 variants | Corrected and disclosed | `gate24_report.md` line 31; `gate26_report.md` lines 26 and 62; `DEFINITIONS_LEVEL2A.md` lines 34 and 35 |
| 4 | The structure model was fitted on 1,003,081 pairs of 20,000 randomly drawn variants; the definitions say 500,000 pairs by hash | Disclosed | `DEFINITIONS_LEVEL2B.md` line 34; `gate27_report.md` line 48 |
| 5 | The definitions expect 29 parents on the binder endpoint; the endpoint has 120 parents from 29 problems | Disclosed | `DEFINITIONS_LEVEL1.md` line 38; `gate25_report.md` line 51 |
| 6 | Random order (selector 1 of level 1) has no row | Disclosed | `DEFINITIONS_LEVEL1.md` line 39; `gate25_report.md` line 50 |
| 7 | AUC 0.84 was attributed to the number of edits; the practice row uses the number of edits, the arm and the `full` flag | Corrected | `gate26_report.md` lines 44 and 56 (the mol block) |
| 8 | The rank of the replacement (AUC 0.571, interval 0.566 to 0.576) was listed as not predicting survival | Corrected | `gate26_report.md` line 43 |
| 9 | The one-body columns of `variants_held_scores.npz` come from a repair join that no committed script copies in | Disclosed (the merge script is open) | `gate26_report.md` line 69; docstring of `scripts/gate26/gate26_score.py` lines 4 to 5 |
| 10 | No recorded hash for `inventory_*.json`, `parse.npz`, `labels.npz`, `testmeta.json`, `out_scores.npz`; the heads and `out_scores.npz` are untracked; `gate27_tables.md` cannot be regenerated from the repository alone | Disclosed (the hashes are open) | `gate24_report.md` lines 45 to 47; `gate26_report.md` line 70; `gate27_report.md` line 52 |
| 11 | Promised and not delivered: median rank, fold-enrichment, recovery curves, 0.9 recall, a cost panel, a composition correlation, a coverage baseline | Disclosed | `P6_PACKAGE.md` lines 91 to 101; `gate25_report.md` line 56; `gate26_report.md` line 73; `gate27_report.md` line 54; `DEFINITIONS_LEVEL2A.md` line 36; `DEFINITIONS_LEVEL2B.md` line 36 |
| 12 | The literature note's two additions (cross-problem against within-problem; the runner) were not carried out | Disclosed | `literature_selection.md` lines 36 to 41; `gate27_report.md` line 53 |
| 13 | `docs/FIGURE_PLAN.md` line 56 says A4 packages create no new frozen artifact; `docs/packages/README.md` line 15 and the P6 README say "not started" | P6 README corrected; the two shared-file lines are open | `docs/packages/P6_offtarget/README.md` line 3; `P6_PACKAGE.md` line 101 |
| 14 | The Lock heads were read from `gate19/lock_heads/` on ALPS; the recorded hashes are of `data/lock_v1/heads_p3_full/` | Disclosed (the hash comparison is open) | `gate25_report.md` line 53; `gate26_report.md` line 71 |
| 15 | `gate27_train.py` before training differs from the version that ran by 3 lines (a local ordinal rank replaces the scipy rank) | Disclosed | `gate27_report.md` line 51; `DEFINITIONS_LEVEL2B.md` line 37 |

Counts: 6 corrected (1, 2, 3, 7, 8 and the P6 README part of 13), 9 disclosed (4, 5, 6, 9, 10, 11, 12, 14, 15). Items 9, 10, 13 and 14 keep an open part (below).

## Claims whose strength changed

- Gate 26: AUC 0.84 is no longer attributed to the number of edits alone; it belongs to practice on three edit features, and the tables do not separate them (`gate26_report.md` lines 44 and 56).
- Gate 26: the rank of the replacement (0.571) is described as predicting survival slightly, no longer as not predicting it (line 43).
- Gates 24 and 26 and the level 2a definitions: "balanced by construction" now applies to the scan only (survivors are 56.8% of the library sample; 1,002 library parents with survivors only are left out).
- Gate 27: the report now states that structure alone has the highest change recall at 3 and 5 tests (line 50), so the gain of the head is mainly in the AUC and at the first test.
- Gate 24 and the package: the 868 problems and the 112,410 partial pairs replace the mixed 866 and the near-only 76,920.

## Open at the freeze: what the expert adds in shared or protected files

1. Lines in shared files that were not touched:
   - `docs/FIGURE_PLAN.md` line 56, the A4 row: "Each reads the frozen heads and the table and creates no new frozen artifact". Gate 27 creates three frozen heads (`results/gate27/HASHES_HEADS.txt`).
   - `docs/packages/README.md` line 15: `| P6_offtarget/ | Off-target screening | Fig 8 | Not started |`.
2. Hashes to record (sha256 as computed on the working copy on 29 November 2026; the expert records them in a new hash file, not in the existing `HASHES*.txt`):

   | File | sha256 |
   |---|---|
   | `results/gate24/inventory_g7.json` | `22d5080c2a2b30735e8f56aa30d11caa60ffe0c895c508b374d06fe20f8e8d96` |
   | `results/gate24/inventory_dms.json` | `0bda68919e9d4b7c665c21e8757a327956d53c571e99bafb93f5bcae7af48b83` |
   | `results/gate26/parse.npz` | `38d72220ef7d9b2963cebd923c566392fe1d82b6c0cab6f0e6574d1cdd47a597` |
   | `results/gate27/labels.npz` | `ddbc0bb30b6e31d0c9bc21d0ea0ef94726fde60884fa2d83ee5213427a0f9b6e` |
   | `results/gate27/testmeta.json` | `72db5b3ccb1d8b64c29317983900ef89b20cf4d1bfdf07d45f6161f435a7dd85` |
   | `results/gate27/out_scores.npz` (untracked, 34,278,279 bytes) | `2ce27b7d58fb5705ee6a069482f405c22914d41f07e3cd9ddac208a9c82eb0b9` |

   The heads are already hashed in `results/gate27/HASHES_HEADS.txt` and match the files in the working copy. The head files and `out_scores.npz` are untracked (`results/gate27/.gitignore`) and must go into the bundle.
3. The one-body merge step that reproduces the committed columns of `results/gate26/variants_held_scores.npz` (the array values of the two files are equal, with no missing value; the compressed file will not be byte-identical, so a check on array equality is the test):

       import numpy as np
       Z = dict(np.load("variants_held_scores.npz")); O = np.load("onebody.npz")
       for k in ("cond", "unc", "ntok"): Z[k] = O[k]
       np.savez_compressed("variants_held_scores_merged.npz", **Z)

   `onebody.npz` is in the row order of `variants_held_scores.npz` (`gate26_onebody.py`). The analysis script reads `cond` and `unc` from `variants_held_scores.npz`.
4. The hash question for the Lock heads in `gate19/lock_heads/` (item 14): on ALPS, `sha256sum $C/gate19/lock_heads/heads_full_s{0,1,2}_e3.pt` must equal the three values of `lock/LOCK_SHA256.txt` for `heads_full_s{0,1,2}_e3.pt`: `e29cee7d91ccc4a8829a769b536e67b5b5e8975a9b5b27aad9cc6a77e1a8ab2a`, `7c663fa7c2fccc04453c46bf2f3a441a3426c305dcbb37904745d864abb22b57`, `bdf3f89720388fa3a9f9ecd9556e557e88552de068d4f197b024831bf7ea70b9`. If they do, `gate25_report.md` line 53 and `gate26_report.md` line 71 can say the copy is identical to the Lock; if not, the scores of gates 25 and 26 rest on a different head file and the item is a FAIL of custody.
5. Also open: the relation between `gate4/dms_verdicts/dms_verdicts_*.jsonl` and the 16 files hashed in A1 as `scan_verdicts_NN.jsonl`; the interpreter version of `gate26_parse.py` on ALPS.
