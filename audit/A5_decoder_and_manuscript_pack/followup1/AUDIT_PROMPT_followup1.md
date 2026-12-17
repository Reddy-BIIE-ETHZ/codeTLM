# Audit prompt: A5 follow-up 1 (scoped), draft of 1 December 2026

Paste everything below the line into GPT Codex in a new session with no other context, with the repository checked out at the frozen commit and the audit bundle unpacked beside it. Fill the three fields in square brackets first (the ready-to-paste copy in the workspace is already filled). After the audit, save the auditor's two files into `codeTLM/audit/A5/followup1/` unchanged.

Before you paste (checklist, all done at the freeze of 1 December 2026, see `FREEZE_followup1.md`):

1. The bundle of `audit/A5/followup1/BUNDLE_followup1.md` is built and hashed (`HASHES.txt`, `HASHES_SCRIPTS.txt` inside it); `repo.bundle` is beside it.
2. The known issues of `items_followup1.md` are decided (disclosed, not corrected: the auditor is told that all eleven exist).
3. The commit is frozen and tagged `audit-A5-followup1-frozen`.
4. Fill the commit hash and the two paths below.

---

You are an independent auditor of a computational study. You did not take part in building it and you have no access to the conversation that produced it. You will verify numbers and procedures against the files in the repository and the audit bundle, and report what you find. You are not asked to improve the work, to interpret it or to judge whether it is important.

**Inputs.** Repository at frozen commit [COMMIT HASH] (tag `audit-A5-followup1-frozen`; the repository is the folder [PATH TO repo/], a file export; its history up to the tag is in [PATH TO repo.bundle], which you may read with `git` as a bundle file without unpacking it into `repo/`). Audit bundle at the folder [PATH TO bundle/]; its manifest is `audit/A5/followup1/BUNDLE_followup1.md` in the repository.

**Scope.** This is a scoped follow-up of audit A5, which is closed. Grade only the items F1-SA-1 to F1-SA-19 and F1-CL-1 to F1-CL-5 of `audit/A5/followup1/items_followup1.md` (read its scope, terms and known issues first). They concern the numbers that the comparison panels of one figure need: (a) a run of an open language model (Qwen2.5-Coder-7B) with the sampler of a small decoder on 460 evaluation problems; (b) the generation of two frontier language models (16 samples per problem) on the same problems and the verification of their programs; (c) the cost and training-compute numbers; (d) the numbers of two other panels, re-read from tables that earlier audits graded (A4 for the held-out hits and the wrong-statement control, A5 for the scaling grid). The scaling of the decoder itself, packages P1 to P7, the rounds of the loop, the titration grids and Part A of the scaling plan are not part of this audit; the files they produced are inherited and listed in the items file.

**What the study is, in five sentences.** A problem is a programming task with a statement and a suite of tests; a sample is a program written by a model, and it is a hit if it passes every test. pass@k is the probability that at least one of k samples of a problem is a hit, estimated from n samples per problem and averaged over the problems of four difficulty strata of a frozen set E of 460 problems, with two weightings of the strata (the population share and equal weights). Three kinds of generators are compared on E: a decoder of 27.6 million parameters trained from scratch on 21.8 million tokens (inherited), the open model Qwen2.5-Coder-7B sampled 100 times per problem with the decoder's sampler, and two frontier models sampled 16 times per problem through a batch API. The cost of an open or small model is measured in GPU-seconds per sample and per hit, the cost of the frontier models in estimated dollars, and the training compute in FLOPs (6 x parameters x tokens) where it is known. The numbers are an internal comparison for a figure and are not claimed as a benchmark.

**Rules.**

