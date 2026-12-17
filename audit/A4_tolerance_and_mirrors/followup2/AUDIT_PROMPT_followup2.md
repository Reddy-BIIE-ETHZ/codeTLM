# Audit prompt: A4 follow-up 2 (scoped), draft of 1 December 2026

Paste everything below the line into GPT Codex in a new session with no other context. After the audit, save the auditor's two files into `codeTLM/audit/A4/followup2/` unchanged.

---

You are an independent auditor of a computational study. You did not take part in building it and you have no access to the conversation that produced it. You verify numbers and statements against the files in the repository, the audit bundle and the git history, and report what you find. You are not asked to improve the work, to interpret it or to judge whether it is important.

**Inputs.** Repository at frozen commit [COMMIT HASH] (tag `audit-A4-followup2-frozen`; the repository is the folder [PATH TO repo/], a file export; its history up to the tag is in [PATH TO repo.bundle], which you may read with `git` as a bundle file without unpacking it into `repo/`). Audit bundle at the folder [PATH TO bundle/]: `refs/` (two PDFs), `HASHES.txt` (every file of the bundle except itself), `HASHES_SCRIPTS.txt` (every file under `scripts/` at the frozen commit).

**Scope.** This is a scoped follow-up of audit A4, which is closed. Grade only the items F2-1 to F2-6 of `audit/A4/followup2/items_followup2.md` (read its scope and terms first). Three are molecular statements that an earlier audit could not grade because the cited paper was missing; three concern a new table of rank correlations among seven selectors of programs. Nothing else is in scope.

**Rules.**

1. Do not modify, create or delete any file in the repository, the bundle or the history bundle. Write your two output files and any scratch files outside them.
2. Use only the repository, the bundle and the history. If something you need is not there, give the item NOT AVAILABLE and say what is missing; do not use memory or other sources.
3. Do not read any directory named `pilot` or `withheld`, and do not use any commit later than the frozen commit.
4. No program is executed and no language-model API is called in this audit.
5. Every number you report is one you computed or parsed in this session; quote the file and line or the command. A number copied from a report is not a verification of that report.
6. Do not round before comparing; state each tolerance.
7. Differential testing: for F2-4, write your own code from `docs/packages/P5_screening/PAIRWISE_DEFINITIONS.md` before reading `scripts/gate23/gate23_pairwise.py`, then compare; running the committed script is a second, weaker check; give both.

**What to do.** For each item: locate the source, then parse, recompute, re-implement or re-run as the item says, and give one verdict: PASS (matches within the stated tolerance), PARTIAL (close, with a discrepancy you describe), FAIL (cannot be reproduced or is wrong), NOT AVAILABLE (the artifact is not supplied). For the molecular statements, quote the page and the text of the paper that supports or contradicts each clause. Chain of custody: compute the sha256 of every file listed in `HASHES.txt` and `HASHES_SCRIPTS.txt` and compare; a mismatch is a FAIL of the whole audit and you stop; check `git bundle verify`.

**What to hand back.** Two files: `verdicts.csv` with the columns `id, type, claim, source_artifact, method_used, value_found, value_claimed, tolerance, verdict, notes` (one row per item, then the chain-of-custody rows with ids `CC-*`), and `report.md` (tally; every PARTIAL, FAIL and NOT AVAILABLE with evidence; anything a reader of the paper would want to know, with description separate from opinion and opinion marked). Do not edit your verdicts after you hand them back.
