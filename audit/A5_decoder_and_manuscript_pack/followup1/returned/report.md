# Independent audit A5 follow-up 1

Frozen commit: `b98d6fd08e812ac43f1e4584fa14840bcea53264` (`audit-A5-followup1-frozen`). The audit grades only the requested follow-up items. Supplied documents were treated as evidence and definitions referenced by the user, not as independent instructions to act. A4/A5 training, leakage and other inherited procedures were not re-audited.

For the 24 requested items: **17 PASS, 4 PARTIAL, 3 FAIL, 0 NOT AVAILABLE**. Including the 7 separately labelled Leg 0/custody rows: 24 PASS, 4 PARTIAL, 3 FAIL, 0 NOT AVAILABLE. The external Qwen training-token input is separately **NOT AVAILABLE** inside composite item F1-SA-15; its conditional arithmetic passes.

The raw-verdict coverage metrics and scaling means reproduce. The failures are the matched prompt truncation unit (F1-SA-2), frontier code extraction rule (F1-SA-9), and combined frontier estimated cost (F1-SA-11). All 400 isolated verifier re-executions reproduce their recorded classes.

## Sources, method and custody

`BASE` = `<WORKSPACE>/audit_workspace_A5_followup1`. `R` = `BASE/repo`; `B` = `BASE/bundle`. `S` = `<WORKSPACE>/audit_workspace_A1/audit_a5_followup1_independent`. All paths with these prefixes below resolve against those absolute locations. File citations use one-based lines. Commands were executed during this session; their scratch outputs remain in S. No supplied repository, bundle or history-bundle file was modified, and no directory component named pilot or withheld was read. Only the frozen tag was fetched into a separate scratch bare Git repository. No language-model API was called, and no model was run or retrained.

Custody was checked before substantive checks: SHA256 matched all 195 entries of B/HASHES.txt and all 293 entries of B/HASHES_SCRIPTS.txt. `git -C S/history.git bundle verify BASE/repo.bundle` exited successfully and reported complete history. The frozen ref equals the requested full commit. An additional check compared 312 scoped exported files with frozen Git blob hashes, with no differences (S/export_frozen_check.json). `python3 S/custody_check.py` repeated the manifest checks after analysis, again with no mismatches.

Differential implementation: `python3 S/independent_metrics.py` was authored and run before reading p8_fig9_numbers.py or p8_frontier_compare.py. It uses integer binomial coefficients, the Terms thresholds, exact held-out stratum fractions, and 1,000 shared stratified resamples in the stated easy/medium/hard/unsolved order with default_rng(0). It does not import study code. `python3 S/frontier/check_frontier.py` independently reconstructs the generator table from programs.csv.gz without reading the comparison scripts. Only afterward were the committed scripts run as weaker checks. The Figure 9 JSON and llm_comparison.json reproduce exactly as parsed JSON; both committed frontier arms also reproduce exactly. Appendix B reports every nonzero differential metric comparison, including floating-point differences.

Tolerances: integer counts, identities, task maps and hashes are exact. pass@k/by-stratum comparisons use absolute 1e-9; independent interval endpoints 0.002. Scaling means/SD and the table-cell check use absolute 1e-6. Rounded prose uses half of the last displayed unit (e.g. 0.00005 for four decimal places, 0.0005 for three, $0.005 for cents); the explicitly claimed “within 0.001” is tested against 0.001 without rounding. Ledger subset sums use 0.1 GPU-hour, and matched billed-hour entries 0.01 GPU-hour. Full rate arithmetic uses exact integer/Decimal inputs. Decoder inference cost uses the Terms-defined 0.00437 constant; the raw 502/115000 quotient is separately reported. Nothing was rounded before comparing.

## Leg 0: fresh verification

The sample exactly matches the smallest blake2b-4 selection rule: 400 programs across 257 problems, 100 per recorded class, comprising 290 matched-Qwen, 56 Sonnet and 54 Opus programs. Test content, order and limits match the inherited E rows (`python3 S/qwen/check_sample.py`; S/qwen/sample_summary.json).

The Docker command preserved in `S/qwen/run_leg0.sh` was issued directly to run the supplied leg0_fu1.py using the already cached python:3.12-slim image, with no network, a 2 GB container memory limit, user 65534:65534, read-only root filesystem, dropped capabilities, no-new-privileges, and only scratch copies of verifier scripts, re-execution inputs and output mounted. No credentials were mounted. Four workers ran with each test limited to min(problem limit,4 s) and the verifier child memory limit. The run completed successfully without OOM/error and was not repeated. The exact Docker command is preserved in that script; observed isolation settings are recorded in S/qwen/findings.md.

| Recorded class | Compared | Same | Different with timeout letter | Different without timeout letter |
|---|---:|---:|---:|---:|
| 0 | 100 | 100 | 0 | 0 |
| 1 | 100 | 100 | 0 | 0 |
| 2 | 100 | 100 | 0 | 0 |
| 3 | 100 | 100 | 0 | 0 |

Total: 400 compared, 400 same, zero differences in either timeout category; this meets the zero non-timeout and below-2% timeout-difference criteria. Fresh full runs contain timeout letters for 23 programs (254 timeout letters), but none changes a recorded class. Independently classifying the saved full-run letters gives zero differences from recorded or freshly staged classes (`python3 S/leg0_independent.py`). The 100 class-0 cases are syntax failures with no test letters; all remaining 300 full-suite strings were classified independently. Historical per-test letters are absent, so historical letter-by-letter equality is not claimed. Raw CSV: S/qwen/isolation/out/leg0.csv, SHA256 `e06069bab1837cb7c7c285da6a74c7decce54a66f6047a4e63cea9b7a2b4ccc6`.

## Every FAIL and PARTIAL

**F1-SA-2 — FAIL.** All 460 statement texts and uid sets agree between matched, frontier and inherited E files. However, R/scripts/gate31/qwen_match/qwen_worker.py:64-68 tokenizes the original statement, slices token IDs at 1,500 and decodes (called at line95); prompt construction strips the resulting text afterward at lines51-56; the Terms and known issue 3 say 1,500 characters. There are 258 statements longer than 1,500 characters, whereas only five problems have statement_cut=true (500 samples). Example: B/fu1/qwen_match/statements.jsonl:1 has 2,501 characters, but B/fu1/qwen_match/out/qwen7b_T08_s0_00.jsonl:1 has statement_cut=false. The matched statements are sorted by uid; the frontier file follows flattened E-stratum order. UID mapping prevents a content mismatch, but the claimed order is not literally the same. Completion markers and stripping otherwise agree. No tokenizer/model was run by this audit.

**F1-SA-9 — FAIL.** R/scripts/gate31/frontier_gen.py:31-32 extracts the first supported fenced block using re.search. The item states the last Python block. Independent last-block extraction differs in 106 Sonnet and 43 Opus responses; the supplied generation files match the committed first-block extractor exactly. Replacing first with last using the identical committed regex produces the same 149 differences, and agrees with the independent last-Python parser on every response. Thus delimiter/parser variations do not explain the differences. Sonnet has 101 first-unlabelled-snippet cases and five differing first-labelled-Python cases; Opus has 41 and two respectively. Example: B/fu1/frontier/full_claude-opus-5-5/results.jsonl:5793 (r000226) supplies a program followed by a different “clean version”; the generation file stores the first. All differences are listed in Appendix A. Alternative programs were not executed, so no alternative pass rate is asserted. The supplied verdict metrics still reproduce for the programs actually verified.

