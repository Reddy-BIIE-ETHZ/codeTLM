# Freeze of audit A5 (decoder scaling, P8 part 2 Part B)

Frozen on 30 November 2026: commit `5942aa06e6a738de98f2e01f2b0f2ac7022d7410`, tag `audit-A5-frozen` (local only, not pushed). This file and the ledger row of the script test were written after the tag. The workspace `audit_workspace_A5/` next to the repository holds `repo/` (a checkout of the tag by `git archive`), `bundle/` (271 files, `HASHES.txt` with 270 lines and `HASHES_SCRIPTS.txt` with 281 scripts inside; layout in `BUNDLE_P8_SCALING.md`), `A5_bundle.tar` (476,800,000 bytes, sha256 `673296e162ca313bc37447f484b3df27ddab18bb75920de41b201dda294b1c96`, in `A5_bundle.sha256`), `repo.bundle` (history up to the tag with the tags `audit-A4-frozen`, `audit-A4-followup-frozen`, `audit-A4-closed` and `lock-v1`; `git bundle verify`: complete history, sha1) and `AUDIT_PROMPT_A5_ready_to_paste.md`.

## Author's checks before the freeze (not audit evidence)

| Check | Result |
|---|---|
| `p8_scaling_b.py` and `p8_scaling_size.py` run on the verdict files of the bundle with the committed counts and E strata | `partB_decoder_scaling.json` and `partB_size_axis.json` identical to the committed files (`cmp`) |
| Verdict files: 9 arms x 3 seeds, 460 problems each; generation rows against verdict rows (uid, seed, number of samples, hit and distinct counts) | 0 mismatches in all 9 arms (seed 0) |
| Realised training sets from `prog_meta.json` (programs, problems, validation programs) | equal to `partB_training_counts.json` for the 5 data conditions |
| sha256 of the 27 checkpoints, recomputed on ALPS | equal to the `HASH_s*.txt` written by the training script (27 of 27) |
| Leg 0 sample (400 programs, 100 per recorded class) full runs in the bwrap sandbox | 300 of 300 programs of classes 1 to 3 give the recorded class; 5 programs carry a timeout letter |
| `leg0_p8.py` itself under bwrap (no network, root read-only, tmpfs /tmp) on every tenth program | 40 programs, all identical (job 4076157) |
| `HASHES.txt` and `HASHES_SCRIPTS.txt` against the bundle and the checkout | all lines OK |

## Open at the freeze, stated so that the audit does not read them as hidden

The seven known issues of `items_P8_scaling.md` (issues 1 to 4 corrected in the plan text with the original wording kept in brackets; 5 and 7 corrected the same day; 6 accepted and carried by item P8S-CL-1); the order of events of the first fraction job (item P8S-SA-15); the checkpoints, the statement features and the generation files are not in the bundle; Part A of the scaling plan and the rounds of P8 are unaudited.

## Cost

0 GPU-hours on GPU nodes. The preparation of the bundle on ALPS used one CPU job of 137 s (0.15 GPU-hours as billed, node-hours x 4) and the script test one CPU job of 43 s (0.05), both in the ledger.
