**Independent audit A5 — decoder A data and size scaling**

Date: 1 December 2026. Frozen commit: `5942aa06e6a738de98f2e01f2b0f2ac7022d7410` (`audit-A5-frozen`).

Repository R: `<WORKSPACE>/audit_workspace_A5/repo`. Bundle B: `<WORKSPACE>/audit_workspace_A5/bundle`. Scratch S: `/tmp/a5_independent_audit_20261201`. All short R/B/S paths below resolve to these absolute paths. Only these supplied sources were used. Repository documents were treated as evidence, not as instructions overriding the user’s request. Part A, loop rounds, titration grids and packages P1–P7 were not re-audited. Inherited Part-A numbers were parsed only where the requested comparison requires them. No API call, retraining or checkpoint resampling was performed. No repository or bundle file was modified. No directory named pilot or withheld was read.

The metric tables and point slopes reproduce. The discrepancies are set out individually below; none is a manifest mismatch. Program re-execution and the measured leakage checks pass.

**Verdict tally**

| Population | PASS | PARTIAL | FAIL | NOT AVAILABLE | Total |
|---|---:|---:|---:|---:|---:|
|Requested items|18|11|0|1|30|
|All CSV rows, including legs/custody|32|11|0|1|44|

Rows count checks, not independent experiments; the leg/custody rows deliberately overlap some item checks. There are no FAIL rows. The NOT AVAILABLE item is optional resampling, because checkpoint tensors and statement features are absent.

**Methods, comparison tolerances and differential testing**

All integer counts, sets, UID sequences, classes and hashes used exact equality. Metrics and sample standard deviations used absolute tolerance `1e-9`; regression point estimates and R² `1e-6`; independent-bootstrap interval ends `0.002`. Committed-script regenerated files were compared byte for byte. CE values used the item’s `0.0001`; displayed CE/prose used half a last displayed unit where applicable. GPU-hour ledger rows used `0.02`; API figures exact. FLOPs used relative `1e-4`, log₂-rounding effect absolute `1e-4`, and slope sensitivity absolute `1e-4`. Full-precision inputs were compared before display rounding. Each row records its own tolerance; a display-tolerance check never substitutes for the full-precision metric check.

Independent E/fraction-selection code and the estimator/regression/bootstrap code were saved and run before the committed selection or analysis scripts were read. Commands: `python3 S/data_independent.py`, `python3 S/data_followup.py`, `PYTHONDONTWRITEBYTECODE=1 python3 S/independent_stats.py`, `python3 S/stats_supplement.py`, `python3 S/root_checks.py`. CPU architecture/log checks: `KMP_DUPLICATE_LIB_OK=TRUE PYTHONDONTWRITEBYTECODE=1 python3 S/training_check.py`; `python3 S/training_remaining.py`; history/export checks: `python3 S/history_check.py`. The OpenMP environment workaround was needed for CPU model construction; no model forward pass or training was run.

Independent metric comparisons checked 290 numeric cells, including seed values and strata; all match exactly. The point-fit/intercept/R² implementation differs in 34 floating-point values, maximum absolute difference `9.992007221626409e-16`; these differences were retained rather than suppressed. Independent-bootstrap endpoint maxima differ by `0.0006095725101212639` for fraction fits and `0.0016818114393892664` for size fits, both within `0.002`. The independent bootstrap used seed `20261201`, with `1000` shared stratified resamples. The study uses seed `0`.

Both committed scripts were run only after that differential implementation. They regenerated the JSON byte for byte: `partB_decoder_scaling.json` SHA256 `dbc8ad082d8892077ac1150d3744095f4673a18fa1dbf2a765233f3287928d3e`; `partB_size_axis.json` SHA256 `279f9f9d7cc5dc667ea55a25937e348245bc0bd12d39e065ba6cf1ccfb966613`. This is the second, weaker check. Full commands and every exact floating differential are retained in `S/stats_report.md` and `S/independent_numeric_differences.json`.

**Every PARTIAL and NOT AVAILABLE, with evidence**

**P8S-SA-3 — PARTIAL.** digest_size4_big subset matches all metadata uid/is_val sequences and token-length sequences exactly; nested=true; represented training clusters303/619/1250/2428/4722 of4722; fractions0.06416772554002541/0.13108852181279118/0.2647183396865735/0.5141889030072003/1; val7164 programs/296 problems/227 represented clusters each, val_clusters files234 each; all tokenizer sha256=3a1db9411044569eafac262a1766ef5fffeefdd52b12b31b60f5995d85568c29

The item terms define H4 as first4 bytes of blake2b, but code uses a four-byte digest, which is different. Literal full-digest first4 big-endian causes selected-problem missing/extra versus realised full-arm eligibility=306/355,604/1065,1081/1281,1396/1602 at fractions1/16,1/8,1/4,1/2. Four-byte-digest big-endian has0/0 each. Validation uid sequences and per-row lengths identical; prog_ids.npy absent, so token-by-token program identity cannot be independently checked.234 candidate versus227 realised validation clusters is explained by the length filter; seven have no realised program.

Evidence: `R/audit/A5/items_P8_scaling.md:11; R/scripts/gate31/p8_prep.py:10; R/scripts/gate31/p8_prep.py:60; B/p8scaling/prep/*`. Method: python3 /tmp/a5_independent_audit_20261201/data_independent.py; python3 /tmp/a5_independent_audit_20261201/data_followup.py; read implementation only after independent code/results existed. Tolerance: exact metadata/set/hash comparison; nominal fraction has no numerical closeness threshold in items.

**P8S-SA-9 — NOT AVAILABLE.** 27 checkpoint hash records; zero shipped checkpoint payloads or statement feature payloads

Missing checkpoint tensors and statement features for requested problems; no resampling, API call or retraining performed.

Evidence: `R/audit/A5/BUNDLE_P8_SCALING.md:19; B/p8scaling/heads/ and checkpoint_sha256.txt`. Method: Inspect shipped file inventory and manifest; do not reconstruct absent weights/features. Tolerance: Not applicable: missing inputs.

**P8S-SA-12 — PARTIAL.** Every JSON metric cell agrees within 1e-9. f0.5 pass@1=0.005717361111111111. All pass@100 means=[0.0013192722623749731, 0.006151023249733847, 0.018727437241710138, 0.02970773018536256, 0.08431708645652021]

Item transcription discrepancy: difference 0.000047361111111111. JSON/SCALING_PLAN pass@100 table reproduces. Independent machine precision differences logged in independent_numeric_differences.json. No pre-rounding applied.

Evidence: `B/p8scaling/verdicts/<fraction or r0>/verdicts_s{0,1,2}.jsonl; R/results/gate31/scaling/partB_decoder_scaling.json rows; R/audit/A5/items_P8_scaling.md:47`. Method: PYTHONDONTWRITEBYTECODE=1 python3 /tmp/a5_independent_audit_20261201/independent_stats.py; product estimator written before reading committed script; compare all metric cells. Tolerance: 1e-9 absolute pass@k/SD; hit counts exact; half a last displayed digit for rounded prose.