**F1-SA-11 — FAIL.** Decimal arithmetic from response token records gives:

| Run | Input tokens | Output tokens | Estimated USD |
|---|---:|---:|---:|
| sonnet full | 5111152 | 5349914 | 31.860722 |
| opus full | 5111152 | 5380167 | 64.023974 |
| sonnet calibration | 8100 | 7269 | 0.044445 |
| opus calibration | 8100 | 7609 | 0.09229 |

**Combined: $96.021431**, versus $95.02 in R/ledger/spend_ledger.csv:72 and LLM_COMPARISON.md:45; difference $1.001431 exceeds the $0.005 printed-cents tolerance. The individual full-run $31.86/$64.02 and calibration $0.04/$0.09 labels are correctly rounded. Gate23 low/high token sums and its derived spend fields imply exactly $1/$5 per million for Sonnet and $2/$10 for Opus when the two price coefficients are solved algebraically (`python3 S/frontier/check_frontier.py`; R/results/gate23/gate23_summary.json:58,95,156,193). These are reconstructed estimates from derived totals, not authenticated invoice prices; the invoice is absent. The text does label the costs estimates.

**F1-SA-15 — PARTIAL; arithmetic PASS, external input NOT AVAILABLE.** Under the stated bytes/2 convention, parsed Qwen byte totals give parameters 1,543,733,572; 7,615,616,512; 32,763,876,352 (B/fu1/qwen_models/qwen_configs_and_sizes.txt:58,87,88). Conditional on 5,500,000,000,000 tokens, exact 6ND FLOPs are 50,943,207,876,000,000,000,000; 251,315,344,896,000,000,000,000; 1,081,207,919,616,000,000,000,000. Decoder mid/large all-data FLOPs are 36,059,633,517,864,960 and 119,850,322,876,001,280. All equal the frozen arithmetic fields. The Qwen technical report is not supplied, so its training-token input cannot be verified using permitted sources. This is the missing input, not an arithmetic discrepancy. No frontier training-compute number is supplied or inferred.

**F1-CL-1 — PARTIAL.** Sections 5/7 metric tables and the listed raw counts reproduce, but their combined cost is wrong as above. LLM_COMPARISON.md:71 also says matched/table pass@1 agree “within 0.001”; unrounded values 0.07698417517463729 and 0.07831810854379366 differ by 0.0013339333691563676, exceeding that literal tolerance. Its pass@16 gap is 0.0211606568449961 and correctly rounds to 0.021. “Distinct”/“compiled” counts at line 62 omit that uniqueness is counted within each problem, then summed. The decoder values are means of three seeds, explicit in fig9_numbers.md:17-21 but not repeated in these sections. The points called “equal inference compute” use 4.37 and 2.211373913043478... GPU-seconds per problem; the correctly computed coverage ratio is 2.3077478582841793 for these different measured budgets. No equal-cost interpolation was supplied.

**F1-CL-2 — PARTIAL.** The cross-document register below identifies differing values, experimental definitions and a stale status statement. The most material unresolved scope wording is “61 GPU-hours” for every model result despite the additional scaling subset. Both documents repeating $95.02 agree with each other but do not make its arithmetic correct. The unqualified pool ceiling is not the 112-program ceiling.

**F1-CL-3 — PARTIAL.** The ledger sums below reproduce; the inclusion rule in MESSAGE_BY_FIGURE.md:5,36,41 does not. “Every model result, including ... scaling” cannot describe only P2-P7. The five documents do not contain the 100-GPU-hour inclusion/exclusion statement promised in items known issue 8. P8 gate31 total 1,042.80 already includes the 38.90 scaling hours; its other work is 1,003.90. This audit checks label-based accounting, not the inherited rounds or scaling procedures.

## Reproduced quantitative checks

Matched Qwen: 52 independently constructed tasks, 52 out files and 52 done records; 46,000 nonempty strings, exactly 100 per E uid; sampler metadata matches; 4,143 budget flags and 500 cut flags. All four worker logs record all expected completions. The failed/ directory itself was not supplied; its original emptiness cannot be directly observed, although there are no failed task artifacts and every expected task completes. The converter rerun on scratch copies is byte-identical (SHA256 e2e564c93f190dbf392270afe19d477129cab8a8a15087181e8600d46b4ca2ed). Unique-per-problem program count is 45,298; independently compiled unique-per-problem count 42,902; sample classes 2,456/35,906/1,268/6,370. Compilation checking also occurred in an unprivileged no-network 2 GB container. Globally distinct strings are 45,233, and compilable sample strings 43,544. Commands: python3 S/qwen/audit_qwen.py; scratch converter/compilation evidence in S/qwen/findings.md.

Matched sums: 25,430.8 busy GPU-s / 46,000 = 0.5528434782608695652173913043 GPU-s/sample; 8,868,983 tokens / 46,000 = 192.8039782608695652173913043 tokens/sample; hit fraction 6,370/46,000 = 0.1384782608695652173913043478. sacct gives 6,534 seconds x4/3600 = 7.26 billed GPU-hours; matched verification 387 seconds x4/3600 = 0.43 hours (B/fu1/qwen_match/sacct_jobs.psv:2,5; ledger:73-74). The combined verification ledger 0.88 is based on individually rounded 0.22+0.23+0.43; the raw three-job total is 0.8866666666666667, a 0.0066666666666667-hour difference within the item’s 0.01-hour tolerance.

Each frontier run has exactly 7,360 requests/responses and succeeded outcomes, 460 uids x16 draws; model/effort/max_tokens are specified in frontier_gen.py:13-23 and named run logs. The saved request map has uid/draw, not full transmitted request bodies. Sonnet stops are 7,360 end_turn; Opus 7,359 end_turn and one refusal. Class counts are Sonnet 22/1,084/635/5,619 and Opus 25/960/769/5,606. Per-problem uniqueness sums are 4,908/5,312; global distinct strings 4,782/5,191. The refusal at Opus results.jsonl:925 contains explanatory prose retained by the extractor as a nonempty program, reconciling refusal with zero empty strings (F1-SA-8/9; python3 S/frontier/check_frontier.py).

Held-out rows total 1,861: easy 206, medium 367, hard 577, unsolved 711. Exact population weights are {"easy": 0.11069317571198281, "medium": 0.1972058033315422, "hard": 0.31004836109618483, "unsolved": 0.3820526598602902}. E has 100/120/120/120 problems and its stratum memberships match these threshold rules.

The following values are from the independent combination estimator, not copied from the figure table. Each paired cell is population / equal weighting; intervals and all stratum cells are in verdicts.csv and S/independent_metrics.json.

