# Freeze of the A4 follow-up 2 (scoped), written after the tag

Frozen on 1 December 2026: commit `a3861bd6270926cca1d5608314505bc029290d5e`, tag `audit-A4-followup2-frozen` (local only, not pushed). Workspace `audit_workspace_A4_followup2/` next to the repository: `repo/` (git archive of the tag), `repo.bundle` (history up to the tag with `audit-A4-closed`, `audit-A5-closed`, `lock-v1`; `git bundle verify`: complete history, sha1), `bundle/` (`refs/Reddy_VibeCoding_SFM_2026.pdf` sha256 2aa1145a..., `refs/Reddy_dtSFM_bioRxiv_2026.pdf` 83f9dd0e..., `HASHES.txt`, `HASHES_SCRIPTS.txt` with 289 scripts) and `AUDIT_PROMPT_A4_followup2_ready_to_paste.md`.

Author's checks before handing over (not audit evidence): `gate23_pairwise.py` run from a copy of the export regenerates `pairwise_spearman.json` and `.md` byte for byte; the overlapping pairs agree with the audited tables at their printed precision (TLM and Sonnet 0.298 against 0.30, Opus 0.225 against 0.22, Fable 0.202 against 0.20; TLM and execution agreement 0.288 on the 300 problems against 0.27 on 1,150); the clauses of the three molecular statements were found in the vibe-coding paper by text search (5-7 million parameters, under one hour on one GPU, leakage above 10% dropped, degenerate split in 5 of 6, leakage at nominal thresholds in 4 of 6).

Cost: none (CPU on the Mac; no GPU, no API).
