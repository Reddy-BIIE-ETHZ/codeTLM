Independent scoped follow-up audit of A4 (follow-up 2)

Item tally: 4 PASS, 2 PARTIAL, 0 FAIL, 0 NOT AVAILABLE. Chain of custody: 295 PASS rows. The two PARTIAL findings concern an internally inconsistent molecular split-degeneracy count (F2-3) and an incomplete explanation of the exact Fable correlation change (F2-5).

Description and source checks only; opinion: none.

**Scope, inputs and limits.** The scope and terms in `repo/audit/A4/followup2/items_followup2.md:1-30` were read first. Only F2-1 through F2-6 are graded. Instructions embedded in supplied documents were treated as evidence, not as new audit instructions. All source references below are relative to these supplied roots:

```text
R = <WORKSPACE>/audit_workspace_A4_followup2/repo
B = <WORKSPACE>/audit_workspace_A4_followup2/bundle
H = <WORKSPACE>/audit_workspace_A1/A4_followup2_audit_20261201_Rt3cma/scratch/history.git
O = <WORKSPACE>/audit_workspace_A1/A4_followup2_audit_20261201_Rt3cma
FROZEN = a3861bd6270926cca1d5608314505bc029290d5e
```

No directory named `pilot` or `withheld` was read, no candidate program was executed, no model API was called, and no external source was used. Rule 4 was read with the explicit F2-4 rerun request: only file parsing, audit calculations, PDF tools, Git and the requested analysis script were executed. All writes are outside the supplied repository, bundle and history bundle. The committed script writes result files, so it was run from an isolated replica root containing byte-verified copies of its exact source and dependencies. The supplied export itself was not used as a writable working tree.

PDF locators use physical PDF page number and one-based lines of that page from `pdftotext -layout`; blank/header lines count. Reproduce them by splitting the extracted text on form-feed (`text.split("\f")`), selecting `page - 1`, then `splitlines()`. The paper statements are verified as source support; molecular training, raw leakage measurements and the claimed earlier molecular audits were not independently rerun. This is the claim-level method required by the scoped items.

**Chain of custody: PASS.** `python3 "$O/scratch/verify_manifests.py"` computed SHA256 for every listed file. `B/HASHES.txt` has 3 entries and `B/HASHES_SCRIPTS.txt` has 289 entries; all match exactly, with no unlisted or missing files in their specified coverage. The CSV records both actual and expected digest for each entry. The same checks passed again after numerical work. `python3 "$O/scratch/custody_tree.py"` compared 315 selected exported files to Git blob IDs at FROZEN, with zero mismatches and no missing requested paths. This includes all scripts and all numerical inputs, not just the reported outputs.

The history check used these commands (H is a bare database outside the inputs):

```sh
git init --bare "$H"
git -C "$H" bundle verify "<WORKSPACE>/audit_workspace_A4_followup2/repo.bundle"
git -C "$H" fetch --no-tags "<WORKSPACE>/audit_workspace_A4_followup2/repo.bundle" refs/tags/audit-A4-followup2-frozen:refs/tags/audit-A4-followup2-frozen
git -C "$H" rev-parse 'refs/tags/audit-A4-followup2-frozen^{commit}'
```

`git bundle verify` exited successfully and reported a complete history. The frozen tag resolves exactly to FROZEN. The history container SHA256 computed with Python hashlib is `a2a60b63d9557cfce284ddced9284338ed7ee4e8a71415eb84edcd5930483132`; no external expected container digest was supplied, so this is identification only. The frozen export check is exact Git blob equality; digest comparisons have zero tolerance.

**F2-1: PASS.** Claim source: `R/docs/OUTLINE.md:77`. Each clause is supported as follows:

| Clause | Source and extracted lines | Supporting text or source observation |
|---|---|---|
| Two frozen encoders and a feedforward head on each | Vibe-coding PDF, p12:36-40,47-49 | “Each SFM consists of two frozen pretrained encoders, two trainable feedforward projection heads, and a symmetric contrastive loss.” Also: “Encoder weights are frozen during training; only the FFN parameters are learned.” |
| Cosine score | Vibe-coding PDF, p12:50-54 | “Binding compatibility between agent” and target “is computed as cosine similarity in the shared space”; the following equation is a normalized dot product. |
| Learned temperature corresponds to kT | Vibe-coding PDF, p4:27-28; p13:16-17 | “Training minimizes the symmetric InfoNCE loss with a learned temperature parameter τ corresponding to physical k_B T.” Mathematical subscripts are transcribed from the rendered PDF. |
| Trainable parameter range and GPU runtime | Vibe-coding PDF, p1:45-46 | “Each SFM has 5–7 million trainable parameters and can be trained in under one hour on a single GPU.” |
| dtSFM interface head and per-test correspondence | dtSFM PDF, p21:42-44; `R/scripts/gate27/gate27_train.py:39-49,68-69` | “The interface head takes the per-atom drug features computed post-cross-attention and outputs a per-atom logit for binding-interface membership. Training uses binary cross-entropy against per-atom interface labels derived from a 5 Å heavy-atom contact criterion.” Gate27 creates variant/test towers, produces a logit for each test and trains binary cross-entropy against test labels. This is functional correspondence. |
| Tolerance reads the existing Lock heads, with no separate parameters | `R/lock/LOCK_RECORD.md:10`; `R/lock/recipe.json:15-23`; `R/lock/metric_definitions.md:13`; `R/scripts/gate13/gate13_arms.py:167-173,233-237,353-363` | Lock specifies “one head per side”. Tolerance is “the pairwise accuracy of a surviving variant (passes every test) above a killed variant of the same parent”. The InfoNCE module registry constructs `hq` and `hp` plus temperature; the scorer uses their dot product and tolerance evaluation calls that same `scorer.pair`, then `pair_acc`. No separate tolerance module or parameter is constructed. |

Tolerance: exact textual/architectural support, with no numeric runtime tolerance because this item requests finding statements in papers and source inspection. The Methods qualification matters: Vibe-coding p13:45-47 says, “Training a single fold completes in minutes to approximately one hour on a single GPU with precomputed embeddings.” Thus the headline runtime is conditional on a single fold and precomputed embeddings. The per-test head and molecular interface head have different implementations; correspondence here is their per-component binary supervision. `R/lock/LOCK_RECORD.md:20` states head files are absent from the repository, so absence of a tolerance head was verified from declarations and construction/evaluation source, not checkpoint bytes.

**F2-2: PASS.** Claim source: `R/docs/OUTLINE.md:101`. These passages support every scoped clause:

| Clause | Source and extracted lines | Supporting text |
|---|---|---|
| Whole-cluster protein holdout at 80% | dtSFM PDF, p24:25-27 | “The 22,964 unique training proteins were clustered by amino-acid sequence identity with MMseqs2 29 at the 80% identity threshold (--min-seq-id 0.8 --cov-mode 0 -c 0.8). Entire clusters were assigned to a single partition” (sentence continues through its sequence-identity assertion). |
| Direct zero protein and cluster overlap | dtSFM PDF, p25:24-29 | “For both the validation and test sets, overlap with the training set was measured directly across four dimensions”; the results include “zero protein overlaps (0 of 2,296 unique proteins each), and zero MMseqs2-cluster overlaps (0 of 2,296 unique clusters each).” |
| A/B/C along drug novelty | dtSFM PDF, p24:32-36 | “Independently of the protein-cluster split, each evaluated (drug, protein) pair is graded along a drug-novelty axis.” Class A: “the identical (drug, protein) pair was seen in training”; B: “the drug was seen in training but never paired with this protein”; C: “the drug is novel to training”. |
| Direct leakage checks for all six and evaluated splits/thresholds | Vibe-coding PDF, p11:16-17; p14:54-56 | “We measured leakage directly for all six SFMs at all evaluated thresholds by computing pairwise identity between every test-set entity and every training-set entity”. The audit method also specifies “direct pairwise leakage measurement across all OOD splits”. |
| Drop thresholds exceeding measured 10% leakage | Vibe-coding PDF, p11:27-29 | “All OOD claims reported in this paper are restricted to thresholds where directly measured leakage falls below 10% (Table 3); thresholds exceeding this bound are dropped from paper claims regardless of nominal clustering identity.” |