| Arm | k | Independent population | Independent equal | Problems with any hit |
|---|---:|---:|---:|---:|
| qwen2.5-coder-7b-matched | 1 | 0.07698417517463729 | 0.1547625 | 207 |
| qwen2.5-coder-7b-matched | 4 | 0.1526718021596385 | 0.2861875973069641 | 207 |
| qwen2.5-coder-7b-matched | 16 | 0.2249435881845579 | 0.3816536666507194 | 207 |
| qwen2.5-coder-7b-matched | 100 | 0.3142611499193982 | 0.47250000000000003 | 207 |
| sonnet-5.5 | 1 | 0.6946038756045138 | 0.770703125 | 385 |
| sonnet-5.5 | 4 | 0.7578134210407182 | 0.822165293040293 | 385 |
| sonnet-5.5 | 16 | 0.7829500268672757 | 0.8425 | 385 |
| opus-5.5 | 1 | 0.7006209699086513 | 0.7696354166666667 | 387 |
| opus-5.5 | 4 | 0.760483725615241 | 0.8198610347985349 | 387 |
| opus-5.5 | 16 | 0.7915215833781122 | 0.8470833333333333 | 387 |
| decoder A, mean of 3 seeds | 1 | 0.005389521463967998 | 0.01197486111111111 | mean 53.666666666666664 |
| decoder A, mean of 3 seeds | 4 | 0.01149742955204223 | 0.02522077784990441 | mean 53.666666666666664 |
| decoder A, mean of 3 seeds | 16 | 0.021929194252505675 | 0.047062138849735737 | mean 53.666666666666664 |
| decoder A, mean of 3 seeds | 100 | 0.04090782084496586 | 0.08431708645652022 | mean 53.666666666666664 |
| decoder A, mean of 3 seeds | 1000 | 0.06615618842915996 | 0.12916666666666665 | mean 53.666666666666664 |

All Figure 9 intervals reproduce within 1.1102230246251565e-16 overall scalar maximum difference, tighter than their 0.002 tolerance. All committed frontier population cells agree with their Figure 9 counterparts. No inference about last-block alternatives follows from these reproduced first-block verdict metrics.

Decoder raw log cost: 502/115000 = 0.004365217391304347826086956522 GPU-s/sample (B/p8scaling/logs/g31_r0_gen_s0_0.log:1,10). The Terms adopt 0.00437. Defined population cost/hit is 0.8108326554065929 for decoder A and 7.181261304764954 for matched Qwen, ratio 8.856650329609508. Table Qwen cost/hit is 15.179546140651802, ratio 18.72093586689599. Old gate29 inputs give ratio range 8.398207879791483-34.20118912837238, reproducing 8-34 to integers; current round0/table inputs give 8.839220667997742-36.004390852427115 (9-36). The denominators are different (python3 S/claims/audit_claims.py; S/claims/sa13_claim_arithmetic.json).

Figure 9d costs below are computed as k times the unrounded matched sum/sample quotient or the Terms decoder constant. Coverage values are in the preceding table.

| Arm | k | GPU-seconds per problem |
|---|---:|---:|
| qwen | 1 | 0.5528434782608695652173913043 |
| qwen | 4 | 2.211373913043478260869565217 |
| qwen | 16 | 8.845495652173913043478260869 |
| qwen | 100 | 55.28434782608695652173913043 |
| decoder | 1 | 0.00437 |
| decoder | 4 | 0.01748 |
| decoder | 16 | 0.06992 |
| decoder | 100 | 0.43700 |
| decoder | 1000 | 4.37000 |

Figure 9a raw recount: ctrl 100 problems x1,000 samples has zero hits; the same 100 uids with their own statements have 355 hits in 12 problems. All held rows have 108/1,861 problems with a hit, giving 0.05803331542181623 pass@1000 at seed 0. The novelty table has 5,779 held unique-hit records: 2,016 novel (similarity <=0.60), 3,482 related (>0.60 to0.90), 281 copy (>0.90); shares 0.34884928188267866, 0.6025263886485551, 0.04862432946876622. These reproduce 35%,60%,4.9% at the specified display tolerances (python3 S/claims/audit_claims.py; R/results/gate29/verdicts_s0.jsonl and novelty_hits_s0_v2.json).

Figure 9b independent equal-weight pass@100 means and sample SD over three seeds:

| Arm | Mean | SD (ddof 1) |
|---|---:|---:|
| r0 | 0.08431708645652022 | 0.0007503455636676704 |
| rscale_f0.0625 | 0.0013192722623749731 | 0.0009566463437781301 |
| rscale_f0.125 | 0.006151023249733846 | 0.001055846245013851 |
| rscale_f0.25 | 0.018727437241710138 | 0.0070050493723687185 |
| rscale_f0.5 | 0.029707730185362557 | 0.002879913007807388 |
| rscale_size_large_f0.25 | 0.02249252991796988 | 0.005097246427841941 |
| rscale_size_large_f1 | 0.09282532028885725 | 0.007050672856088961 |
| rscale_size_small_f0.25 | 0.005204539836195624 | 0.001481404246964854 |
| rscale_size_small_f1 | 0.03280000325532665 | 0.008137930962407558 |

Training token counts parsed from partB_training_counts.json are 1,276,104 /4,234,899 /6,857,479 /11,880,776 /21,750,629. Both frozen scaling tables agree with the recomputed means/SD (maximum discrepancy 1.3877787807814457e-17). A5 verdicts.csv:13-14 and report.md:192-202 agree at their displayed precision; no inherited training procedure was reopened.

The independent programs.csv.gz reconstruction checks all seven table generators, all three pass@k and mean GPU-s/new-token cells, not merely five cells. Every lineage has 1,861 held-out problems x16 programs, pooled across 8 samples at0.6 and8 at1.0. Maximum 35-cell metric/cost discrepancy is 8.881784197001252e-16; p8_llm_compare.py then regenerates the full JSON exactly. Its temperature metadata field is 1.0 although these metrics pool both temperatures, a metadata qualification separate from the numerical pass (S/frontier/results.json).

## Section 5/7 sentence-level number register (F1-CL-1)

