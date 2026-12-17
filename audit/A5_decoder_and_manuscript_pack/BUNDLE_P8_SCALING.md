# Bundle for audit A5 (decoder scaling): contents (30 November 2026)

Status: built on 30 November 2026 and frozen the same day (tag `audit-A5-frozen`, `FREEZE_A5.md`); audited on 1 December 2026 (`report.md`, `verdicts.csv`). The status line of the first draft (freeze not yet made) is superseded.

| Path | Content | Source | Supports |
|---|---|---|---|
| `p8scaling/verdicts/<arm>/verdicts_s{0,1,2}.jsonl` | staged verdicts (`uid`, `cls`, `hits`, `unique`) of every arm on E; 9 arms x 3 seeds, 460 lines each | ALPS `gate31/<arm>/genE/` | SA-10, SA-12 to SA-19 |
| `p8scaling/prep/<arm>/{prog_meta.json,prog_offsets.npy,tokenizer.json,val_clusters.json}`, `prep_sha256.txt` | realised training sets of the 5 data conditions (rscale_f0.0625, f0.125, f0.25, f0.5 and r0; the size arms use rscale_f0.25 and r0); `prog_ids.npy` is not shipped, its sha256 is in `prep_sha256.txt` | ALPS `gate31/<arm>/prep/` | SA-2 to SA-5, SA-17 |
| `p8scaling/logs/` | training, generation, verification and preparation logs of the arms; Slurm logs of jobs 4072353, 4072387 and 4072964 | ALPS `logs/` | SA-5 to SA-8, CL-6 |
| `p8scaling/heads/<arm>/HASH_s*.txt`, `checkpoint_sha256.txt`, `mtimes.tsv` | hashes written by the training script, sha256 of the 27 checkpoints recomputed on ALPS, modification times of checkpoints, hash files and first and last generation files. The checkpoints are not shipped (105 MB to 370 MB each) | ALPS `gate31/<arm>/dec/`, `genE/` | SA-8 |
| `p8scaling/gen_files.tsv` | name, size and time of every generation file of the 9 arms | ALPS | SA-10 |
| `p8scaling/reexec/problems.jsonl`, `alignment_check.json`, `alps_leg0_summary.json` | 400 generated programs of seed 0 pooled over the 9 arms (100 per recorded class 0 to 3, smallest blake2b-4 of `a5leg0\|arm\|uid\|index` within the class, distinct programs per problem) with tests, recorded class, `alps_letters` from a full run in the bwrap sandbox, and the check that generation rows align with verdict rows | built by `a5_build.py` | SA-10, SA-11 |
| `p8scaling/split/` | `gate30_split_v3.json`, `gate30_E.json`, `gate30_HASHES.txt`, `gate30_summary.json`, `E_uids.json` | ALPS `gate30/`, `gate31/` | SA-1, SA-4 |
| `p8scaling/jobs/sacct_scaling.csv` | sacct rows of jobs 4072353, 4072387 (array 0-3), 4072964 (array 0-3) and the round-0 decoder jobs | ALPS `sacct` | SA-15, SA-16 |
| `tables/programs.csv.gz`, `tables/problems.csv`, `split/split_v2.json`, `split/split_v2_sha256.txt` | inherited from the A4 follow-up bundle, with the sha256 of `lock/LOCK_SHA256.txt` | A4 follow-up bundle | SA-1, SA-3 |
| `inherited/gate1/final/problems_gate1_all.jsonl` | the tests of every problem (needed for SA-1 and Leg 0) | A4 follow-up bundle | SA-1, SA-11 |
| `HASHES.txt`, `HASHES_SCRIPTS.txt` | sha256 of every file and of the scripts at the frozen commit | built by the freeze | chain of custody |

Not shipped, so graded NOT AVAILABLE if an item needs them: the 27 checkpoints and the statement features (P8S-SA-9, re-sampling), the generation files of all seeds (100 MB each; `gen_files.tsv` lists the 12 files of each arm that exist on ALPS: seeds 0, 1 and 2, four shards each; only the 400 programs of the sample are shipped), `prog_ids.npy`.
