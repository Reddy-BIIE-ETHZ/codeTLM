# Closure notes, audit A5 follow-up 1 (1 December 2026)

Frozen at tag `audit-A5-followup1-frozen` (commit `b98d6fd`). The returned files are saved unchanged in `returned/` (`report.md` sha256 `7de59bd669bbc992e7a83c7c34aab4ba4e5f1e437c1dd61aa82dd9f1ee075687`, `verdicts.csv` sha256 `3576787477aa1351fb65ac1aa54310d3f5275ef11d15d57ece94bdba992a66fd`; hashes of all 100 returned files outside the auditor's `history.git` in `returned/ALL_FILES_SHA256.txt`; the 431 MB auditor workspace stays in `audit_workspace_A1/audit_a5_followup1_independent/`).

## Result

24 items of the study: 17 PASS, 4 PARTIAL, 3 FAIL; 7 operational checks of the auditor (Leg 0 fresh verification L0-1 to L0-3, custody CC-1 to CC-4) all PASS. Leg 0 reproduced 400 of 400 classes with no difference. Legs 2 and 3 not applicable (no study training data in the comparison runs; no leakage filter).

| Item | Verdict | Finding | Disposition |
|---|---|---|---|
| F1-SA-2 | FAIL | `qwen_worker.py` cuts a statement at 1,500 tokens of the model's tokenizer, not 1,500 characters as the Terms said; 258 statements exceed 1,500 characters, 5 problems (500 samples) were cut; matched statements are in uid order, frontier in flattened stratum order (same content by uid) | Code is the record. Prose corrected in `LLM_COMPARISON.md` section 5/7. Frozen items and prompt not edited |
| F1-SA-9 | FAIL | `frontier_gen.py` `code_of` takes the first fenced block (`re.search`), the items said the last Python block; the last block would differ for 106 of 7,360 Sonnet and 43 of 7,360 Opus responses; alternative programs not executed | Code is the record, prose corrected. Effect on pass@k not measured: open item 1 below |
| F1-SA-11 | FAIL | Frontier cost sum is 96.021431 USD (31.860722 + 64.023974 + 0.044445 + 0.092290), not 95.02; prices (1 and 5, 2 and 10 USD per million tokens) are reconstructed from gate 23 spend fields, no invoice | Ledger amount corrected to 96.02 USD, cumulative API 773.83 to 774.83, `LLM_COMPARISON.md` corrected. Prices stay labelled as estimates: open item 2 |
| F1-SA-15 | PARTIAL | Arithmetic of all FLOPs PASS (6ND from stored parameter counts); the 5.5e12 training-token input of the Qwen models is NOT AVAILABLE to the auditor (technical report not supplied) | Accepted as an external input; Figure 9c labels the Qwen positions "6ND with the published token count" and `fig9_data.csv` tags them `external input`. No frontier FLOPs point |
| F1-CL-1 | PARTIAL | Combined cost wrong (above); "reproduced within 0.001" false (0.0770 against 0.0783, difference 0.0013); "distinct" and "compiled" counts are within-problem sums; "equal inference compute" compares budgets of 4.37 and 2.21 GPU-seconds per problem | All four sentences rewritten in `LLM_COMPARISON.md` |
| F1-CL-2 | PARTIAL | "61 GPU-hours for every model result including scaling" has the wrong scope; stale "are running" status in `MESSAGE_BY_FIGURE.md`; "37% of problems" pool ceiling in `HEADLINES.md` and `OUTLINE.md` (0.364 is the pool of 8, 0.618 the pool of 112) | Corrected in the three documents |
| F1-CL-3 | PARTIAL | Ledger sums reproduce: P1 gates 1 to 7 1,954.80; P1 all 1,973.40; P2 to P7 60.91; decoder scaling 38.90; P8 gate 31 1,042.80 (contains the 38.90, other work 1,003.90). "61" does not include scaling | Scope stated: 61 for P2 to P7, 100 (99.81) with the decoder scaling, the other 1,003.9 GPU-hours of P8 gate 31 listed by gate in Table 3 |

The other 17 items PASS: F1-SA-1, 3 to 8, 10, 12 to 14 and 16 to 19, and the claim-level F1-CL-4 (unfavourable results disclosed) and F1-CL-5. Item texts are in `items_followup1.md`; per-item notes in `returned/verdicts.csv`.

## Open items (not closed by this audit)

1. Last-block extraction: 149 responses differ between the first and the last fenced block; running the alternative programs (CPU verification, a few minutes) would bound the effect on the frontier pass@k. Not run.
2. The frontier dollar figures are estimates from derived prices; checking them against the Anthropic invoice is the expert's.
3. The Qwen training-token count (external) is cited from the Qwen technical report, which the auditor did not have.
4. The matched run's 1,500-token statement cut (5 problems) and the 512-token limit (9% of samples) are limits of the matched run; the frontier prompt has no cut.

## Numbers for Figure 9 after the audit

Figure 9c and 9d points that were graded PASS: Qwen-7B matched run pass@k (population and equal weights, 95% intervals), frontier pass@1 and pass@16 (Sonnet 5.5 0.695 and 0.783, Opus 5.5 0.701 and 0.792, population weights), per-hit GPU-seconds (7.18 against 0.811, ratio 8.9) and the comparable-budget coverage (0.153 and 0.225 for Qwen-7B at 2.21 and 8.85 GPU-seconds per problem against 0.066 for decoder A at 4.37). Qwen-1.5B and 32B exist only as table measurements (other sampler, 1,861 problems) and are labelled so.

## Addendum, 1 December 2026: open item 1 closed (sensitivity to the extraction rule)

`scripts/gate31/frontier_lastblock.py` builds the generation files with the last fenced block (same regular expression, last match) and compares them with the first-block files the audit graded. Verified on ALPS with the verifier of the matched run: jobs 4082531 (Sonnet 5.5) and 4082532 (Opus 5.5), 3 min 29 s and 3 min 30 s, 0.47 GPU-hours billed. Outputs `results/gate31/frontier_lastblock/` (`comparison.json`, `comparison_passk.json`, verdicts). The first-block reference reproduces the committed generation files for 7,360 of 7,360 responses of each model, and the differing programs are 106 (Sonnet) and 43 (Opus), as the audit found.

| | Sonnet 5.5 | Opus 5.5 |
|---|---|---|
| programs that differ between first and last block | 106 | 43 |
| of these, class after the last block: 3 (passes every test) | 80 (20 from class 0, 60 from class 1) | 30 (16 from 0, 13 from 1, 1 from 2; 1 stays 3) |
| hits of 7,360, first block / last block | 5,619 / 5,699 | 5,606 / 5,636 |
| problems with a hit, first / last | 385 / 386 | 387 / 387 |
| unchanged programs with the same class | 7,254 of 7,254 | 7,315 of 7,317 (2 changed class on re-execution) |
| pass@1, population weights (95% interval), first / last | 0.6946 (0.6598 to 0.7318) / 0.7069 (0.6702 to 0.7443) | 0.7006 (0.6641 to 0.7397) / 0.7057 (0.6678 to 0.7446) |
| pass@16, first / last | 0.7830 / 0.7855 | 0.7915 / 0.7915 |

The last block is better for 80 of 106 and 30 of 43 differing programs (the model often adds a corrected or cleaner version after the first snippet); the changes in pass@1 (+0.012 and +0.005) and pass@16 (+0.003 and 0.000) lie well inside the intervals. The audited first-block rule stays the rule of Figure 9 and of `LLM_COMPARISON.md`; the last-block values go into the caption and the source data as a sensitivity, and the extraction rule is stated in the caption. The two Opus programs that changed class without a change of text are a re-execution effect (time limits near the boundary); no Sonnet program did.
