# Freeze of audit A4 (packages P5, P6 and P7)

Frozen on 29 November 2026: the commit that carries the tag `audit-A4-frozen` (its hash is in the ready-to-paste prompt and in `repo.bundle`; a file cannot name the commit that contains it) (local only, not pushed). A first freeze at commit `869be44abf68c4bd428811abbba7a5f9f60c37d6` was made earlier the same day and never sent to the auditor; the tag was deleted and set again here after the 22 arXiv papers of the literature notes were added to the bundle (the expert allowed the download), which changed the manifest, the item files and this record and nothing else. The workspace `audit_workspace_A4/` next to the repository holds `repo/` (a checkout of the tag, made with `git archive`), `bundle/` (assembled with `scripts/audit/assemble_bundle_A4.sh`, `HASHES.txt` and `HASHES_SCRIPTS.txt` inside; the number of files, the size of the archive and its sha256 are in `FREEZE_BUNDLE.md` and in `A4_bundle.sha256` of the workspace), `A4_bundle.tar` (sha256 in `A4_bundle.sha256`), `repo.bundle` (the history up to the frozen commit and the tags `audit-A3-closed`, `audit-A3-followup-frozen` and `lock-v1`, verified with `git bundle verify`: complete history, sha1), `author_checks_A4.sh` (also in `audit/A4/`) and `AUDIT_PROMPT_A4_ready_to_paste.md` (the prompt with the commit and paths filled). After the audit the auditor's two files go to `audit/A4/`.

The repository at the frozen commit also holds the files of package P8 (gate 30, split v3 and the evaluation set, the scripts of gate 31). They are outside this audit and the prompt says so.

## Before the freeze

The three item files were drafted by three agents, each reading its own package, and then used to correct the documents: 49 findings of the drafting pass (17 in P5, 15 in P6, 18 in P7, with further wording fixes found on the second reading), recorded in `PRE_AUDIT_CORRECTIONS_P5.md`, `_P6.md` and `_P7.md`. Text corrections only: no computed number, data file or hash file changed, except the ledger rows (calibration cost 2.56 to 2.60 and the cumulative API figure 676.69 to 676.73, the rerun of the novelty jobs 0.06 to 0.10 from the Slurm accounting) and the hash records added for files that had none (`results/gate24/HASHES.txt`, the line of `parse.npz` in `results/gate26/HASHES.txt`, `results/gate27/HASHES_DATA.txt`, the line of `out_scores.npz` in `results/gate27/HASHES_HEADS.txt`). The one-body merge of gate 26 had no script; `scripts/gate26/gate26_merge_onebody.py` was written after the fact and reproduces every array of the committed `variants_held_scores.npz` from the scoring output of ALPS (whose three one-body columns are empty) and `onebody.npz`.

Hash checks made on ALPS while building the bundle: the three Lock heads copied to `gate19/lock_heads/`, the three heads of gate 27, the three decoders, the 13 files of `results/gate19/HASHES_PREP.txt`, the gate 1 problems file and split v2 all have the recorded sha256 values. The generation files of seed 0 align with `verdicts_s0.jsonl` on all 2,261 rows.

## Author's checks (not audit evidence)

Run with `author_checks_A4.sh` on the checkout and the bundle, before the tag (the content of the checkout is the tagged commit except for the hash line of `out_scores.npz`, added in the last commit before the tag):

| Check | Result |
|---|---|
| Gate 21 tables, curves, summary regenerated from the committed inputs | identical (3 files) |
| Gate 22 tables and summary | identical (2 files) |
| Gate 23 tables, summary; the sample and its keys | identical (4 files) |
| Gate 25, 26 and 27 tables and summaries (gate 27 with `out_scores.npz` from the bundle) | identical (6 files) |
| Recorded hashes of gates 24, 25, 26 and 27 data files | OK, with `out_scores.npz` checked in the bundle after the hash line was moved |
| The three gate 27 heads, the three decoders, the three Lock heads | OK |
| Gate 29 tables and summary from the committed verdicts | one line of the tables (the interval ends of the gate 23 sample row) and one digit of the summary differ, as the item file P7 states: the row depends on `PYTHONHASHSEED` |
| Leg 0, P5, 70 programs (every tenth of the sample) under `bwrap` on ALPS with `leg0_p5.py` | letters and output hashes identical |
| Leg 0, P5, all 700 programs of the sample, run by the preparation in the sandbox | 698 identical letters, 699 identical hash vectors; the two differences involve a timeout letter |
| Leg 0, P7, 300 programs of classes 1 to 3 | the staged class equals the recorded class for 300 of 300; 6 programs have a timeout letter in a full run; the sanity set accepts 7, 1 and 15 known passing programs and rejects every wrong-answer and broken program |

Not run before the freeze: the commands that need files outside the committed inputs and the bundle (the gate 19 finalisation with the one-body scores, the gate 24 inventory with ALPS paths).

## Open at the freeze, stated so that the audit does not read them as hidden

The items listed under 'Open at the freeze' in `PRE_AUDIT_CORRECTIONS_P5.md`, `_P6.md` and `_P7.md`. In addition: the venue papers of the literature notes of P5 and P6 that have no arXiv version are not in the bundle (the 22 arXiv papers are, in `refs/`); the API invoice is not in the bundle; the authors recorded no per-test verdict letters for the decoder sample, so only the staged class is compared.

## Cost

0 GPU-hours on GPU nodes. The preparation of the bundle on ALPS used three single-node CPU jobs (711 s in all), 0.79 GPU-hours as billed in the ledger (node-hours x 4); the other work ran on the Mac.