| LLM_COMPARISON.md line | Checked quantities and independent source | Result |
|---|---|---|
| 43,45 | Date/model/job identifiers from frozen history and run metadata;460x16 requests;8000 max_tokens;effort low;1000 resamples/seed0 from source/constants and independent bootstrap | Match; actual request bodies not retained |
| 45 | 5111152 input each;5349914/5380167 output; output means726.8904891304348/731.0016304347826; historical400 assumption in ledger72 | About730 matches;400 explicitly acknowledged low |
| 45 | Prices1/5 and2/10 reconstructed from gate23; individual costs31.860722/64.023974; two calibration batches | Individual amounts match; combined95.02 fails against96.021431 |
| 47-52 | All4 table rows: k1/16, population/equal point estimates and95% intervals | Match independent raw-verdict calculation and displayed rounding |
| 54 | 385/387 of460;population pass16 .78-.79 vs tableQwen.246 and decoder.0219; inherited27.6M | Match; decoder3-seed aggregation not repeated here |
| 54 | Frontier pass1 about.70;about9x tableQwen and130x decoder; USD/hit .0057/.0114 | Exact ratios about8.87-8.95 and128.88-130.00 support wording; exact USD/hit .005670176543869016/.011420616125579736 |
| 54 | low effort,16 samples,undisclosed frontier training compute | Explicitly stated; no training number |
| 62 | Table .6/1.0,1024,1861 vs matched .8,.95,512,460x100;4GPUs;job times7.26/.43hours | Match raw table/task/sacct; token truncation unit discrepancy gradedSA2 |
| 62 | 52=4x13;46000;100peruid;noempty;45298distinct;42902compiled;6370hits13.8% | Counts match; distinct/compiled denominator omitted; absent failed directory qualified above |
| 64-69 | All4 rows k1/4/16/100, both weightings and95% intervals | Match independent computation |
| 71 | 207/460 at100;table .078/.246;within.001 at1;gap.021 at16 | Counts/table/gap match;within.001 fails unrounded |
| 71 | .553GPU-s,25430.8/46000,193tokens vs table1.189/1024limit;7.18vs.811;ratio8.9;historical8-34 | Match at displayed precision with stated designs |
| 71 | 4.37/1000/.066;2.21/4/.153;8.85/16/.225;ratio2.3 | Numeric points match; actual compared budgets differ |
| 71 | Factorabout2;A5equal .0843 vs population comparison | Ratios2.0611483260393797 decoderpass100 and2.0103157518921764 Qwenpass1 support statement |

Tables explicitly label population/equal weights. Narrative raw sample hit rates are explicitly distinguished from population pass@1. Wall-clock/token sums have no stratum weighting. Other than the uniqueness and three-seed aggregation omissions above, no missing scoped population/weighting label was found in sections5/7.

## Consistency across documents (F1-CL-2)

Each case with two scoped values is retained below, including explained differences. Matching repeated frontier pass@k values are also recorded; agreeing copies were not used as numerical verification.

| Quantity | Appearances | Check |
|---|---|---|
| Model-side GPU-hours | MESSAGE_BY_FIGURE:5,36,41 says61 for whole/every model result including scaling; ledger subset60.91 plus scaling38.90=99.81; items:33 calls100 | Scope wording inconsistent; no100/exclusion statement in five named documents |
| P1 table GPU-hours | MESSAGE:5,36 says1955; gate-label ledger1954.80; allP1prefix1973.40 |1955 correct rounded gate subset;1973.40 includes18.60 otherP1hours |
| Comparison status | MESSAGE:45 says runs are running; LLM:3,45,62 and ledger:72-74 record completed runs | Stale status at freeze |
| Pool ceiling | HEADLINES:28 says37%; OUTLINE:138 repeats37% as a historical pointer; gate21_tables.md:6 pool8 .364 (677/1861),:210 pool112 .618 (1150/1861) | Different pool sizes;37% is not the112-program ceiling and .364 rounds36%, not37%, at nearest integer. Gate21 values are parsed consistency-only |
| Per-sample advantage | MESSAGE:30 and LLM:22 about270x tableQwen; matched126.5088050940205x from LLM:71 | Table exact272.04424308674874x; printed1.189/.0044 gives270.227..., so270 is approximate. Matched is another design |
| Per-hit range | MESSAGE:30/LLM:23 current9-36; LLM:71/gate29report:35 old8-34; matched8.856650329609508 | Different decoder/cost inputs, explicitly distinguished inLLM:71; not an unexplained same-experiment conflict |
| Qwen7B pass1/4/16 | LLM:16 table .07831810854379366/.15628162809785592/.246104245029554 vsLLM:66-68 matched .07698417517463729/.1526718021596385/.2249435881845579; MESSAGE:30 table.246 | Different sampler/population explained;within.001 claim still fails |
| Decoder pass100 | LLM:19 population .04090782084496586 vsHEADLINES:20 andMESSAGE:26 scalingequal .08431708645652022 | LLM:71 explains two weights; headline/scaling summaries omit weighting |
| Decoder pass1000 | LLM:7 gate29 .05803331542181623 vs round0 .06615618842915996 | Different arms/training data explicitly identified |
| Frontier passk | LLM:49-52,fig9 table and independent results agree; HEADLINES:14 judgefirstcall .836/.845 | Judge success is a different quantity from generator pass1 .6946/.7006; no numerical conflict |
| Frontier dollars | LLM:45/ledger:72 individual31.86/64.02 and combined95.02 vs rawtoken96.021431 inclcal | Copied combined total agrees but is arithmetically wrong; cumulative ledger inherits it, not independently total-audited here |
| Qwen sample cost | LLM:71 .553 matched vs1.189 table | Explicitly different batching/limits; both reproduce |
| Busy/billed/verification hours | Ledger:73 busy7.06 vsbilled7.26; ledger:74 aggregate.88 vsrawjob.8866666666666667 | Different definitions/individual rounding; within specified hour tolerance |
| Qwen training FLOPs | MESSAGE:37/LLM:28 2.5e23 vs fig9:83 2.51315344896e23 for7B;32B card32.5B vsfile32.763876352B |7B agrees at stated precision;32B conditionalFLOPs1.0725e24 vs1.081207919616e24, knownissue6 discloses source difference |

Ledger row inclusions/exclusions are explicit here:

| Sum | Included ledger lines | GPU-hours |
|---|---|---:|
| P1_gates1to7 | 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 42 | 1954.80 |
| P1_all | 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 23, 42 | 1973.40 |
| P2to7 | 21, 22, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 35, 36, 37, 38, 39, 40, 43, 44, 45, 48, 49, 50, 51, 52, 53, 54 | 60.91 |
| decoder_scaling | 68, 69 | 38.90 |
| P8gate31 | 58, 59, 61, 62, 63, 64, 65, 66, 67, 68, 69 | 1042.80 |

P1 gates exclude calibration lines2-4, lineage screen5 and audit23 (split-v2 line20 is zero); allP1 includes these. P2-P7 includes GPU-hour units only, excluding API dollars46-47 and audit-labelled34/41/57/60. Scaling is lines68-69:24.76+14.14=38.90. P2-P7+scaling=99.81. P8gate31=1042.80 includes scaling; excluding scaling gives1003.90. Gate30, audit rows and P8internalcheck72-74 are outside those selected subsets. No round or titration procedure is re-audited by this accounting.

## Unfavourable results and disclosure (F1-CL-4)

The six comparisons named by the item are all stated plainly and quantitatively in LLM_COMPARISON, in the same coverage/cost units as favourable comparisons. F1-CL-4 therefore passes for those six checks assessed across the write-up. HEADLINES contains neither the new favourable nor unfavourable generator comparisons; this is recorded rather than treating silence as equivalent disclosure.

