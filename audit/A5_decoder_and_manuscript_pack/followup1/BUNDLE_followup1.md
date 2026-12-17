# Bundle for the A5 follow-up 1: contents (1 December 2026)

Workspace `audit_workspace_A5_followup1/` next to the repository: `repo/` (file export of the tag `audit-A5-followup1-frozen`), `repo.bundle` (history up to the tag), `bundle/` (below) and `AUDIT_PROMPT_A5_followup1_ready_to_paste.md`. Bundle files not in the repository are listed with their source.

| Path | Content | Source | Supports |
|---|---|---|---|
| `fu1/qwen_match/{tasks.jsonl,statements.jsonl,out/,done/,worker_4078561_*.log,slurm_qwen_match_4078561.log}` | the matched Qwen run: 52 task files (46,000 samples with lineage, model, uid, temperature, top-p, draw, code, new tokens, hit_budget, statement_cut, gpu_s), 52 done records, worker and Slurm logs | ALPS `gate31/qwen_match/` (job 4078561) | F1-SA-1, 2, 7 |
| `fu1/qwen_match/gen_qwen7b_s0.jsonl`, `verdicts_qwen7b_s0.jsonl`, `verify_4080695.log`, `sacct_jobs.psv` | the verification input (`to_verify_format.py`), the staged verdicts (460 rows), the log of job 4080695, sacct rows of jobs 4078561, 4078628, 4078631, 4080695 | ALPS | F1-SA-3, 6, 7 |
| `fu1/frontier/{cal,full}_claude-{sonnet,opus}-5-5/`, `fu1/frontier/verdicts/{sonnet,opus}/verdicts_s0.jsonl` | requests map, batch ids, responses with stop reason and token counts (`results.jsonl`), the generation file in the format of `gate29_verify.py`, the staged verdicts | Mac (`frontier_gen.py`), ALPS (jobs 4078628, 4078631) | F1-SA-8 to 11 |
| `fu1/statements_E.jsonl` | the 460 statements of E as read by `frontier_gen.py` | `audit_workspace_A4/bundle/statements/statements.jsonl` | F1-SA-2 |
| `fu1/qwen_models/qwen_configs_and_sizes.txt` | `config.json` of Qwen2.5-Coder 1.5B, 7B, 32B and the sizes of their weight files | ALPS Hugging Face cache | F1-SA-15 |
| `fu1/reexec/problems.jsonl` | 400 programs (100 per recorded class) of the matched run and the two frontier models with the whole test suites, in the schema of `leg0_fu1.py` | `scripts/audit/build_reexec_fu1.py` | F1-SA-4, 5 |
| `fu1/{E_strata.json,frontier_comparison.json,llm_comparison.json,fig9_numbers.json,fig9_numbers.md,partB_*.json}` | copies of the files of `results/gate31/scaling/` | repository | convenience (the repository copies are the evidence) |
| `p8scaling/verdicts/<arm>/verdicts_s{0,1,2}.jsonl`, `p8scaling/logs/g31_r0_gen_*.log`, `p8scaling/jobs/` | the decoder arms' verdicts on E (9 arms x 3 seeds) and the round-0 generation logs (the 502 s of F1-SA-13) | audit A5 bundle (inherited) | F1-SA-12, 13, 16, 19 |
| `tables/{problems.csv,programs.csv.gz}`, `split/` | the programs and problems tables and split v2 (inherited) | audit A5 bundle | F1-SA-16, 17 |
| `inherited/gate1/final/problems_E.jsonl` | the 460 rows of E of `problems_gate1_all.jsonl` (sha256 of the full file 74c335832b21e226642790fa9e63947ed982309e6aa10a992ede5abdb4ffced8) | audit A5 bundle | F1-SA-4 |
| `HASHES.txt`, `HASHES_SCRIPTS.txt` | sha256 of every file of the bundle (except itself) and of every file under `scripts/` at the frozen commit (made from `git show <tag>:<file>`) | the freeze | chain of custody |

Not shipped, so graded NOT AVAILABLE if an item needs them: the decoder checkpoints, the invoice of the API, the Qwen2.5-Coder technical report (the 5.5 trillion tokens), the full `problems_gate1_all.jsonl` (364 MB; E rows only), the other seeds' generation files of the decoder arms.