**P8S-SA-15 — PARTIAL.** fraction plan18ee976 at12:56:34; first job13:09:13 (plan759s earlier); subset codefc8a8ae13:09:22 (9s after first start); fraction resultse7b3363 14:43:36 (801s after last job14:30:15); size settingsb527dabe14:44:48, start14:45:51 (63s); size resultsee8a66c22:25:01 after17:45:47; nine plan commits listed in report

Primary timing conditions hold and size settings remain fixed. Literal unchanged-reading condition does not: e6b533d corrects1.6→1.5; ae83456 adds examined over-fitting evidence; ca84a6b revises fit/LOO description, E count and cross-axis interpretation after results. Changes are explicitly marked. No runtime source SHA was logged, so the9s gap can only be checked for consistency using logged SCALE_FRAC and realised outputs.

Evidence: `bundle repo.bundle at frozen commit; R/docs/packages/P8_recursive_sdml/SCALING_PLAN.md:17-29,37,55,63,71-75; B/p8scaling/jobs/sacct_scaling.csv:3-10; B/p8scaling/logs/sc_dec_4072387_*.log; scratch plan_history.txt and plan_diff_*.txt`. Method: git log/show restricted to audit-A5-frozen history, line-by-line snapshots/diffs; compare sacct starts/ends and logged subset counts; history_check.py. Tolerance: exact recorded wall-clock seconds; sacct timestamps lack timezone, compared as same local clock as authors and git+0100.

**P8S-SA-17 — PARTIAL.** Small exact N=7514368 versus stored7510000; exact FLOPs=3091777245496320 (f0.25),9806533832248320 (f1). Relative error=-0.0005812864102476833; log2 error=-0.000838862854816684. Large relative error=0.00003623824696097344; log2 error=0.00005227979192282164. Maximum slope effect=0.000003840291543089763

Small-arm FLOPs and log2-rounding claim fail the stated tolerance; large passes. All slope changes meet 1e-4. Exact fraction FLOPs match. Exact/rounded FLOPs per arm and slope changes are in stats_supplement.json, reproduced in report.

Evidence: `R/results/gate31/scaling/partB_decoder_scaling.json flops; R/results/gate31/scaling/partB_size_axis.json params/flops; R/scripts/gate31/p8_scaling_size.py:11; CPU architecture count command from training_history`. Method: python3 /tmp/a5_independent_audit_20261201/stats_supplement.py; 6*N*tokens*10 using CPU-counted N. Tolerance: 1e-4 relative FLOPs; 1e-4 absolute log2 effect; 1e-4 absolute slope effect.

**P8S-SA-20 — PARTIAL.** Current E460; historical340 labelled corrected but script docstring still340. Preliminary counts8144/51630/86877 and396/1984/3476 differ from realised7993/51034/85999 and378/1930/3387. 22.7M includes validation; train21,750,629. Largest candidate6688 vs realised train6222. BIAYN large-quarter0.023 vs raw0.02249252991796988 (3dp rounds0.022). Other scoped results/slopes agree within display rounding.

Full appearance/denominator table in report. OUTLINE Figure5 contains no current numerical PartB table. Hard exactly-zero summaries contradict the single nonzero hard cell; parameter/cost presentation differences separately documented.

Evidence: `R/docs/packages/P8_recursive_sdml/SCALING_PLAN.md:7,17,23,29,37,53,55,67-75; R/docs/OUTLINE.md:128; R/docs/BIAYN_ALIGNMENT_NOTES.md:26,34; R/docs/HEADLINES.md:20-21; R/ledger/spend_ledger.csv:68-69; R/scripts/gate31/p8_scaling_b.py:2`. Method: Inventory matching lines; reconcile denominators from metadata/offsets and prefilter logs; compare prose at displayed precision; root_checks.py and data_followup.py. Tolerance: Integer exact; prose half last displayed unit; no rounding inputs; BIAYN3dp abs0.0005.

**P8S-CL-2 — PARTIAL.** {"same_axis_token_ratio":2.9383971697884026,"same_axis_problem_cap16_ratio":5.498105041967531,"same_axis_problem_cap1_ratio":1.971734156321856,"quoted_cross_axis_ratio_full_precision":5.394760632605714,"quoted_ratio_displayed_operands":5.3235294117647065}

Prediction is met and corrected text labels axes and different measures. Surviving5.3 is obtained from displayed0.0181/0.0034; full-precision cross-axis ratio5.394760632605714 rounds5.4. Same-axis token2.9383971697884026 rounds2.9; problem ratios5.498105041967531 at16 programs and1.971734156321856 at1 program. Ratios are not claims of equal metrics.

Evidence: `R/docs/packages/P8_recursive_sdml/SCALING_PLAN.md:23,55; R/results/gate31/scaling/partA_fits.json; partB_decoder_scaling.json fits`. Method: Parse inherited PartA slopes without re-auditing PartA; divide full-precision audited decoder slopes; root_checks.py. Tolerance: Unrounded operands; half0.1 display unit=0.05 for one-decimal ratios.

**P8S-CL-3 — PARTIAL.** Last pass100 ratio2.83822042042325; tokens ratio1.8307414431515248; last-four log-log slope1.5175827602462975; pair slopes[1.2834321327695384, 2.309992739913006, 0.8395795651642558, 1.7250552992732888]; independent MAE log0.03190229659611421,saturation0.010762922127231397; harmonized bounds saturation0.011044883544666793

Pairwise exponents are not monotone and one is below1; write-up omits their range. Five LOO fits each train on4 seed-mean points. Independent initial optimizer was unconstrained except c>0; committed bounds matter (a capped1, four fits near boundary). Error means MAE in script, unspecified in item. Committed rerun reproduces all bytes.

Evidence: `R/docs/packages/P8_recursive_sdml/SCALING_PLAN.md:55; R/results/gate31/scaling/partB_decoder_scaling.json loo_error_pass@100_tokens; R/scripts/gate31/p8_scaling_b.py:48-58`. Method: PYTHONDONTWRITEBYTECODE=1 python3 /tmp/a5_independent_audit_20261201/independent_stats.py; independent ratios/log-log OLS/LOO then diagnostic of committed optimizer constraints. Tolerance: Full precision ratios/regression; half a displayed last digit prose; LOO differences explicitly reported without suppressing.

**P8S-CL-5 — PARTIAL.** {"exact_parameter_ratios":[3.6771028514972914,3.323670020568125],"displayed_parameter_ratios":[3.6790945406125166,3.323923271806008]}

Ratios/differences reproduce. Whole-set large-minus-mid pass1000 interval contains zero; pass100 interval excludes zero. Three-size/over-fitting limits are stated at line75 in a separate paragraph from bending claim at line71, contrary to the item's explicit same-paragraph criterion. No claim that these limits are absent from the section.

Evidence: `R/docs/packages/P8_recursive_sdml/SCALING_PLAN.md:71,75; R/results/gate31/scaling/partB_size_axis.json paired`. Method: Compute ratios from exact model counts and displayed operands; inspect paired intervals and paragraph structure; root_checks.py. Tolerance: Parameter ratios0.005 at2dp; interval zero containment exact; paragraph placement literal.

**P8S-CL-6 — PARTIAL.** large quarter epoch10 train0.2167/0.2159/0.2165; full0.2141/0.2121/0.2132; quarter kept5/5/5 validation1.3642/1.3548/1.3579; full6/5/5 validation0.8948/0.8779/0.8858; small best9/10/9 at quarter and10/10/10 full; middle best7/6/7 quarter,7/8/8 full