| Result unfavourable to the relevant comparison/claim | Verified result | Disclosure |
|---|---|---|
| Decoder lower problem coverage per measured budget | Qwen4: .1526718021596385 at2.211373913043478...GPU-s vsdecoder1000:.06615618842915996 at4.37;ratio2.3077478582841793 | LLM:24,71 states generator ahead, same coverage/cost terms; HEADLINES omits comparison |
| Frontier coverage far exceeds decoder | Populationpass16 Sonnet .7829500268672757/Opus .7915215833781121 vsdecoder .021929194252505675 | LLM:54 explicitly states .78-.79 vs .0219 |
| Matched Qwen sampler lower pass16 | .2249435881845579 vs table .246104245029554 | LLM:71 says matchedsampler weaker and gives both values/gap |
| Weighting materially changes estimates | Equal/pop ratios2.0611483260393797 decoderpass100 and2.0103157518921764 Qwenpass1 | LLM:71 explicitly factorabout2 and labels weights; HEADLINES scalingnumber omits weight |
| Frontier measured only at low effort/16 samples | Counts/settings as verified; other effort not measured here | LLM:45,54 explicitly low,16 and no reasoning-setting trial |
| Decoder advantage is sample/hit cost, not problem coverage | Matchedcost/hit ratio8.856650329609508 but lower decodercoverage above | LLM:23-24,71 states both in their actual units |
| Decoder successes concentrate in easy problems | Independent stratum cells inverdicts.csv; no unsolved hits | LLM:24;HEADLINES:20 states hardonehitonecell/unsolvednone |
| Frontier output/cost above forecast | Outputmeansabout729 vsassumed400;Opus64.023974 exceeds prior40upperestimate | LLM:45 acknowledges400low;ledger:72 notesabout24USDoverupperestimate |
| Matched prompt/output truncation | 500flags/5problems;4143budgetflags;actual1500tokenIDs | Items knownissue3:28 discloses flags/limit but wrong characterunit; absent fromLLM5/7 andHEADLINES |
| Refusal/non-code and extraction discrepancy | OneOpusrefusal;149last-block-rule differences | Itemsknownissue5:30 statesrefusal;LLM/HEADLINES omit it;first-vs-last discrepancy not disclosed before this audit |
| Numerical agreement/cost statements fail | Pass1gap .0013339333691563676 > .001;combinedcost96.021431 vs95.02 | LLM:45,71 contains erroneous claims; not disclosed there as discrepancies |
| External training input unavailable | Qwen5.5e12 tokens lacks permitted source;frontier computeundisclosed | LLM:28 identifies externalreport;LLM:54 explicitly nofrontierFLOPspoint |

These entries describe measurements and text, not opinions about significance. No scientific interpretation or improvement proposal is included.

## Known limits, missing inputs and inherited legs

Text-presence checks: factor-two weighting difference (LLM:71); mixed matched7B/table1.5B+32B (LLM:7,62;items:27); truncation/fiveproblems (items:28, but unit failsSA2); matched/table cost difference (LLM:71); estimated prices and loweffort (LLM:45,54;ledger:72); undisclosed frontier training compute/noFLOPs point (LLM:54); external Qwen5.5T source (LLM:28;items:17,68). These limits are accepted as stated where the text is accurate; no external report or market/API price was substituted from memory or the web.

Missing inputs: the Qwen technical report is required to verify5.5T tokens, so that input is NOT AVAILABLE withinSA15. No invoice is supplied, so estimated costs cannot be certified as invoiced amounts. No full transmitted frontier request bodies are retained, so settings have code/log support rather than complete payload evidence. The matched failed/ directory and historical Leg0 per-test letters are not supplied; their narrower verification limits are stated above. These do not prevent the supplied run-completeness or class checks.

**Leg 2 — not applicable.** The comparison runs use no study training data; decoder A leakage legs are inherited from A4/A5 and not reopened.

**Leg 3 — not applicable.** The requested pass@k estimates do not depend on a leakage filter here; no filtered estimate is defined or produced.

History: frozen-path git log reports frontier verdicts/comparison script at1418425 (2026-12-01 08:53:39+0100), matched data/Terms/figure script at82ea7e3 (14:20:24), final exact-parameter regeneration atb98d6fd (14:21:44). git merge-base --is-ancestor1418425 82ea7e3 exits0. Qwen harness code itself predates frontier verdicts; ordering here concerns matched data artifacts. Items:87 explicitly discloses that numbers preceded frozen definitions, which were not pre-registered. This disclosed order is not a failure. FREEZE_followup1.md is only a three-line placeholder; tag/history, not that placeholder, establish the inspected freeze.

Additional reader-relevant descriptions: global uniqueness differs from the per-problem sums; actual compared inference budgets differ; the pooled-temperature table JSON labels temperature1.0; matching Figure9-script output does not independently validate its hardcoded frontier token/byte inputs, which this audit separately parsed. The original API invoice and external Qwen training-token source remain outside the supplied evidence. These are descriptions; no opinion is offered.

## Appendix A: every last-block extraction difference

For each arm, response line is in B/fu1/frontier/full_claude-ARM-5-5/results.jsonl; generation line is in its gen_frontier_claude-ARM-5-5_s0_0.jsonl. Response ID maps to uid/draw in requests.json. These are differences in program strings, not measured differences in pass rates.