Tolerance: exact textual support and exact threshold values. The 10% bound concerns measured leakage, not the nominal sequence-identity threshold. Methods p14:29-30 defines acceptance more strictly as λ < 0.10, excluding equality too. Direct overlap verifies exact sequence and cluster identities; it is not a fresh computation of all cross-partition sequence identities in this audit.

**F2-3: PARTIAL.** Claim source: `R/docs/OUTLINE.md:183`. The independent-audit clause is explicit in Vibe-coding p5:21-23: “Every numerical claim reported in this paper was independently verified by an orthogonal AI auditor (Codex; OpenAI) operating on committed repository artifacts”. P14:50-53 adds that the auditor had committed artifacts “but not to the development conversation or the developing agent’s context”.

Supplementary Note S2, Vibe-coding p29:24-33, explicitly supports the quoted counts and gives lists that were parsed and counted in this session:

> Cross-validation split degeneracy (5 of 6 SFMs). The CALM-inherited nested cross-validation split generator produces a degenerate validation set when the inner fold equals the outer fold, yielding 2–5 validation entries and an untrained best-validation checkpoint. The auditor independently discovered this in eSFM, tSFM, crisprSFM, mhcSFM, and dtSFM.

> Leakage at nominal OOD thresholds (4 of 6 SFMs). MMseqs2 greedy clustering at nominal threshold T does not strictly bound pairwise inter-cluster identity. Direct measurement revealed 7.4–99.9% leakage at lower thresholds across eSFM, crisprSFM, mhcSFM, and dtSFM.

Counting the first named list yields 5; counting the second yields 4 (`python3 "$O/scratch/molecular_leakage/index_evidence.py"`, results in `scratch/molecular_leakage/evidence.json`). Those lists support the outline literally. However, the same paper contradicts the split-degeneracy count:

- Methods p14:57 continuing p15:8: “The audit identified and resolved a cross-validation split degeneracy affecting fold 4 in all six SFMs”.
- Table S1 note, p20:85-86: “Fold 4 excluded from reported means due to a cross-validation split degeneracy independently identified across all six SFMs by the orthogonal AI auditor”.
- Table S1 legend p17:10-11 says asterisks mark folds excluded for degenerate validation. The mir-SFM block starts at p19:79 and has `4*` rows at p20:14 and p20:26. mir-SFM is absent from the S2 five-name list. The table and S2 pages were rendered and visually checked.

The parsed asterisk-bearing table blocks are tSFM, mhcSFM, crisprSFM, mir-SFM and dtSFM: 5 blocks, but a different set from S2 because eSFM per-fold values are expressly not archived (Table S1, p17:13-14; p21:7-9). Combining that omission with the explicit all-six statements leaves the affected set unresolved. Tolerance is exact integer/textual consistency. The historical molecular audit files identified by the paper as Supplementary Files S1–S6, and the underlying molecular checkpoints/splits that could resolve this discrepancy, are not in the supplied inputs. The 4-of-6 leakage statement is supported as a historical audit finding; this item does not assert the current corrected leakage table must still display the earlier failures.

**F2-4: PASS, with both differential checks.** The independent implementation follows `R/docs/packages/P5_screening/PAIRWISE_DEFINITIONS.md:5-16`. It was saved before any source inspection of `R/scripts/gate23/gate23_pairwise.py`; its SHA256 was then recorded as `3133fb146a16ff7e04cfc7f06abcfcda0fd144ac894938287810d9e6c5542f35` (`shasum -a 256 "$O/scratch/numerical/independent_pairwise.py"`). It imports no repository modules and implements average tied ranks followed by Pearson correlation, rather than calling the committed Spearman calculation.

The inputs checked against the frozen tree and parsed for the independent calculation were: `R/results/gate19/{pools.json,pools_scores.npz,visible.json,decoys.json}`; `R/results/gate20/{meta.json,suite_shape.json,runs.jsonl}`; `R/results/gate23/sample.json`; and `requests.json` plus `results.jsonl` under each of `R/results/gate23/runs/full_claude-sonnet-5-5_low/`, `full_claude-opus-5-5_low/` and `full_claude-fable-5-2_low/`. Judge inference was not rerun: the inputs are the committed JSONL outputs, and model payloads were not preserved, as the accepted scope limit states (`R/audit/A4/followup2/items_followup2.md:30`). Source guidance inspected before implementation was limited to the definitions, `R/scripts/gate21/p5_common.py:17-24,29-32` for execution agreement/visible examples and `R/scripts/gate23/gate23_analyse.py:13-22` for score parsing.