Over-fitting and quoted validation ranges/epochs reproduce. The0.21 training-CE shorthand describes the whole-set runs (0.2121..0.2141); all quarter-set runs round to0.22 (0.2159..0.2167) at two decimals. No tuning is stated in line75; the existence of unshipped exploratory runs cannot be tested from these files.

Evidence: `R/docs/packages/P8_recursive_sdml/SCALING_PLAN.md:75; B/p8scaling/logs/g31_rscale_size_*train_s*.log and fraction/middle logs`. Method: Parse all ten epochs, minima, epoch10 train/validation CE; training_check.py. Tolerance: epoch exact; reported3dp CE half-unit0.0005; reported2dp trainingCE half-unit0.005.

**P8S-CL-9 — PARTIAL.** Full inventory in report; summary hard=zero inaccurate; brief headlines omit intervals, seed spread, no tuning and three-size qualification

Main plan states nearly all limits but summaries are uneven. No frontier comparison is stated in BIAYN notes30. Problem-only CI excludes seed/subset variation explicitly in audit items29, but final fraction reading does not state that restriction alongside its claim.

Evidence: `R/docs/packages/P8_recursive_sdml/SCALING_PLAN.md:53,55,69,71,73,75; R/docs/OUTLINE.md:128,218; R/docs/HEADLINES.md:20-21; R/docs/BIAYN_ALIGNMENT_NOTES.md:30,34`. Method: Enumerate adverse/zero/uncertain outcomes and plan deviations; compare locations with favourable prose. Tolerance: Exact zero/interval comparisons; textual disclosure/location check.

**P8S-CL-10 — PARTIAL.** {"easy_percentages":[{"arm":"f0.0625","easy_pass100":0.0052770890494998925,"percent":0.5277089049499892,"quoted_percent":0.5,"absolute_error_percentage_points":0.027708904949989233,"rounding_tolerance":0.05},{"arm":"f0.125","easy_pass100":0.024604092998935387,"percent":2.4604092998935387,"quoted_percent":2.5,"absolute_error_percentage_points":0.03959070010646126,"rounding_tolerance":0.05},{"arm":"f0.25","easy_pass100":0.07123567409036087,"percent":7.123567409036087,"quoted_percent":7,"absolute_error_percentage_points":0.1235674090360872,"rounding_tolerance":0.5},{"arm":"f0.5","easy_pass100":0.11032774463707584,"percent":11.032774463707584,"quoted_percent":11,"absolute_error_percentage_points":0.03277446370758419,"rounding_tolerance":0.5},{"arm":"f1","easy_pass100":0.2966392187054417,"percent":29.66392187054417,"quoted_percent":30,"absolute_error_percentage_points":0.3360781294558315,"rounding_tolerance":0.5}],"joint_ratios":{"pass@100":1.7879031832281442,"pass@1000":2.0445028464681236}}

All five percentages pass display rounding. Size/matched-FLOPs order and approximate joint ratios supported. Faster-than-data phrase inherits CL3 PARTIAL and omits pairwise exponent0.83958. Hardest maps to unsolved if zero is intended: hard has one nonzero whole-mid case. Molecular language is checked as a code-table analogy; no molecular measurements are supplied or inferred.

Evidence: `R/docs/packages/P8_recursive_sdml/SCALING_PLAN.md:31-33,57-59,77-79; audited PartB tables`. Method: Check every in-scope molecular number against independent table; root_checks.py; inherit claim qualification where required. Tolerance: Percentages abs0.05 percentage points for1dp,0.5 for integer; all other numbers unrounded before comparison.

**Chain of custody and history**

`B/HASHES.txt`: 270 files hashed, zero mismatches. `B/HASHES_SCRIPTS.txt`: 281 repository files hashed, zero mismatches. The checks were repeated before finalisation. `git -C S/history.git bundle verify R/../repo.bundle` succeeds and reports complete history. The tag resolves to the requested commit. Git-blob comparison of all 1,969 frozen tracked files against the export yields zero mismatches. The bundle was fetched only into S; nothing was unpacked into R. SHA256 checks cover only files named by the manifests; the frozen-tree comparison additionally covers the repository export.

All plan commits reachable up to the freeze, from `git log audit-A5-frozen --format=... -- docs/packages/P8_recursive_sdml/SCALING_PLAN.md`, were read and diffed. Git times include `+0100`; sacct times have no timezone label, so recorded local wall clocks are compared as in the claim.

| Commit | 30 November 2026 time (+0100) | Observed change |
|---|---|---|
|18ee976|12:56:34|Initial plan/prediction; E340, small dimension384, inverse-power saturation, leave-one-point-out.|
|fc8a8ae|13:09:22|Subset/tokenizer options and job script; preliminary prefilter counts.|
|b10c187|13:14:25|Part-A result; no Part-B settings change.|
|e7b3363|14:43:36|Fractions results/reading added after runs.|
|e6b533d|14:43:46|Log-log slope corrected from1.6 to1.5 after results.|
|b527dab|14:44:48|Size settings: small dimension256; size reading fixed.|
|ee8a66c|22:25:01|Size results; explicitly post-plan joint fit; size ledger row.|
|ae83456|22:40:17|Fraction ledger row and examined over-fitting/no-tuning limits.|
|ca84a6b|22:47:14|Explicit post-run E/size/form/LOO/ratio correction notes.|

The fraction plan is 759 s before first start (13:09:13). The subset/tokenizer code commit is 9 s after that start; the second element starts at13:09:21, also before the code commit. Logged scale fractions and realised outputs agree with the frozen code, but no runtime source SHA exists to establish exact bytes at launch. Size settings precede first size start (14:45:51) by63 s. Fraction results were committed801 s after the last fraction task ended14:30:15; size results16,754 s after the last size task ended17:45:47. Scripts verify before successful task exit. Source: `B/p8scaling/jobs/sacct_scaling.csv:3–10`, `S/plan_history.txt`, saved per-commit plan diffs. The chronology passes; the literal claim of unchanged later reading does not (SA15).

All27 log/HASH/checkpoint-manifest hash records agree. Actual checkpoint payloads are absent, so their bytes were not independently hashed. Job scripts wait for training before generation; recorded checkpoint/hash mtimes precede earliest generation completion for all9 arms. Completion mtimes alone do not establish generation starts. Source: `B/p8scaling/{checkpoint_sha256.txt,mtimes.tsv,gen_files.tsv}`, `B/p8scaling/heads/*/HASH_s*.txt`, and sbatch wait ordering.

**Leg 0 — fresh program re-execution**

Command executed (local pre-existing image, no download):

```sh
docker run --rm --pull never --network none --memory 2g --memory-swap 2g \
  --cpus 4 --pids-limit 256 --user 65534:65534 --cap-drop ALL --read-only \
  --tmpfs /tmp:rw,nosuid,nodev,size=512m,mode=1777 \
  --security-opt no-new-privileges -e PYTHONDONTWRITEBYTECODE=1 \
  -v "$R:/repo:ro" -v "$B:/bundle:ro" -v "$S/leg0:/out" \
  python:3.12-slim python3 -I /repo/scripts/audit/leg0_p8.py \
  /bundle /out/leg0.csv 2
```