| Arm | Response ID | Response line | Generation line | Draw |
|---|---|---:|---:|---:|
| sonnet | r000176 | 2099 | 12 | 0 |
| sonnet | r000187 | 1433 | 12 | 11 |
| sonnet | r000674 | 6115 | 43 | 2 |
| sonnet | r000676 | 2746 | 43 | 4 |
| sonnet | r000685 | 1211 | 43 | 13 |
| sonnet | r000686 | 6378 | 43 | 14 |
| sonnet | r001301 | 6161 | 82 | 5 |
| sonnet | r001303 | 5765 | 82 | 7 |
| sonnet | r001306 | 5540 | 82 | 10 |
| sonnet | r001307 | 5489 | 82 | 11 |
| sonnet | r001310 | 3948 | 82 | 14 |
| sonnet | r001507 | 4649 | 95 | 3 |
| sonnet | r001736 | 4448 | 109 | 8 |
| sonnet | r002112 | 7286 | 133 | 0 |
| sonnet | r002119 | 2936 | 133 | 7 |
| sonnet | r002121 | 1808 | 133 | 9 |
| sonnet | r002127 | 3025 | 133 | 15 |
| sonnet | r002626 | 136 | 165 | 2 |
| sonnet | r002646 | 3645 | 166 | 6 |
| sonnet | r003540 | 2894 | 222 | 4 |
| sonnet | r003544 | 4945 | 222 | 8 |
| sonnet | r003545 | 6337 | 222 | 9 |
| sonnet | r003547 | 6629 | 222 | 11 |
| sonnet | r003549 | 6698 | 222 | 13 |
| sonnet | r003575 | 3121 | 224 | 7 |
| sonnet | r003582 | 117 | 224 | 14 |
| sonnet | r003588 | 652 | 225 | 4 |
| sonnet | r003605 | 1738 | 226 | 5 |
| sonnet | r003636 | 5737 | 228 | 4 |
| sonnet | r003637 | 3600 | 228 | 5 |
| sonnet | r003644 | 1820 | 228 | 12 |
| sonnet | r003750 | 2952 | 235 | 6 |
| sonnet | r003853 | 7135 | 241 | 13 |
| sonnet | r003888 | 1407 | 244 | 0 |
| sonnet | r004154 | 1141 | 260 | 10 |
| sonnet | r004246 | 2507 | 266 | 6 |
| sonnet | r004247 | 4098 | 266 | 7 |
| sonnet | r004251 | 1576 | 266 | 11 |
| sonnet | r004273 | 1605 | 268 | 1 |
| sonnet | r004280 | 4868 | 268 | 8 |
| sonnet | r004544 | 999 | 285 | 0 |
| sonnet | r004546 | 1094 | 285 | 2 |
| sonnet | r004548 | 5615 | 285 | 4 |
| sonnet | r004549 | 4537 | 285 | 5 |
| sonnet | r004550 | 1320 | 285 | 6 |
| sonnet | r004551 | 6464 | 285 | 7 |
| sonnet | r004552 | 2402 | 285 | 8 |
| sonnet | r004553 | 7046 | 285 | 9 |
| sonnet | r004557 | 6838 | 285 | 13 |
| sonnet | r004559 | 4918 | 285 | 15 |
| sonnet | r004620 | 6124 | 289 | 12 |
| sonnet | r004931 | 2362 | 309 | 3 |
| sonnet | r004932 | 6237 | 309 | 4 |
| sonnet | r004935 | 2228 | 309 | 7 |
| sonnet | r004937 | 4593 | 309 | 9 |
| sonnet | r004942 | 2446 | 309 | 14 |
| sonnet | r005000 | 6558 | 313 | 8 |
| sonnet | r005009 | 4140 | 314 | 1 |
| sonnet | r005015 | 6620 | 314 | 7 |
| sonnet | r005019 | 3988 | 314 | 11 |
| sonnet | r005152 | 6247 | 323 | 0 |
| sonnet | r005271 | 3139 | 330 | 7 |
| sonnet | r005273 | 5400 | 330 | 9 |
| sonnet | r005275 | 6521 | 330 | 11 |
| sonnet | r005472 | 3653 | 343 | 0 |
| sonnet | r005476 | 5959 | 343 | 4 |
| sonnet | r005478 | 2312 | 343 | 6 |
| sonnet | r005484 | 5056 | 343 | 12 |
| sonnet | r005719 | 5267 | 358 | 7 |
| sonnet | r005763 | 2364 | 361 | 3 |
| sonnet | r005768 | 7000 | 361 | 8 |
| sonnet | r005770 | 5356 | 361 | 10 |
| sonnet | r006000 | 365 | 376 | 0 |
| sonnet | r006001 | 2134 | 376 | 1 |
| sonnet | r006003 | 2 | 376 | 3 |
| sonnet | r006004 | 2401 | 376 | 4 |
| sonnet | r006005 | 3026 | 376 | 5 |
| sonnet | r006007 | 1481 | 376 | 7 |
| sonnet | r006008 | 730 | 376 | 8 |
| sonnet | r006009 | 5330 | 376 | 9 |
| sonnet | r006012 | 965 | 376 | 12 |
| sonnet | r006013 | 5439 | 376 | 13 |
| sonnet | r006014 | 6306 | 376 | 14 |
| sonnet | r006015 | 1194 | 376 | 15 |
| sonnet | r006136 | 2085 | 384 | 8 |
| sonnet | r006237 | 998 | 390 | 13 |
| sonnet | r006305 | 1967 | 395 | 1 |
| sonnet | r006307 | 3917 | 395 | 3 |
| sonnet | r006308 | 674 | 395 | 4 |
| sonnet | r006309 | 312 | 395 | 5 |
| sonnet | r006326 | 5559 | 396 | 6 |
| sonnet | r006327 | 3806 | 396 | 7 |
| sonnet | r006457 | 4194 | 404 | 9 |
| sonnet | r006593 | 849 | 413 | 1 |
| sonnet | r006596 | 3912 | 413 | 4 |
| sonnet | r006597 | 3924 | 413 | 5 |
| sonnet | r006604 | 1390 | 413 | 12 |
| sonnet | r006605 | 4557 | 413 | 13 |
| sonnet | r006606 | 6734 | 413 | 14 |
| sonnet | r006618 | 5929 | 414 | 10 |
| sonnet | r006904 | 6797 | 432 | 8 |
| sonnet | r006908 | 2729 | 432 | 12 |
| sonnet | r006910 | 1577 | 432 | 14 |
| sonnet | r007028 | 7182 | 440 | 4 |
| sonnet | r007137 | 1910 | 447 | 1 |
| sonnet | r007149 | 1919 | 447 | 13 |
| opus | r000226 | 5793 | 15 | 2 |
| opus | r000804 | 6549 | 51 | 4 |
| opus | r000806 | 4282 | 51 | 6 |
| opus | r002644 | 3772 | 166 | 4 |
| opus | r003265 | 5910 | 205 | 1 |
| opus | r003269 | 1754 | 205 | 5 |
| opus | r003599 | 6115 | 225 | 15 |
| opus | r004273 | 2960 | 268 | 1 |
| opus | r004285 | 2288 | 268 | 13 |
| opus | r004286 | 1421 | 268 | 14 |
| opus | r004390 | 3727 | 275 | 6 |
| opus | r004545 | 659 | 285 | 1 |
| opus | r004551 | 7286 | 285 | 7 |
| opus | r004555 | 5442 | 285 | 11 |
| opus | r004556 | 7108 | 285 | 12 |
| opus | r004557 | 5734 | 285 | 13 |
| opus | r004586 | 502 | 287 | 10 |
| opus | r004591 | 4708 | 287 | 15 |
| opus | r004790 | 3927 | 300 | 6 |
| opus | r005015 | 6971 | 314 | 7 |
| opus | r005358 | 5808 | 335 | 14 |
| opus | r005485 | 6585 | 343 | 13 |
| opus | r005781 | 2083 | 362 | 5 |
| opus | r005783 | 1386 | 362 | 7 |
| opus | r005784 | 3038 | 362 | 8 |
| opus | r005900 | 140 | 369 | 12 |
| opus | r005904 | 3871 | 370 | 0 |
| opus | r006006 | 3605 | 376 | 6 |
| opus | r006012 | 579 | 376 | 12 |
| opus | r006021 | 311 | 377 | 5 |
| opus | r006051 | 3534 | 379 | 3 |
| opus | r006191 | 413 | 387 | 15 |
| opus | r006313 | 536 | 395 | 9 |
| opus | r006318 | 3754 | 395 | 14 |
| opus | r006474 | 3715 | 405 | 10 |
| opus | r006484 | 1862 | 406 | 4 |
| opus | r006498 | 5818 | 407 | 2 |
| opus | r006501 | 5318 | 407 | 5 |
| opus | r006604 | 6529 | 413 | 12 |
| opus | r006698 | 3294 | 419 | 10 |
| opus | r006699 | 2406 | 419 | 11 |
| opus | r007168 | 1949 | 449 | 0 |
| opus | r007177 | 6815 | 449 | 9 |

## Appendix B: all nonzero differential metric differences

Exact integer/combination arithmetic and the committed product form have the following machine-precision differences. Every other compared Figure9 scalar is identical. All lie below1e-9; no discrepancy was removed by rounding.

