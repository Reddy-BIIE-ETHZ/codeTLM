# Freeze of audit A3 (package P4)

Frozen on 28 November 2026: commit `b0346a50f0f4ee2343e22c1ce31b4810874b319c`, tag `audit-A3-frozen` (local only, not pushed). The workspace `audit_workspace_A3/` next to the repository holds `repo/` (a checkout of the tag, made with `git archive`), `bundle/` (assembled with `scripts/audit/assemble_bundle_A3.sh`, 543 files, `HASHES.txt` inside), `A3_bundle.tar` (282,414,080 bytes) with sha256 `fd431a04b87c2b8799509a62457c442e3aa8d50d5716d9ae572899bddfa78577` in `A3_bundle.sha256`, and `AUDIT_PROMPT_A3_ready_to_paste.md` (the prompt with the commit and paths filled).

Before the freeze the authors ran the regeneration commands of the prompt on the assembled bundle and from the checkout of the tag: `cells.json` was byte-identical to the committed one, and the tables of gates 16, 17 and 18, `cell_costs.csv` and `cost_curve.csv` were identical (author's check, not audit evidence).

Corrections made while preparing the audit, before the freeze and recorded in the documents: the top rung is 5,808 and not 5,878 (the corrections section of `P4_PACKAGE.md`); the failing-program count of the training problems is 453,101, with the 460,014 of the gate 10 report explained (`gate15_report.md`); the statement about the clonotype counts in `gate18_report.md` was rewritten to say what the numbers show (60% to 94% of the programs, nearly constant fraction).

Cost of the bundle: 0 GPU-hours (Mac, and the sacct and token files fetched from ALPS).