The Linux arm64 image ID was `sha256:191083cdf6c7bda8c76158983163ead5d5cf7b77cf3033e805bb0f5296f51b4b`. Container networking was disabled, combined container memory capped at2 GB, swap capped to the same value, host repository/bundle read-only, no account credential mount/environment passed, and processes ran as UID65534. The inherited runner sets per-child address space2 GB (`verify_fast.py:21`) and enforces wall time `min(problem time_limit,4.0)` (`leg0_p8.py:29,59`, `verify_fast.py:58–67`). No generated program was executed on the host.

| Recorded class | Compared | Same | Different with timeout | Different without timeout |
|---|---:|---:|---:|---:|
|0|100|100|0|0|
|1|100|100|0|0|
|2|100|100|0|0|
|3|100|100|0|0|
|Total|400|400|0|0|

There are no class differences to enumerate. Five sample programs have timeout letters in the fresh full run; their classes still reproduce. Staged classes and classes inferred from fresh full-run letters agree throughout. Independently checked all400 sample recorded classes against the arm/seed0/index in shipped verdicts and all190 problem test suites and time limits against inherited gate1 input: zero mismatches (`python3 S/root_checks.py`). The full generation files are absent, so the claim that these are the lowest-hash distinct texts among all generated texts cannot be independently reconstructed.

Incidental observation, outside the accepted classes-only audit: one full per-test string differs from its ALPS string for `taco:train:00007:871`, draw3985 (arm `rscale_f0.5`, sample985). Some ALPS timeout letters are runtime-error letters in the fresh full run; recorded and fresh staged class both remain1. This is not counted as a class discrepancy. Source: `S/leg0_details.json`, parsed from `S/leg0/leg0.csv`.

**Realised data and Leg 2**

Independent E selection from table verdict strings and splitv2 yields460 problems/383 whole clusters, strata100/120/120/120, exactly the frozen lists. There are1,861 splitv2 held-out problems. All460 E problems have splitv3 role eval and all their clusters have zero train-role membership. The table has1,239,280 rows,11,065 problem identities,112 programs each; the splitv3 training pool has10,605 problems. The unsolved E stratum has no passing table program. Command: `python3 S/data_independent.py`; files `B/tables/programs.csv.gz`, `B/split/split_v2.json`, `B/p8scaling/split/gate30_split_v3.json`, `R/results/gate31/scaling/E_strata.json`.

| Fraction | Training programs found / stated | Training problems found / stated | Training tokens found / stated | Validation programs found / stated |
|---|---:|---:|---:|---:|
|f0.0625|7,993 / 7,993|378 / 378|1,276,104 / 1,276,104|7,164 /7,164|
|f0.125|33,010 / 33,010|1,163 / 1,163|4,234,899 / 4,234,899|7,164 /7,164|
|f0.25|51,034 / 51,034|1,930 / 1,930|6,857,479 / 6,857,479|7,164 /7,164|
|f0.5|85,999 / 85,999|3,387 / 3,387|11,880,776 / 11,880,776|7,164 /7,164|
|f1|153,551 / 153,551|6,222 / 6,222|21,750,629 / 21,750,629|7,164 /7,164|

Counts are independently summed from `prog_meta.json` and offset differences masked by is_val (data_independent.py); the right-hand values are parsed from `partB_training_counts.json`. No supplied program tokens were counted as training merely because their split role was train: validation is excluded.

| Preparation | E/train problem overlap found / stated | Training program rows with E uid found / stated | E/train cluster overlap found / stated | Validation/train cluster overlap found / stated |
|---|---:|---:|---:|---:|
|rscale_f0.0625|0 /0|0 /0|0 /0|0 /0|
|rscale_f0.125|0 /0|0 /0|0 /0|0 /0|
|rscale_f0.25|0 /0|0 /0|0 /0|0 /0|
|rscale_f0.5|0 /0|0 /0|0 /0|0 /0|
|r0|0 /0|0 /0|0 /0|0 /0|

The same validation candidate cluster list contains234 clusters in every preparation, with227 represented after the token filter; all7,164 ordered validation metadata rows and296 problem identities agree; all7,164 per-row validation lengths agree and sum to982,938 tokens. Candidate-versus-realised cluster counts differ because7 candidate validation clusters have no retained program. The validation/training cluster intersections are zero. All four adjacent subset relations hold. Realised training clusters are303/619/1,250/2,428/4,722; shares of the represented full set are0.06416772554002541/0.13108852181279118/0.2647183396865735/0.5141889030072003/1. The broader splitv3 pool excluding candidate validation has7,985 clusters; selected candidate shares are0.06712586098935504/0.13011897307451473/0.26086412022542266/0.5102066374452098/1. No acceptance threshold was supplied for “close” to nominal fractions, so these measurements are reported without an invented closeness test.

All tokenizers share SHA256 `3a1db9411044569eafac262a1766ef5fffeefdd52b12b31b60f5995d85568c29`. The size job explicitly uses `PREP=(rscale_f0.25 rscale_f0.25 r0 r0)` and the same PD for training/generation (`scaling_size.sbatch:18,22,25`). Thus all9 arms map to the5 preparations above. The full-arm prepcheck log records SAME for5 files, but its script compares16 hexadecimal SHA256 prefix characters (`scaling_prepcheck.sbatch:17`), not full hashes. The regenerated f1 prep and `prog_ids.npy` are absent; full byte identity of those missing payloads is unavailable. These limits do not change the measured UID/cluster zero intersections.

The audit terms define H4 as truncating a full BLAKE2b digest to its first4 bytes, whereas the actual reproducible convention is BLAKE2b configured with digest_size4. The independent implementation tested both. Literal truncation substitutes318 problems in E (318 missing/318 extra) and changes all fractional subsets; configured4-byte digest reproduces them. For the nonfull fractions, missing/extra retained eligible problem counts under literal truncation are306/355,604/1,065,1,081/1,281,1,396/1,602. This documented-rule discrepancy is retained as SA3 PARTIAL rather than silently choosing the working convention (`p8_prep.py:10`, `gate30_split.py:9`; independent code was written first).

**Leg 3**

Not applicable. Once Leg2 establishes the separation of E and training by the audited problem/program provenance and cluster rules, pass@k is computed from fixed E verdict classes and does not need a leakage-filtered second metric. This does not establish absence of raw code-text duplication across distinct UIDs: those raw training payloads are not supplied.

**Quantitative results and new stratum measurements**

The default model has27,631,104 parameters and the same state-dict key list as gate29 DecoderA; small7,514,368 and large91,836,672, from CPU construction (`training_check.py`; model files). All27 logs contain10 epochs; every kept epoch is the logged validation minimum, and quoted kept epochs/CE agree. Optimiser settings agree in the code. The sbatch environment exports also contain preparation controls in fraction jobs; these are not read by training code. The generation diff changes population input and model import/search path plus docstrings; sampling loop/settings remain the same. Every one of27 verdict files has460 distinct E problems and1000 class entries each:12,420 rows/12,420,000 classes (`training_remaining.py`).

Independent fraction pass@k means and sample SD (the input counts below are computed rather than copied from prose):