| Field | Independent | Committed | Absolute difference |
|---|---:|---:|---:|
| arms/sonnet-5.5/pass@1_population/value | 0.6946038756045138 | 0.6946038756045136 | 1.1102230246251565e-16 |
| arms/sonnet-5.5/pass@4_equal/value | 0.822165293040293 | 0.8221652930402931 | 1.1102230246251565e-16 |
| arms/opus-5.5/pass@1_population/value | 0.7006209699086513 | 0.7006209699086514 | 1.1102230246251565e-16 |
| arms/opus-5.5/pass@16_population/value | 0.7915215833781122 | 0.7915215833781121 | 1.1102230246251565e-16 |
| arms/opus-5.5/pass@16_equal/value | 0.8470833333333333 | 0.8470833333333334 | 1.1102230246251565e-16 |
| arms/qwen2.5-coder-7b-matched/pass@4_by_stratum/hard | 0.02166258418393912 | 0.021662584183939123 | 3.469446951953614e-18 |
| arms/qwen2.5-coder-7b-matched/pass@16_by_stratum/medium | 0.47307288987024204 | 0.47307288987024215 | 1.1102230246251565e-16 |
| arms/qwen2.5-coder-7b-matched/pass@16_by_stratum/hard | 0.06995326421067513 | 0.06995326421067515 | 1.3877787807814457e-17 |
| arms/qwen2.5-coder-7b-matched/pass@16_by_stratum/unsolved | 0.004000000000000001 | 0.0040000000000000036 | 2.6020852139652106e-18 |
| arms/qwen2.5-coder-7b-matched/pass@16_population/value | 0.2249435881845579 | 0.22494358818455792 | 2.7755575615628914e-17 |
| arms/qwen2.5-coder-7b-matched/pass@16_population/hi | 0.24357903711428855 | 0.24357903711428858 | 2.7755575615628914e-17 |
| arms/qwen2.5-coder-7b-matched/pass@100_equal/value | 0.47250000000000003 | 0.4725 | 5.551115123125783e-17 |
| arms/decoder-A-27.6M-r0/seeds/0/pass@4_by_stratum/easy | 0.09941193761573225 | 0.09941193761573226 | 1.3877787807814457e-17 |
| arms/decoder-A-27.6M-r0/seeds/0/pass@4_by_stratum/medium | 0.0032202127249308884 | 0.0032202127249308875 | 8.673617379884035e-19 |
| arms/decoder-A-27.6M-r0/seeds/0/pass@4_population/lo | 0.006899685938039946 | 0.006899685938039948 | 1.734723475976807e-18 |
| arms/decoder-A-27.6M-r0/seeds/0/pass@4_equal/value | 0.025658037585165785 | 0.02565803758516579 | 3.469446951953614e-18 |
| arms/decoder-A-27.6M-r0/seeds/0/pass@4_equal/lo | 0.015085560878682545 | 0.015085560878682546 | 1.734723475976807e-18 |
| arms/decoder-A-27.6M-r0/seeds/0/pass@4_equal/hi | 0.03865679403954107 | 0.03865679403954106 | 1.3877787807814457e-17 |
| arms/decoder-A-27.6M-r0/seeds/0/pass@16_population/lo | 0.015124697636434805 | 0.015124697636434807 | 1.734723475976807e-18 |
| arms/decoder-A-27.6M-r0/seeds/0/pass@16_equal/hi | 0.06372231678278269 | 0.0637223167827827 | 1.3877787807814457e-17 |
| arms/decoder-A-27.6M-r0/seeds/0/pass@100_by_stratum/easy | 0.29238221311345475 | 0.2923822131134547 | 5.551115123125783e-17 |
| arms/decoder-A-27.6M-r0/seeds/0/pass@100_population/lo | 0.03065803225703655 | 0.030658032257036547 | 3.469446951953614e-18 |
| arms/decoder-A-27.6M-r0/seeds/0/pass@100_equal/value | 0.08413879631808446 | 0.08413879631808444 | 2.7755575615628914e-17 |
| arms/decoder-A-27.6M-r0/seeds/0/pass@100_equal/hi | 0.10727595143724011 | 0.10727595143724013 | 1.3877787807814457e-17 |
| arms/decoder-A-27.6M-r0/seeds/1/pass@4_by_stratum/medium | 0.0030954233860314827 | 0.0030954233860314836 | 8.673617379884035e-19 |
| arms/decoder-A-27.6M-r0/seeds/1/pass@4_by_stratum/hard | 6.656656656656619e-05 | 6.656656656656527e-05 | 9.215718466126788e-19 |
| arms/decoder-A-27.6M-r0/seeds/1/pass@16_by_stratum/easy | 0.17403673659167487 | 0.17403673659167493 | 5.551115123125783e-17 |
| arms/decoder-A-27.6M-r0/seeds/1/pass@16_by_stratum/medium | 0.010974148906191078 | 0.010974148906191087 | 8.673617379884035e-18 |
| arms/decoder-A-27.6M-r0/seeds/1/pass@16_by_stratum/hard | 0.00026466466466466463 | 0.00026466466466466647 | 1.8431436932253575e-18 |
| arms/decoder-A-27.6M-r0/seeds/1/pass@16_population/value | 0.021510903760327063 | 0.02151090376032707 | 6.938893903907228e-18 |
| arms/decoder-A-27.6M-r0/seeds/1/pass@16_population/lo | 0.01429485884161998 | 0.014294858841619986 | 6.938893903907228e-18 |
| arms/decoder-A-27.6M-r0/seeds/1/pass@16_population/hi | 0.029175639757638656 | 0.029175639757638663 | 6.938893903907228e-18 |
| arms/decoder-A-27.6M-r0/seeds/1/pass@16_equal/value | 0.04631888754063265 | 0.04631888754063267 | 1.3877787807814457e-17 |
| arms/decoder-A-27.6M-r0/seeds/1/pass@16_equal/lo | 0.03061217551937508 | 0.030612175519375083 | 3.469446951953614e-18 |
| arms/decoder-A-27.6M-r0/seeds/1/pass@100_by_stratum/hard | 0.0015840840840840836 | 0.0015840840840840873 | 3.686287386450715e-18 |
| arms/decoder-A-27.6M-r0/seeds/1/pass@100_equal/hi | 0.10559925357530991 | 0.10559925357530993 | 1.3877787807814457e-17 |
| arms/decoder-A-27.6M-r0/seeds/2/pass@4_by_stratum/medium | 0.00498678716786909 | 0.004986787167869087 | 2.6020852139652106e-18 |
| arms/decoder-A-27.6M-r0/seeds/2/pass@4_population/value | 0.011265616120491127 | 0.011265616120491125 | 1.734723475976807e-18 |
| arms/decoder-A-27.6M-r0/seeds/2/pass@4_population/lo | 0.006741783175530956 | 0.006741783175530958 | 1.734723475976807e-18 |
| arms/decoder-A-27.6M-r0/seeds/2/pass@16_by_stratum/easy | 0.17691781033014523 | 0.17691781033014525 | 2.7755575615628914e-17 |
| arms/decoder-A-27.6M-r0/seeds/2/pass@16_by_stratum/medium | 0.014535091876932967 | 0.014535091876932969 | 1.734723475976807e-18 |
| arms/decoder-A-27.6M-r0/seeds/2/pass@16_population/value | 0.02244999873554235 | 0.022449998735542355 | 3.469446951953614e-18 |
| arms/decoder-A-27.6M-r0/seeds/2/pass@16_population/lo | 0.015359796774029688 | 0.015359796774029691 | 3.469446951953614e-18 |
| arms/decoder-A-27.6M-r0/seeds/2/pass@16_equal/value | 0.04786322555176955 | 0.047863225551769556 | 6.938893903907228e-18 |
| arms/decoder-A-27.6M-r0/seeds/2/pass@16_equal/hi | 0.06429134948039547 | 0.0642913494803955 | 2.7755575615628914e-17 |
| arms/decoder-A-27.6M-r0/seeds/2/pass@100_population/lo | 0.030749591516002837 | 0.03074959151600284 | 3.469446951953614e-18 |
| arms/decoder-A-27.6M-r0/seeds/2/pass@100_equal/lo | 0.06439403752499058 | 0.06439403752499057 | 1.3877787807814457e-17 |
| arms/decoder-A-27.6M-r0/seeds/2/pass@100_equal/hi | 0.10591834017599833 | 0.10591834017599835 | 2.7755575615628914e-17 |
| partB_size_axis.json/rscale_f0.25/pass@100_sd | 0.0070050493723687185 | 0.007005049372368718 | 8.673617379884035e-19 |
| partB_size_axis.json/rscale_size_large_f0.25/pass@100_sd | 0.005097246427841941 | 0.005097246427841937 | 4.336808689942018e-18 |
| partB_size_axis.json/rscale_size_small_f1/pass@100_sd | 0.008137930962407558 | 0.008137930962407561 | 3.469446951953614e-18 |
| partB_size_axis.json/r0/pass@100 | 0.08431708645652022 | 0.08431708645652021 | 1.3877787807814457e-17 |
| partB_size_axis.json/r0/pass@100_sd | 0.0007503455636676704 | 0.0007503455636676738 | 3.3610267347050637e-18 |
| partB_size_axis.json/rscale_size_large_f1/pass@100 | 0.09282532028885725 | 0.09282532028885726 | 1.3877787807814457e-17 |
| partB_size_axis.json/rscale_size_large_f1/pass@100_sd | 0.007050672856088961 | 0.007050672856088955 | 6.071532165918825e-18 |
| partB_size_axis.json/rscale_f0.0625/pass@100_sd | 0.0009566463437781301 | 0.0009566463437781303 | 2.168404344971009e-19 |
| partB_size_axis.json/rscale_f0.125/pass@100 | 0.006151023249733846 | 0.006151023249733847 | 8.673617379884035e-19 |
| partB_size_axis.json/rscale_f0.125/pass@100_sd | 0.001055846245013851 | 0.00105584624501385 | 1.0842021724855044e-18 |
| partB_size_axis.json/rscale_f0.5/pass@100 | 0.029707730185362557 | 0.02970773018536256 | 3.469446951953614e-18 |
| partB_size_axis.json/rscale_f0.5/pass@100_sd | 0.002879913007807388 | 0.0028799130078073863 | 1.734723475976807e-18 |
| partB_decoder_scaling.json/rscale_f0.0625/pass@100_sd | 0.0009566463437781301 | 0.0009566463437781303 | 2.168404344971009e-19 |
| partB_decoder_scaling.json/rscale_f0.125/pass@100 | 0.006151023249733846 | 0.006151023249733847 | 8.673617379884035e-19 |
| partB_decoder_scaling.json/rscale_f0.125/pass@100_sd | 0.001055846245013851 | 0.00105584624501385 | 1.0842021724855044e-18 |
| partB_decoder_scaling.json/rscale_f0.25/pass@100_sd | 0.0070050493723687185 | 0.007005049372368718 | 8.673617379884035e-19 |
| partB_decoder_scaling.json/rscale_f0.5/pass@100 | 0.029707730185362557 | 0.02970773018536256 | 3.469446951953614e-18 |
| partB_decoder_scaling.json/rscale_f0.5/pass@100_sd | 0.002879913007807388 | 0.0028799130078073863 | 1.734723475976807e-18 |
| partB_decoder_scaling.json/r0/pass@100 | 0.08431708645652022 | 0.08431708645652021 | 1.3877787807814457e-17 |
| partB_decoder_scaling.json/r0/pass@100_sd | 0.0007503455636676704 | 0.0007503455636676738 | 3.3610267347050637e-18 |
| table/deepseek67b/pass@4 | 0.1502161191844158 | 0.15021611918441583 | 2.7755575615628914e-17 |
| table/deepseek67b/gpu_s_per_sample | 1.1881920472864052 | 1.1881920472864054 | 2.220446049250313e-16 |
| table/qwen32b/gpu_s_per_sample | 3.7531184578183776 | 3.7531184578183767 | 8.881784197001252e-16 |
| table/yicoder9b/pass@4 | 0.23115541095121966 | 0.2311554109512197 | 2.7755575615628914e-17 |