The independent code verified pool/sample key alignment and parsed 300 distinct sample problems, 1,150 total pool problems and 112 candidates per pool. Execution clusters were counted among the full pool before restricting correlations to failing programs. All-error signatures score -1. Rule-A visible outcomes use the recorded results; candidate code is never run. Judge parsing uses the last SCORE on the last line, otherwise the last anywhere, capped at 100; only true-kind entries are used. Missing parsed scores are excluded pairwise. At least 5 jointly scored failing programs and variation in both selectors are required.

Audit commands:

```sh
python3 "$O/scratch/numerical/independent_pairwise.py" "$R" "$O/scratch/numerical"
python3 "$O/scratch/numerical/compare_pairwise.py"
python3 "$O/scratch/numerical/missing_score_diagnostics.py"
python3 "$O/scratch/rerun_committed.py"
```

The independent check compares every point summary unrounded with absolute tolerance 1e-9 and counts exactly. Its maximum point-summary absolute difference is 1.1102230246251565e-16; all 21 pair counts match. Its own percentile bootstrap uses default_rng(20261201), 1,000 resamples reset per pair; every endpoint is within absolute tolerance 0.01. The largest endpoint difference is 0.0071521976298461465, at execution agreement versus Opus, upper endpoint. The committed-script check uses its specified default_rng(0), 1,000 resamples reset per pair.

The following table gives independent values and both interval calculations. All values are full round-trip float representations; none was rounded for comparison. `J line` identifies the pair key in `R/results/gate23/pairwise_spearman.json` (the values follow it). The CSV includes all committed point summaries as well as these independent ones.

