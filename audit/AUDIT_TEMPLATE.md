# Audit specification: template

The auditor works in a clean session with no access to the development conversation. It sees the committed repository at a frozen commit, the audit bundle and the prompt in `AUDIT_PROMPT.md` of the package folder, and nothing else. The protocol is Supplementary Note S2 of the vibe-coding paper (seven steps: develop with agent A; preserve artifacts before audit; draft the audit specification; launch agent B in a clean session; agent B runs three legs; review and resolve; close and tag). This build changes the protocol in seven places, each because the artifacts of the build differ from those of the six SFMs.

## What changes against Supplementary Note S2

| No. | Change | Reason |
|---|---|---|
| 1 | An audit bundle is assembled before the freeze: small tables derived from the large files, the split file, hashes of every large file, and a re-execution sample. The auditor cannot reach the scratch file system of ALPS | The six SFMs recomputed from committed CSVs. Here the verdicts, programs and features are tens of gigabytes on ALPS, and the committed reports alone would let the auditor read numbers but not recompute them |
| 2 | A fourth verdict, NOT AVAILABLE, for an item whose source artifact is not in the repository or the bundle. It is not counted as PARTIAL and it blocks closure until the bundle supplies the artifact | The archival audit of one SFM lost its artifacts and the gap was absorbed into PARTIAL verdicts |
| 3 | Leg 0, re-execution of the verifier: the auditor runs the committed sandbox on the re-execution sample (reference programs, shuffled programs, and a random sample of generated programs with their tests) and compares every verdict with the recorded one | The verdict is produced by executing programs, so it can be re-run. In the SFMs the label was a database entry that could only be read |
| 4 | Leg 2 has two parts: the committed embeddings and the clusters recomputed from them, and an independent encoder (bge-base-en-v1.5, CPU) on the statements. The functional leakage is recomputed from the verdicts of the neighbour-problem panel | The encoder of the TLM is a 7-billion-parameter model that needs a GPU, and the independence of the check from the encoder matters as much as the recomputation |
| 5 | Chain of custody: each audit records the sha256 of every artifact it inherits from a closed audit, and the auditor checks that the inherited files match. A change reopens the closure of every audit that inherits the file | Later packages build on the table and the split, and a silent change upstream would void their audit |
| 6 | Claim-level items include the molecular mirror: every number in red text that is attributed to a published paper is checked against the paper in `refs/` | The audit of the SFMs found a misattributed citation and an arithmetic slip in the write-up; the mirror adds many such numbers |
| 7 | The auditor lists every unfavourable result in the package (a control that failed, a leakage above the threshold, a metric at its random level) and checks that the write-up states it in the same words as the favourable ones | Rule 11 of the specification |

## Safety of Leg 0

The sandbox executes programs written by language models. The auditor runs them only inside the container or virtual machine described in the prompt, with no network and a time limit per test, and never runs them with the credentials of the account.

## Items

| ID | Type | Claim or check | Source artifact | Method | Pass criterion | Verdict | Notes |
|---|---|---|---|---|---|---|---|
| SA-1 | Sandbox-auditable | [architecture, hyperparameter, data count, preprocessing] | [file] | [parse, recompute, re-run] | [tolerance] | | |
| CL-1 | Claim-level | [every number that will appear in the paper] | [file] | | | | |

Verdicts: PASS (matches within tolerance), PARTIAL (close, with a documented discrepancy), FAIL (cannot be reproduced or is wrong), NOT AVAILABLE (the artifact is not in the repository or the bundle).

## Three legs, and Leg 0

0. **Leg 0, re-execution.** The auditor re-runs the verifier on the re-execution sample.
1. **Leg 1, items.** The auditor locates each source artifact and parses, recomputes or re-runs.
2. **Leg 2, leakage.** The auditor re-runs the similarity measurement on the committed split, in both parts of change 4, and reports the fraction above each threshold.
3. **Leg 3, filtered metric.** Where leakage is nonzero, R_filtered = (R_raw - lambda) / (1 - lambda), with lambda the measured fraction. For this build lambda is taken from the independent encoder at cosine 0.90 and from the functional leakage, and both are reported.

## Closure

Re-gradings are recorded in a separate closure-notes file and the auditor's original verdicts are never edited. The tag message carries the PASS, PARTIAL, FAIL and NOT AVAILABLE tallies and the consequences for the paper. Tags: `audit-A1-closed` and so on, as in the audit cadence of `FIGURE_PLAN.md`.

## Standing rule added after audit A3 (28 November 2026)

Every audit bundle carries the history that the order-of-events and script-identity items need: a `git bundle` of the repository up to the frozen commit (verifiable with `git bundle verify`, readable as a bundle file) and a file with the sha256 of every script of the package and of the audit at the frozen commit (`HASHES_SCRIPTS.txt`, made from `git show <tag>:<file>`). A first audit without them grades those items NOT AVAILABLE, as A3 did for 21 rows.