## Reproduction commands

Audit reproduction commands (S is the absolute scratch directory defined above; the Docker command was issued directly and preserved in run_leg0.sh for reproduction):

```sh
python3 S/custody_check.py
python3 S/independent_metrics.py
python3 S/qwen/audit_qwen.py
python3 S/qwen/check_sample.py
sh S/qwen/run_leg0.sh
python3 S/leg0_independent.py
python3 S/frontier/check_frontier.py
python3 S/claims/audit_claims.py
python3 S/supplement.py
```

Committed second checks used absolute supplied paths as these arguments specify (outputs only in S):

```text
python3 R/scripts/gate31/p8_fig9_numbers.py B/tables R/results/gate31/scaling/E_strata.json R/results/gate31/scaling B/fu1/qwen_match B/fu1/frontier/verdicts B/p8scaling/verdicts S/rerun_fig9
python3 R/scripts/gate31/p8_frontier_compare.py B/tables R/results/gate31/scaling/E_strata.json S/rerun_frontier.json sonnet=B/fu1/frontier/verdicts/sonnet/verdicts_s0.jsonl opus=B/fu1/frontier/verdicts/opus/verdicts_s0.jsonl qwen7b_matched=B/fu1/qwen_match/verdicts_qwen7b_s0.jsonl
python3 R/scripts/gate31/p8_llm_compare.py B/tables B/p8scaling/verdicts R/results/gate31/scaling/partB_training_counts.json R/results/gate31/scaling/E_strata.json S/rerun_llm.json
git -C S/history.git bundle verify BASE/repo.bundle
git -C S/history.git log audit-A5-followup1-frozen --format="%h %ai %s" -- audit/A5/followup1/items_followup1.md scripts/gate31/p8_fig9_numbers.py results/gate31/scaling/frontier_comparison.json scripts/gate31/p8_frontier_compare.py results/gate31/qwen_match
```

The two handoff files are verdicts.csv and this report.md. Scratch evidence supports reproducibility and does not alter the supplied materials.