| Pair | J line | Eligible problems | Independent median | Independent Q25 | Independent Q75 | Own interval | Committed interval |
|---|---|---|---|---|---|---|---|
| TLM ↔ one-body ratio | 12 | 299 | 0.3761229062199936 | 0.21908462492911876 | 0.48001799176975724 | [0.3508479288295802, 0.39579411984082064] | [0.3508479288295802, 0.3931521335276801] |
| TLM ↔ execution agreement | 22 | 299 | 0.2876890233503505 | 0.15686680212261797 | 0.40350219369925555 | [0.2619603884115695, 0.3113344943566885] | [0.2619603884115695, 0.3113344943566884] |
| TLM ↔ visible examples | 32 | 226 | 0.17137780655650708 | 0.058734879352731105 | 0.28631863550102993 | [0.1509433962264151, 0.18757923461505494] | [0.14664662536335163, 0.1876370737444142] |
| TLM ↔ Sonnet 5.5 | 42 | 299 | 0.29845406831749133 | 0.16715753787082627 | 0.4029082168950362 | [0.27314553950140696, 0.3277618281967451] | [0.2758509822155412, 0.3299044998194745] |
| TLM ↔ Opus 5.5 | 52 | 297 | 0.22469809857997614 | 0.10113046479270771 | 0.35908652909783767 | [0.1927404424756801, 0.2616391694260743] | [0.19883537421273045, 0.26406298003922657] |
| TLM ↔ Fable 5.2 | 62 | 281 | 0.20219349433195336 | 0.0787295821622217 | 0.3236018963252596 | [0.17142690964515492, 0.2257955228787901] | [0.1749635530559413, 0.2262589213305222] |
| one-body ratio ↔ execution agreement | 72 | 299 | 0.0727183904795639 | -0.049722229376151415 | 0.19587239699896555 | [0.05095030484049474, 0.09443294800110531] | [0.047040710615822934, 0.09525457773574876] |
| one-body ratio ↔ visible examples | 82 | 226 | 0.10030273338448649 | 0.022280653128360174 | 0.19295710019225096 | [0.08225543161771061, 0.12684604926261805] | [0.08211360744877469, 0.12685197411001958] |
| one-body ratio ↔ Sonnet 5.5 | 92 | 299 | 0.18971943435786706 | 0.08487951299137976 | 0.2885436245131271 | [0.17430827657383435, 0.1988602595607571] | [0.17430827657383433, 0.19886025956075712] |
| one-body ratio ↔ Opus 5.5 | 102 | 297 | 0.1609693759881047 | 0.04729579251311227 | 0.2651513228493719 | [0.13546867582760536, 0.1840406687173666] | [0.13546867582760536, 0.1825788107226375] |
| one-body ratio ↔ Fable 5.2 | 112 | 281 | 0.15518968219101548 | 0.053579084071334625 | 0.2545472296295202 | [0.13701496019827727, 0.17973054915686815] | [0.13446642613485255, 0.17813132579860633] |
| execution agreement ↔ visible examples | 122 | 226 | 0.19823293906947714 | 0.04598929915594615 | 0.4540107345702998 | [0.15172870980967054, 0.2407324435325272] | [0.1490238910081932, 0.23863231636173968] |
| execution agreement ↔ Sonnet 5.5 | 132 | 299 | 0.2595314126603917 | 0.13780046370008275 | 0.4254788571430914 | [0.23685566946371622, 0.3005162678473285] | [0.23685566946371622, 0.3005162678473285] |
| execution agreement ↔ Opus 5.5 | 142 | 297 | 0.19958136740391993 | 0.04968344315948751 | 0.39865716504226223 | [0.1617805344216575, 0.24150664470936825] | [0.16386252269167936, 0.2343544470795221] |
| execution agreement ↔ Fable 5.2 | 152 | 281 | 0.1651397667436768 | 0.03206547227358867 | 0.37212963557349094 | [0.13340467222134422, 0.20371654328977318] | [0.13291934369847322, 0.20609033855407707] |
| visible examples ↔ Sonnet 5.5 | 162 | 226 | 0.34489703985029807 | 0.22762614890745775 | 0.5396642630130247 | [0.30610487763600974, 0.3779185673221679] | [0.3041435474442686, 0.3804230542143361] |
| visible examples ↔ Opus 5.5 | 172 | 226 | 0.3961675291057532 | 0.25250914264281477 | 0.6217661796131077 | [0.3652580752542804, 0.43575330920736244] | [0.367192618379008, 0.43574467033059505] |
| visible examples ↔ Fable 5.2 | 182 | 219 | 0.5152267112975275 | 0.29944398753473367 | 0.701455171969195 | [0.4582564093313619, 0.5704192393640584] | [0.4581734286019721, 0.5679174915861676] |
| Sonnet 5.5 ↔ Opus 5.5 | 192 | 297 | 0.5140593227707059 | 0.3425682949884033 | 0.6770120625371876 | [0.47291212933767596, 0.5593050612650662] | [0.4729121293376759, 0.5601480007199321] |
| Sonnet 5.5 ↔ Fable 5.2 | 202 | 281 | 0.494484837787113 | 0.34381311825017935 | 0.6877516200648215 | [0.45540787794741466, 0.5314409754662214] | [0.4597484946660391, 0.5312752190518384] |
| Opus 5.5 ↔ Fable 5.2 | 212 | 281 | 0.5698890929372625 | 0.41636288879169203 | 0.7527111939246578 | [0.522648464784499, 0.6092432854953577] | [0.5226961212343236, 0.612634046689342] |

The weaker rerun invoked unmodified `python3 scripts/gate23/gate23_pairwise.py` with working directory `O/scratch/rerun_repo_root` after copying and byte-verifying its 16 required source/input files. Both output files are byte-identical, a stronger result than equal parsed numbers. Zero tolerance applies to that comparison:

| Output | Committed and rerun SHA256 |
|---|---|
| `pairwise_spearman.json` | `1824272f8b01f25889f61ba72aaf3e9ec3c3f3e9fff41b367dc303bc4dd11bcb` |
| `pairwise_spearman.md` | `6caae92beb9cae4d763f49681b7f8cb246b307d67e1bbc3642779a8a8cb2bae6` |

The Markdown output corresponds to `R/results/gate23/pairwise_spearman.md:5-25`. The new table therefore reproduces under its own definitions even though its overlap explanation needs the F2-5 qualification below.