| Arm | pass@1 | pass@10 | pass@100 | SD(pass@100) | pass@1000 | Problems with hit |
|---|---:|---:|---:|---:|---:|---:|
|rscale_f0.0625|3.25e-05|0.000289928110339|0.00131927226237|0.000956646343778|0.0025|1|
|rscale_f0.125|0.00106333333333|0.00326618533238|0.00615102324973|0.00105584624501|0.0108333333333|4.33333333333|
|rscale_f0.25|0.00157138888889|0.00756852454074|0.0187274372417|0.00700504937237|0.0347222222222|14.3333333333|
|rscale_f0.5|0.00571736111111|0.016261556978|0.0297077301854|0.00287991300781|0.0576388888889|23.6666666667|
|r0|0.0119748611111|0.0385372235262|0.0843170864565|0.000750345563668|0.129166666667|53.6666666667|

New per-stratum pass@1000, mean over3 seeds, from the product estimator (with1000 draws it equals the indicator of any class3 sample), computed for all9 cells by `independent_stats.py`:

| Arm | Easy | Medium | Hard | Unsolved |
|---|---:|---:|---:|---:|
|rscale_f0.0625|0.01|0|0|0|
|rscale_f0.125|0.0433333333333|0|0|0|
|rscale_f0.25|0.116666666667|0.0222222222222|0|0|
|rscale_f0.5|0.2|0.0305555555556|0|0|
|r0|0.416666666667|0.0972222222222|0.00277777777778|0|
|rscale_size_small_f0.25|0.0433333333333|0|0|0|
|rscale_size_large_f0.25|0.16|0.0194444444444|0|0|
|rscale_size_small_f1|0.213333333333|0.0416666666667|0|0|
|rscale_size_large_f1|0.443333333333|0.0944444444444|0|0|

Only hard-stratum nonzero case is whole-middle `r0`, seed1, uid `taco:train:00000:1567`, with2 class3 samples. Across3 seeds its hard pass@100 is0.0005280280280280291 and pass@1000 is0.002777777777777778. Every other hard cell and every unsolved cell is exactly zero. The plan’s “at or near zero” includes this case; the summaries’ exact-zero wording does not.

The independent pass@100 token slope is0.01808260824948724, R²0.7051748121595351; its own problem-bootstrap interval is[0.013919002711011949,0.022738409196446863]. Per-seed token slopes are[0.018313051632584145, 0.017803841250116543, 0.018130931865761032]. Resampling problems plus shared seed labels gives[0.014041065588613426, 0.023159467445404727]; independent seed draws within each arm give[0.013875118652477115, 0.023058008599793126]. Widths are0.008819406485434915,0.009118401856791301,0.009182889947316012, respectively. Both remain positive, with added-width percentages3.3901983296741323 and4.121405022904701. This sensitivity analysis does not resample the training subset, of which only one exists per fraction.

Joint data/parameter ratios from the full fitted coefficients, with independent problem-bootstrap percentile intervals:

| Metric | D/N slope ratio | 95% interval | Contains1? |
|---|---:|---|---|
|pass@100|1.78790318323|[1.56057731011, 2.08792994637]|No|
|pass@1000|2.04450284647|[1.69500379849, 2.51528478094]|No|

The joint design has3 N values and5 D values at the middle size, only2 D values at the other sizes;9 cells/27 seeded points. It is full rank3; logN/logD correlation is-0.011413658717963047 and the centered predictor condition number1.0559196416056582. Thus the design is sparse but does not have numerical collinearity between N and D. `log₂ FLOPs=log₂N+log₂D+log₂60`; FLOPs is not a third predictor in that fit. The ratios are conditional on these arms and sampled E problems, not a tuned optimum or independent subset sample. The item’s2.05 ratio for pass@1000 comes from rounded0.0299/0.0146; full precision is2.0445028464681236 (2.04 at2dp). The prose’s approximate “1.8 to2” is assessed at that stated coarse precision.

The last-four-point log-log slope is1.5175827602462975, but consecutive-pair exponents are1.2834321327695384/2.309992739913006/0.8395795651642558/1.7250552992732888. Their nonmonotonicity is not in the result paragraph. Last-step pass@100 ratio2.83822042042325 and tokens1.8307414431515248 reproduce the quoted2.8/1.8. LOO uses5 seed-mean fraction points,4 training points per fit. Independent OLS log MAE is0.03190229659611421 against committed curve-fit0.03190229684174989 (difference2.456356784641844e-10). Independent positive-c exponential MAE0.010762922127231397 differs from committed0.011044883544666793; harmonising its later-read bounds/initialisation reproduces the latter exactly. Bounds are a∈[0,1], b∈[0,5], c∈[0.001 xmax,50 xmax], `p8_scaling_b.py:48`. Four of5 fitted asymptotes are at/near the imposed a=1 boundary. MAE, bounds and solver setup were not fully specified by the item’s rule. The result does not report uncertainty for the difference between form errors; a formal claim that the two forms separate cannot be independently tested from an error pair alone.

Exact FLOPs (6×exact N×training tokens×10), computed from retained offsets and CPU parameter counts:

| Arm | FLOPs from exact N | FLOPs stored using analysis N |
|---|---:|---:|
|rscale_f0.0625|2115609740328960|2115609740328960|
|rscale_f0.125|7020896081909760|7020896081909760|
|rscale_f0.25|11368782925608960|11368782925608960|
|rscale_f0.5|19696737435402240|19696737435402240|
|r0|36059633517864960|36059633517864960|
|rscale_size_small_f0.25|3091777245496320|3089980037400000|
|rscale_size_large_f0.25|37786082980193280|37787452281600000|
|rscale_size_small_f1|9806533832248320|9800833427400000|
|rscale_size_large_f1|119850322876001280|119854666041600000|

The small N approximation changes FLOPs by-0.0005812864102476833 relative and log₂FLOPs by-0.000838862854816684, exceeding both stated1e-4 tolerances. Large N changes them by+0.00003623824696097344 and+0.00005227979192282164, within tolerance. Largest slope change after exact-N substitution is0.000003840291543089763, below1e-4. These are distinct tests; the small FLOPs error was not excused by its smaller slope effect.

**Costs and matched-compute check**

| Component | Computed GPU-seconds | Computed GPU-hours | Repository GPU-hours |
|---|---:|---:|---:|
|Fraction arrays|50,276|13.96555555555555555555555556|13.97|
|Preparation check|604|0.1677777777777777777777777778|0.17|
|Fractions total|50,880|14.13333333333333333333333333|14.14|
|Size arrays|89,172|24.77|24.76|

Summation uses unrounded elapsed seconds×nodes×4; row differences0.00666666666666666666666667 and0.01 GPU-hours are within0.02. Both scaling ledger rows retain cumulative API678.81 exactly. These are allocated job totals including preparation/generation/verification, not isolated training time. Source: `B/p8scaling/jobs/sacct_scaling.csv:2–10`, `R/ledger/spend_ledger.csv:68–69`; Decimal arithmetic in `training_remaining.py`.