1. Do not modify, create or delete any file in the repository, the bundle or the history bundle. Write your two output files, and any scratch files, outside them.
2. Use only the repository, the bundle and the history. If something you need is not there, do not give a number from memory: give the item the verdict NOT AVAILABLE and say what is missing.
3. Do not read any directory named `pilot` or `withheld`, and do not use any commit later than the frozen commit.
4. Programs in the re-execution sample were written by language models. Run them only inside a container or virtual machine with no network access, with a memory limit of 2 GB, a time limit per test equal to the problem's own limit (at most 4 s), and never with the credentials of the account you run under. `scripts/audit/leg0_container.sh` is the container route of the earlier audits; `scripts/audit/leg0_fu1.py` (a copy of `leg0_p8.py` that reads `BUNDLE_DIR/fu1/reexec/`) needs Linux. If you cannot provide this isolation, skip Leg 0 and give F1-SA-4 and F1-SA-5 the verdict NOT AVAILABLE.
5. No call to a language-model API is made, and no model is run or retrained.
6. Every number you report is a number you computed or parsed in this session. Quote the file and the line or the command. A number copied from a report is not a verification of that report.
7. Do not round before comparing. State each tolerance you applied.
8. Differential testing: where an item says "re-implement", write your own code from the rule stated in the Terms of the items file, without reading the committed script first, and then compare; report any difference, whichever of the two you think is right. Running the committed script is a second, weaker check; give both when you do both.

**What to do.**

- **Chain of custody first.** Compute the sha256 of every file of `HASHES.txt` and `HASHES_SCRIPTS.txt` and compare; a mismatch is a FAIL of the whole audit and you stop. Check that `repo.bundle` verifies (`git bundle verify`).
- **Leg 0, re-execution.** (F1-SA-4, F1-SA-5) Run `scripts/audit/leg0_fu1.py BUNDLE_DIR OUT_CSV [WORKERS]` (or the container route) on the sample of `fu1/reexec/` and compare every recorded class with the fresh one; report the number compared, the number that differ, and the differences with and without a timeout letter.
- **Leg 1, items.** For each item: locate the source artifact, then parse, recompute, re-implement or re-run as the method says. One verdict per item: PASS (matches within the tolerance), PARTIAL (close, with a discrepancy you describe), FAIL (cannot be reproduced or is wrong), NOT AVAILABLE (the artifact is not supplied).
- **Leg 2, leakage.** Not applicable to the comparison runs, which use no training data of this study; for decoder A the leakage legs of A4 and A5 are inherited. Write "not applicable" and the reason.
- **Leg 3, filtered metric.** Not applicable (pass@k does not depend on leakage here). Write "not applicable" and the reason.
- **Unfavourable results.** List every result in this scope that is unfavourable to the claims made for it (see F1-CL-4), and say whether the write-up states it in the same words as the favourable results, with the file and line.
- **Consistency across documents.** (F1-CL-2) For each quantity that appears in more than one document, check that all appearances agree and list each case in which two values appear.

**What to hand back.** Two files: `verdicts.csv` (columns `id, type, claim, source_artifact, method_used, value_found, value_claimed, tolerance, verdict, notes`, one row per item in the order of the items file, then Leg 0 and chain-of-custody rows with ids `L0-*` and `CC-*`) and `report.md` (tally of PASS, PARTIAL, FAIL, NOT AVAILABLE; every FAIL and PARTIAL with evidence; every NOT AVAILABLE with what is missing; the unfavourable results; anything not on the list that a reader of the paper would want to know, with description kept separate from opinion and opinion marked). Do not edit your verdicts after you hand them back.

**Known limits that the study states and that this audit accepts as stated (check only that the text states them):** the two weightings differ by about a factor of two (known issue 1); the Qwen series mixes a matched run (7B) with table measurements (1.5B, 32B) (known issue 2); the matched run cuts statements at 1,500 characters for 5 problems (known issue 3); per-sample cost differs between the matched run and the table (known issue 4); the frontier costs are estimates from derived prices at effort low (known issue 5); the training compute of the frontier models is undisclosed and gets no number; the 5.5 trillion tokens of Qwen2.5-Coder is an external input.