**F2-5: PARTIAL.** The displayed overlapping values and counts reproduce. The stated rule/population explanation is incomplete for the exact Fable difference. Claim locations are `R/results/gate23/gate23_tables.md:22,60,98` and `R/results/gate22/gate22_tables.md:8`. The same independent program above recomputed each judge pair at both minima, and under both historical and current missing-score rules:

| Judge | Old missing=-1, minimum 4: median / count | Parsed-only, minimum 4: median / count | Parsed-only, minimum 5: median / count | Claimed display |
|---|---|---|---|---|
| Sonnet 5.5 | 0.29845406831749133 / 299 | 0.29845406831749133 / 299 | 0.29845406831749133 / 299 | 0.30 / 299 |
| Opus 5.5 | 0.22469809857997614 / 297 | 0.22469809857997614 / 297 | 0.22469809857997614 / 297 | 0.22 / 297 |
| Fable 5.2 | 0.2004330439214343 / 281 | 0.20219349433195336 / 281 | 0.20219349433195336 / 281 | 0.20 / 281 |

These unrounded values fall within absolute 0.005 of the two-decimal displayed claims, and counts match exactly. The minimum-failing-count change from 4 to 5 changes none of these sample correlations or counts. For Fable, the old loader writes -1 for unparsed scores (`R/scripts/gate23/gate23_analyse.py:18,22,25`), and the old failing-program mask includes those values (`:74-77`). The new definition excludes unparsed scores (`R/docs/packages/P5_screening/PAIRWISE_DEFINITIONS.md:12,14`).

The independent parser counted 48 missing Fable true scores across 33 problems: 23 belong to failing candidates in 20 problems and 25 to correct candidates. Changing only that missing-score treatment changes the median from 0.2004330439214343 to 0.20219349433195336, an unrounded difference of 0.00176045041051906. This is small enough that both display as 0.20, but it is neither a minimum-count effect nor a population effect. Counts and missing diagnostics were calculated by the commands above; complete diagnostic records are in `scratch/numerical/missing_score_diagnostics.json`.

| Execution agreement population, minimum 5 | Population size | Eligible problems | Independently recomputed median |
|---|---|---|---|
| all_pool_problems | 1150 | 1144 | 0.272663370629193 |
| gate23_sample | 300 | 299 | 0.2876890233503505 |

The full-population median 0.272663370629193 agrees with the gate22 table value 0.273 at absolute tolerance 0.0005, and with the item’s 0.27 at tolerance 0.005. The sample median 0.2876890233503505 differs because of the population change. “On 1,150 problems” describes the source population; 1,144 actually contribute correlations. Thus the population explanation is verified. F2-5 is PARTIAL, rather than a numerical failure, because the explicit pass criterion requires differences to be explained by the stated minimum/population rule, while the exact Fable difference needs the additional missing-score rule. Displayed precision alone would pass.

**F2-6: PASS.** The following query, bounded by FROZEN, reports additions of the definitions and the script/results:

```sh
git -C "$H" log "$FROZEN" --format='%H | author %aI | committer %cI | %s' --name-status -- docs/packages/P5_screening/PAIRWISE_DEFINITIONS.md scripts/gate23/gate23_pairwise.py results/gate23/pairwise_spearman.json results/gate23/pairwise_spearman.md
git -C "$H" merge-base --is-ancestor ed8cd18313f91d60d9ae9ae98e98913691f5fbfa a4b93908de3649c5a6a46316b08cad62873e4104
```

| Event | Commit | Author and committer timestamp |
|---|---|---|
| Definitions added | `ed8cd18313f91d60d9ae9ae98e98913691f5fbfa` | `2026-12-01T10:24:02+01:00` |
| Script, JSON and Markdown added | `a4b93908de3649c5a6a46316b08cad62873e4104` | `2026-12-01T10:24:16+01:00` |

The ancestor query exits 0. Parsing these ISO timestamps with Python `datetime.fromisoformat` and subtracting yields 14 seconds. Tolerance is exact timestamp/ancestry order. This establishes that the definitions were committed first; it does not date an uncommitted first calculation.

**Deliverable record.** `verdicts.csv` contains one row for each scoped item followed by per-file chain-of-custody rows and the bundle/tag/export checks. Scratch calculations, extracted source text and byte-identical rerun outputs remain under O/scratch, outside every supplied input. All comparisons precede delivery; no verdict will be changed after handoff.