Whole-middle/large-quarter pass@100 ratio is3.748670637052573. Large-quarter/whole-middle formula-FLOPs ratio1.0479155941193643; half-middle/large-quarter0.5212507392299971. Time allocation is23,976 GPU-s whole-middle,25,768 large-quarter,18,496 half-middle. The compact sacct file omits round0 despite the manifest; `sacct_scaling_all_window.csv:38,48` supplies its1,406 node-s training task (which failed entering generation) and4,588 node-s evaluation. The time ratios are0.9304563800062093 whole-middle/large-quarter and0.7177895063644831 half-middle/large-quarter. The favourable ordering holds in both accounting systems (CL8 PASS); about-half refers to formula FLOPs, not billed time.

**Consistency across documents — every differing scoped value identified**

| Quantity | Appearances | Session measurement and finding |
|---|---|---|
|E size|SCALING_PLAN:17,29; definitions:11; results; item sheet:24,55; p8_scaling_b.py:2|460 in current plan/results/definitions;340 retained as explicitly historical correction, still active340 in script docstring. Item sheet known-issue description is stale relative to corrected plan.|
|Largest problems|SCALING_PLAN:7,23 versus:53,55; BIAYN:34|6688 candidate split-train problems with a pass before512-token filter, including303 validation candidates;6385 nonvalidation before filter;6222 realised training. The candidate number is labelled training in older prose.|
|Whole tokens|SCALING_PLAN:7 versus:53; BIAYN:34|22,733,567 total prep tokens, including982,938 validation;21,750,629 training.22.7M called training in:7;21.8M final rounded training correct.|
|1/16 training programs/problems|SCALING_PLAN:37 versus:53; sc_dec_4072387_0.log:4|8144/396 before length filter versus7993/378 retained.|
|1/8 training programs/problems|sc_dec_4072387_1.log:4 versus SCALING_PLAN:53|33395/1201 prefilter versus33010/1163 retained; old numbers not restated in plan:37.|
|1/4 training programs/problems|SCALING_PLAN:37 versus:53; sc_dec_4072387_2.log:4|51630/1984 prefilter versus51034/1930 retained.|
|1/2 training programs/problems|SCALING_PLAN:37 versus:53; sc_dec_4072387_3.log:4|86877/3476 prefilter versus85999/3387 retained.|
|Training shares|SCALING_PLAN:37|5.3%,33.6%,56.6% divide prefilter numerators by153551 retained full-training denominator, mixing stages.|
|Validation|Slurm preparation logs:3 versus realised metadata|7213 before token filter;7164 retained.303 candidate validation problems versus296 realised;234 candidate clusters versus227 represented.|
|Small architecture|SCALING_PLAN:19 versus:63; ledger:68|Initial dimension384/about8M explicitly superseded by256/7.51M. CPU exact7514368. Large about100M superseded by91.84M; CPU91836672.|
|Pass100 large-quarter|SCALING_PLAN:69; BIAYN:34|Plan0.0225 is correctly rounded raw0.02249252991796988; BIAYN0.023 is double-rounding (raw at3dp gives0.022; abs difference0.000507470082030119>0.0005).|
|Hard stratum|SCALING_PLAN:53,69 versus HEADLINES:20 and BIAYN:34|Plan at/near zero and hard0.0005 match; exact-zero summaries false for r0 hard0.0005280280280280291.|
|Five-times ratio|SCALING_PLAN:55 and retained correction|Former same-units wording marked corrected; axes now explicit.5.3 uses rounded inputs; full ratio5.394760632605714, 5.4 at1dp.|
|Costs|SCALING_PLAN:67 and ledger:68–69|Both size entries24.76 agree across docs; exact allocation24.77 within audit tolerance. Fraction row14.14 vs exact14.13333333333333333333333333 within tolerance.|
|Other copied current results|SCALING_PLAN:53,55,69,71,73; HEADLINES:20–21; BIAYN:34|Pass100 endpoints, slopes, size differences and joint coefficients agree at stated display precision, except cases listed above. BIAYN size values0.033/0.084/0.093 and0.005/0.019 match raw rounding;0.023 exception listed.|
|Figure5 note|OUTLINE:128|No numerical PartB result table; it still says size axis if it runs, despite completed size results. This is stale status, not a conflicting measured number.|

The initial plan’s nothing-run title and the manifest’s freeze-not-yet-made status (`BUNDLE_P8_SCALING.md:3`) remain historical drafting status although result sections and the actual frozen tag/bundle exist. No source instruction to fix these was followed. The checked numeric appearance inventory is `S/document_inventory.json`; all five requested documents were inspected in context. Other packages’ quantities were not re-audited.

**Unfavourable results and disclosure, kept separate from opinion**

The following are descriptions of files and calculations, not assessments of importance. No opinion or recommendation is included.

| Result/limitation | Audited observation | Where stated; whether equally explicit with favourable results |
|---|---|---|
|Hard and unsolved|Unsolved0 in every cell; hard0 except r0 tiny nonzero.|Plan:53,69 gives at/near-zero qualifier alongside gains. HEADLINES:20 and BIAYN:34 use inaccurate exact-zero hard wording; both mention zero but omit exception.|
|Seed variation|Mid-quarter pass100 sample SD0.007005049372368718; small-whole0.008137930962407561.|Plan:53,69 states spreads alongside means. HEADLINES:20–21 and BIAYN:34 favourable scaling/size summaries omit these spreads.|
|Zero-containing paired interval|Whole large-minus-mid pass1000 diff0.005277777777777798, frozen95% interval[-0.004861111111111095,0.015840277777777804].|Plan:71 states interval containing zero in same paragraph. HEADLINES:21 and BIAYN:34 present positive pass100 changes without this secondary-metric interval. No primary fraction/parameter slope interval contains zero.|
|Rounded zero endpoint|Quarter large-minus-mid pass100 lower interval prints+0.0000.|Full endpoint must be used; it is positive (see next table). Printed0 is not treated as zero inclusion.|
|One recipe/no tuning|Large best epochs5or6; validation subsequently rises; quarter final trainCE rounds0.22, full0.21.|Plan:75 explicitly states10 epochs, same schedule, no regularisation/schedule tuning. This is separate from size gain paragraph:71 and absent HEADLINES:21; BIAYN:34 says one recipe,three sizes but omits over-fitting/no tuning.|
|Only three sizes|Parameter fit rests on3 unique N values.|Plan:75 explicitly states three sizes, not a grid; BIAYN:34 repeats. HEADLINES:21 reports steps but omits limit.|
|Conditional uncertainty|Intervals resample E problems, not training subset; seeds pooled as observations.|Plan:23,55,63 names E-problem bootstrap. Item terms:14 and known issue6 at:29 state fixed subsets/seed exclusion; final result paragraph does not fully spell out this exclusion. Extra seed bootstrap remains positive; subset uncertainty unavailable.|
|Local nonlinear trend|Pairwise exponents range0.8395795651642558–2.309992739913006, not monotonic.|Plan:55 gives aggregate1.5 and says gain grows but omits pairwise sequence. Molecular:58 repeats faster-than-data wording.|
|Form fit constraints|4 retained points,3 saturation parameters;4of5 asymptotes near upper bound; errors differ, no uncertainty for error difference.|Code:48–55 exposes bounds; plan:55 names lower saturation error but not bound-active fits or comparison uncertainty. No in-scope demonstration of a formal curve-separation test was found. Part-A form comparison is excluded.|
|Deviations from plan|Inverse-power→exponential, point→fraction LOO; small dimension384→256; posthoc joint fit; post-run wording corrections.|Plan:19,23 explicitly marks supersession/corrections; joint fit at:73 marked not in plan. Original code9s after first run start disclosed in itemSA15; not in headline summaries.|
|No frontier comparison|No frontier-model comparison claimed to have run in this scaling work.|BIAYN:30 explicitly says Tier2 frontier comparisons were not run; audit items:80 also states this. HEADLINES:20–21 does not restate it, and does not claim such a comparison.|
|Restricted range/pool|4.091239306581938 token doublings;5.8240687424528845 formula-FLOPs doublings;pool10605/max6222=1.7044358727097397.|Plan:55,75 states local range/no beyond about twice; BIAYN:34 local-only; HEADLINES heading:18 says trend,not law.|
|Unavailable payloads|Checkpoints, statement features, full generated text and prog_ids absent.|Manifest:18 explicitly lists absences. SA9 NOT AVAILABLE; hash/log and UID checks do not substitute for payload checks.|

Full frozen paired differences/intervals, to make zero containment assessable without rounded endpoints:

| Pair/metric | Difference | Lower | Upper | Contains zero |
|---|---:|---:|---:|---|
|pass@100_f0.25_large-mid|0.0037650926762597438|2.505180655514642e-05|0.007634712041991142|No|
|pass@100_f0.25_mid-small|0.013522897405514513|0.00608411681925933|0.021628160909846376|No|
|pass@100_f0.25_large-small|0.017287990081774257|0.008255769324079077|0.027419621789619937|No|
|pass@100_f1_large-mid|0.00850823383233705|0.0007325549045915578|0.01668347585530248|No|
|pass@100_f1_mid-small|0.05151708320119356|0.03852481604926636|0.065554739158725|No|
|pass@100_f1_large-small|0.06002531703353061|0.04441151208524015|0.07760014434651963|No|
|pass@1000_f0.25_large-mid|0.010138888888888892|0.001940972222222221|0.019027777777777772|No|
|pass@1000_f0.25_mid-small|0.023888888888888883|0.013750000000000004|0.03486111111111111|No|
|pass@1000_f0.25_large-small|0.034027777777777775|0.021107638888888888|0.049166666666666664|No|
|pass@1000_f1_large-mid|0.005277777777777798|-0.004861111111111095|0.015840277777777804|Yes|
|pass@1000_f1_mid-small|0.06541666666666666|0.0470590277777778|0.08431944444444443|No|
|pass@1000_f1_large-small|0.07069444444444446|0.051513888888888866|0.09250694444444445|No|

**Molecular mirror — all in-scope numeric language**

Part-A molecular blocks are outside scope. The Part-B plan block:31–33 uses nominal one-in-sixteen-to-whole arms and a common held-out set; these are training-cluster fractions, not exact realised fractions of problems or tokens. The result block:57–59 gives easy-stratum within100-proposal probabilities, not all-stratum coverage. The checks below use raw audited values.

| Fraction | Computed easy pass100×100 (%) | Red-text percentage | Allowed display error (percentage points) | Result |
|---|---:|---:|---:|---|
|f0.0625|0.5277089049499892|0.5|0.05|PASS|
|f0.125|2.4604092998935387|2.5|0.05|PASS|
|f0.25|7.123567409036087|7|0.5|PASS|
|f0.5|11.032774463707584|11|0.5|PASS|
|f1|29.66392187054417|30|0.5|PASS|

Size block:77–79: exact parameter multipliers are3.6771028514972914 and3.323670020568125, supporting an approximate threefold description; first step gain exceeds second at both tried fractions. The roughly-twice data/parameter sentence follows the joint ratios and their intervals above under the stated10-epoch FLOPs model. Large-quarter is below middle-whole at approximately matched FLOPs, as CL8 verifies; their time ratio is also reported above. Faster-than-data wording inherits CL3’s qualification. No-size-reached-hardest is exact for unsolved, but cannot literally mean the entire hard-plus-unsolved population because one hard problem was hit. These qualifications make CL10 PARTIAL. None of these code measurements verifies an empirical molecular result.

**Availability and reproducibility limits**

SA9 is the only NOT AVAILABLE verdict: the required checkpoint tensors and statement features are not shipped. Full generated programs are available only for the re-execution sample, so full-corpus unique-text alignment and lowest-hash sample selection remain record-based. Training token ids/program bodies are missing (`prog_ids.npy`), limiting byte-level validation/training payload checks; UID/length/cluster checks are available and were performed. Missing payloads are stated separately from successful checks rather than filled from memory. The accepted per-test-letter audit limit is respected; the incidental timing observation above is not a per-test correctness audit. Absence of further tuning or hidden runs can only be checked as a statement in these files.

All scripts, intermediate parsed values, input hashes, complete plan snapshots/diffs and the raw fresh re-execution CSV are retained in S outside R and B. The two handed-back files are the CSV and this report. Verdicts are final at handoff and will not be edited afterwards.

**Complete exact floating-point differences in the independent point fits**

All table metrics were exactly equal. The following are every nonzero exact floating-point difference in independently fitted point values/intercepts/R², not errors outside the comparison tolerance. Values are printed without reducing their stored precision; command: `python3 S/independent_stats.py`, comparison file `S/independent_numeric_differences.json`.

| Quantity | Independent | Frozen | Absolute difference |
|---|---:|---:|---:|
|fraction_fits/pass@100_vs_problems/slope|0.018429006652776893|0.01842900665277689|3.469446951953614e-18|
|fraction_fits/pass@100_vs_problems/intercept|-0.1709490212513315|-0.17094902125133135|1.3877787807814457e-16|
|fraction_fits/pass@100_vs_problems/r2|0.7193177554853395|0.7193177554853397|2.220446049250313e-16|
|fraction_fits/pass@100_vs_programs/slope|0.016824338520630287|0.01682433852063032|3.469446951953614e-17|
|fraction_fits/pass@100_vs_programs/intercept|-0.2318400332156855|-0.2318400332156861|6.106226635438361e-16|
|fraction_fits/pass@100_vs_programs/r2|0.6592332290628664|0.6592332290628666|2.220446049250313e-16|
|fraction_fits/pass@100_vs_tokens/slope|0.01808260824948724|0.01808260824948726|2.0816681711721685e-17|
|fraction_fits/pass@100_vs_tokens/intercept|-0.38019979899263046|-0.38019979899263107|6.106226635438361e-16|
|fraction_fits/pass@100_vs_tokens/r2|0.7051748121595351|0.7051748121595358|6.661338147750939e-16|
|fraction_fits/pass@100_vs_flops/slope|0.01808260824948723|0.018082608249487236|6.938893903907228e-18|
|fraction_fits/pass@100_vs_flops/intercept|-0.9340100638408568|-0.9340100638408573|4.440892098500626e-16|
|fraction_fits/pass@100_vs_flops/r2|0.7051748121595369|0.7051748121595363|6.661338147750939e-16|
|fraction_fits/pass@1000_vs_problems/slope|0.02928554923580456|0.029285549235804557|3.469446951953614e-18|
|fraction_fits/pass@1000_vs_problems/intercept|-0.2692485575152429|-0.2692485575152427|2.220446049250313e-16|
|fraction_fits/pass@1000_vs_programs/slope|0.02680809898938067|0.026808098989380726|5.551115123125783e-17|
|fraction_fits/pass@1000_vs_programs/intercept|-0.3671308670940675|-0.3671308670940685|9.992007221626409e-16|
|fraction_fits/pass@1000_vs_programs/r2|0.7248173252697856|0.7248173252697857|1.1102230246251565e-16|
|fraction_fits/pass@1000_vs_tokens/slope|0.02874759257180391|0.028747592571803933|2.42861286636753e-17|
|fraction_fits/pass@1000_vs_tokens/intercept|-0.6020514639230624|-0.6020514639230631|6.661338147750939e-16|
|fraction_fits/pass@1000_vs_tokens/r2|0.7718111378730336|0.7718111378730342|6.661338147750939e-16|
|fraction_fits/pass@1000_vs_flops/slope|0.028747592571803884|0.02874759257180389|6.938893903907228e-18|
|fraction_fits/pass@1000_vs_flops/intercept|-1.4824947957853825|-1.482494795785383|4.440892098500626e-16|
|fraction_fits/pass@1000_vs_flops/r2|0.7718111378730347|0.7718111378730346|1.1102230246251565e-16|
|size_fits/pass@100_f0.25/slope|0.004819843081498932|0.004819843081498934|2.6020852139652106e-18|
|size_fits/pass@100_f1/slope|0.016769054722439735|0.016769054722439742|6.938893903907228e-18|
|size_fits/pass@1000_f0.25/slope|0.009466429202346758|0.009466429202346763|5.204170427930421e-18|
|size_fits/pass@1000_f1/slope|0.01978514930678406|0.019785149306784065|6.938893903907228e-18|
|flops_fits/pass@100/slope|0.015277579696106389|0.015277579696106365|2.42861286636753e-17|
|flops_fits/pass@100/r2|0.694210103488468|0.6942101034884678|2.220446049250313e-16|
|flops_fits/pass@1000/slope|0.022691674156047628|0.02269167415604759|3.8163916471489756e-17|
|joint/pass@100/N|0.010795872256713891|0.01079587225671388|1.0408340855860843e-17|
|joint/pass@100/D|0.019301974373503176|0.01930197437350317|6.938893903907228e-18|
|joint/pass@1000/N|0.014636681352945567|0.01463668135294555|1.734723475976807e-17|
|joint/pass@1000/D|0.02992473668894412|0.029924736688944097|2.42861286636753e-17|

Independent bootstrap interval endpoints also differ by construction because their RNG seed differs from the study seed. The per-fit intervals below disclose those differences; all endpoints meet absolute0.002.

| Fit | Independent95% interval | Frozen95% interval |
|---|---|---|
|fraction/pass@100_vs_problems|[0.014187127619336517, 0.023155976144113584]|[0.013916519601556654, 0.023074045097345237]|
|fraction/pass@100_vs_programs|[0.012947040079374552, 0.021203339378201097]|[0.012669983798094881, 0.021085412564608358]|
|fraction/pass@100_vs_tokens|[0.013919002711011949, 0.022738409196446863]|[0.013643051684324057, 0.022641111904437784]|
|fraction/pass@100_vs_flops|[0.013919002711011996, 0.022738409196446936]|[0.013643051684324038, 0.022641111904437752]|
|fraction/pass@1000_vs_problems|[0.023812476676030595, 0.03555534510787914]|[0.02320290416590933, 0.03526982216600949]|
|fraction/pass@1000_vs_programs|[0.021757470694083608, 0.03251423610192261]|[0.021288272322488457, 0.0322914864196049]|
|fraction/pass@1000_vs_tokens|[0.023362087565140254, 0.034892616699209296]|[0.02275898096487004, 0.03463761330251153]|
|fraction/pass@1000_vs_flops|[0.02336208756514033, 0.03489261669920941]|[0.02275898096487001, 0.03463761330251148]|
|size_fits/pass@100_f0.25|[0.002374299467444073, 0.00797502833723022]|[0.002305510379067563, 0.007636145530780254]|
|size_fits/pass@100_f1|[0.012304646943086701, 0.021211087856647527]|[0.012445445937605376, 0.02165998628552142]|
|size_fits/pass@1000_f0.25|[0.005871649809197365, 0.013853332150600327]|[0.005869708735923105, 0.013643410750641584]|
|size_fits/pass@1000_f1|[0.014676430574204044, 0.025409389639500103]|[0.014375340229184541, 0.02591141580167039]|
|flops_fits/pass@100|[0.011962274721869738, 0.018818914099284507]|[0.011913983907727192, 0.018855722897501873]|
|flops_fits/pass@1000|[0.01850112216467788, 0.027379582253727008]|[0.018171535015249922, 0.027157492832237846]|
|paired/pass@100_f0.25_large-mid|[0.00011114915024036544, 0.007867778933179735]|[2.505180655514642e-05, 0.007634712041991142]|
|paired/pass@100_f0.25_mid-small|[0.0066246733530202564, 0.0225221585653523]|[0.00608411681925933, 0.021628160909846376]|
|paired/pass@100_f0.25_large-small|[0.008500403176146799, 0.028623375379789075]|[0.008255769324079077, 0.027419621789619937]|
|paired/pass@100_f1_large-mid|[0.0016192416685053954, 0.016206075229244853]|[0.0007325549045915578, 0.01668347585530248]|
|paired/pass@100_f1_mid-small|[0.0374979374364451, 0.06573640672785509]|[0.03852481604926636, 0.065554739158725]|
|paired/pass@100_f1_large-small|[0.04401332461637653, 0.07591833290713036]|[0.04441151208524015, 0.07760014434651963]|
|paired/pass@1000_f0.25_large-mid|[0.0019409722222222176, 0.01904166666666665]|[0.001940972222222221, 0.019027777777777772]|
|paired/pass@1000_f0.25_mid-small|[0.013611111111111107, 0.036399305555555546]|[0.013750000000000004, 0.03486111111111111]|
|paired/pass@1000_f0.25_large-small|[0.021107638888888888, 0.049593749999999985]|[0.021107638888888888, 0.049166666666666664]|
|paired/pass@1000_f1_large-mid|[-0.004590277777777799, 0.015975694444444452]|[-0.004861111111111095, 0.015840277777777804]|
|paired/pass@1000_f1_mid-small|[0.04694097222222224, 0.08431249999999996]|[0.0470590277777778, 0.08431944444444443]|
|paired/pass@1000_f1_large-small|[0.05235763888888889, 0.09084375000000001]|[0.051513888888888866, 0.09250694444444445]|
|joint/pass@100/N|[0.008312486986299165, 0.013412529905290339]|[0.008200824795734927, 0.013739776310885934]|
|joint/pass@100/D|[0.015015871244972319, 0.02408711009256943]|[0.014797417225678558, 0.023918116883834772]|
|joint/pass@1000/N|[0.011330141778753099, 0.01823936885681074]|[0.011012160547778534, 0.018486914333836167]|
|joint/pass@1000/D|[0.024550969384545204, 0.03617690067979761]|[0.023856626957493444, 0.03589174789129686]|
