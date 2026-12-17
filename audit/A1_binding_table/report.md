**A1 audit of package P1, gates1–7, split v2.** This report verifies retained numerical evidence and procedures. No repository or bundle program was executed. All Leg0 work is NOT AVAILABLE: "Leg 0 deferred to a Linux container". No external data, model downloads, later commits, or directories named `pilot` or `withheld` were used. There is no assessment of scientific importance or recommendation to alter the study.

The repository HEAD and dereferenced `audit-A1-frozen` tag both resolve to `f059ed72701d3d4ede9df2d82f183a720c2f53c4` (`git -C repo rev-parse HEAD` and `git -C repo rev-parse 'audit-A1-frozen^{commit}'`). The tag object itself has a different hash because it is annotated. The sole pre-existing untracked Icon file was not used. Output files are outside `repo/` and `bundle/`.

**Tally.** Counts below are generated from the final CSV by `python3 /tmp/a1_deliver.py`. Aggregate item rows overlap their component checks; per-problem measurements and recorded passing pairs contribute many PASS rows and are not independent replications.

| Scope | PASS | PARTIAL | FAIL | NOT AVAILABLE | Rows |
|---|---|---|---|---|---|
| All CSV rows | 2276 | 31 | 6 | 64 | 2377 |
| Requested top-level items | 9 | 10 | 2 | 2 | 23 |


| Item | Verdict | Description |
|---|---|---|
| SA-1 | PASS | Inclusion and stage counts that can be checked from retained artifacts |
| SA-2 | NOT AVAILABLE | Positive and shuffled-token negative controls |
| SA-3 | PASS | Repertoire dimensions and generated tokens |
| SA-4 | PARTIAL | Suite strengthening and strength-stratum counts |
| SA-5 | PASS | Parents are leaders of largest passing greedy token-trigram clonotypes |
| SA-6 | PASS | Full-scan position classifications and passing alternatives |
| SA-7 | PASS | Arm definitions, edit ladder, draws, seeds, control tenth and variant count |
| SA-8 | PASS | Passing share by arm/edit distance and minority share >=0.299 |
| SA-9 | NOT AVAILABLE | Adjudication re-execution |
| SA-10 | PASS | Split hashes; v1 fixed-seed whole clusters; v2 equals v1 plus moved clusters; no crossing v2 pairs |
| SA-11 | PARTIAL | Leakage v2: TLM/word3 zero at construction thresholds; independent BGE 1.6% at0.90 and0.5% at0.92 |
| SA-12 | PASS | Functional leakage ordered problem pairs, v1 crossing and held-out problems, v2 crossing |
| SA-13 | PARTIAL | Twenty nearest and twenty random targets per parent; exclusions and seeded draws; panel totals and rank1 passing share |
| SA-14 | PASS | Billed GPU-hours through gate 7, by gate |
| CL-1 | PARTIAL | Every numerical table row and numerical prose claim in gate1_report.md |
| CL-2 | PARTIAL | Every numerical table row and numerical prose claim in gates234_report.md |
| CL-3 | PARTIAL | Every numerical table row and numerical prose claim in gate4b_report.md |
| CL-4 | FAIL | Every numerical row and numerical prose in gate5_report.md |
| CL-5 | PARTIAL | Every numerical table row and numerical prose in gate6_report.md |
| CL-6 | PARTIAL | Every numerical table row and numerical prose in gate7_report.md |
| CL-7 | FAIL | Numbered sentences in measured unaudited R2/R3 blocks |
| CL-8 | PARTIAL | Every value in P1 figure source-data tables |
| CL-9 | PARTIAL | Published-paper numerical attributions in red molecular blocks |


**Methods and tolerances.** Values in `value_found` are calculations or explicit artifact parses from this session; `value_claimed` identifies the statement compared. Parsing a report alone is not treated as verification of its execution or underlying result. A PASS on an aggregate source table means reproduction from the retained table, not regeneration of unavailable original records. Partial checks distinguish those levels. Dates, section/figure identifiers, model names and filename digits are identifiers rather than empirical result claims; numeric settings are checked statically where the source is available. Explicit pilot-pointer sentences are outside P1 measurements and were not used.

All comparisons use unrounded counts or ratios. Exact counts, identities, hashes and categorical keys require equality. Applied fractional tolerances are0.001 for reported rates/shares and figure values,0.002 for leakage, and0.01 for the requested suite-strength rates where available. Percentages are divided by100 before comparison. Displayed means use half the displayed unit:0.005 for two-decimal clonotype means and0.05 for a one-decimal position mean. Billed cost tolerance is0.1 GPU-hours; a one-decimal rate uses0.05. Whole-percent Wilson endpoints use0.005; explicitly approximate million counts use half their displayed unit. Every exception is stated in the CSV. No tolerance converts a missing artifact into a PASS.

Independent audit scripts read CSV/JSONL/embeddings/statements and inspect source text. Program code was tokenized or parsed for clustering without being executed. No committed script was imported or run. Their exact audit-session commands and source listings are included at the end of this report, so the commands cited in the CSV have retained definitions. They write only audit outputs/intermediates outside the inputs.

**Key numerical findings.** The stage counts50,053→25,130→12,208→10,516→11,065 reproduce at the retained-table level; raw inclusion reapplication is missing. Program rows total1,239,280 and new tokens385,742,899. Independent passing-code clustering reconstructs all30,294 parents across7,028 problems with no identity/code/size mismatch. Position reclassification reconstructs2,465,490 essential,820,874 neutral,885,074 interface and797,659 unclassified positions. Source: `python3 /tmp/a1_early_analysis.py`, SA-1/3/5/6.

The three gate5 stages contain12,123,198+347,355+453,015=12,923,568 variants. The final minimum minority share is147,595/493,141=0.2992957389468732, meeting the requested0.299 criterion while remaining below the nominal0.30 target. Ledger P1 rows sum to1,973.27 GPU-hours, compared with1,973.3; the gate5 ledger subtotal is379.1 against narrative379.0, exactly the0.1 tolerance. Source: `python3 /tmp/a1_gate5_analysis.py`, SA-7/8/14.

The stage1 armA totals are6,744,693 passing and3,726,566 below token Jaccard0.8, not the6,743,761 and3,725,772 in `repo/docs/packages/P1_binding_table/gate5_report.md:28`. The whole-interface size range is5–310, not25–310 at line67. The OUTLINE's unqualified at-least94% all-alone-edit statement fails at six edits when armA is included:1,060,742/1,169,456=0.907038828309915. The package's additivity table restricts that comparison to armsB/C/D. Source: gate5 audit command and CL-4/7 rows.

**Leg0 and recorded evidence.** Every L0 row, SA-2 and SA-9 is NOT AVAILABLE with the required Linux-container note. Read-only consistency is distinct:3,000 recorded generated-program profiles match the program table exactly (SA-3-RECORDED). Recounted adjudication records total922. At24 edits the sample has33/86 disagreements; the full report has709/2,744. The sample Wilson95% interval is[0.2880127996939033,0.489373177403566], which excludes709/2,744=0.25838192419825073. This is a numerical containment discrepancy in recorded evidence, not a fresh execution finding and not evidence identifying which result is correct. All other recorded strata satisfy that containment test. Sources: `python3 /tmp/a1_gate5_analysis.py` and the Wilson calculation in `python3 /tmp/a1_deliver.py`; SA-9-RECORDED rows.

**Leg2: split and leakage.** The original cluster sweep, seed20261125, v1 roles and whole-cluster v2 removal rule reproduce. V1 has2,213 heldout and8,852 training problems; v2 has1,861 heldout and9,204 training problems. Exactly352 problems in21 clusters move; crossing ordered pairs go51→0. The two split SHA256 values match the recorded values; see custody table below. The initial calibration/outline describe v1 and should not be read as v2 measurements. Source: `python3 /tmp/a1_root.py`, SA-10/12.

| Measure | Threshold | V1 recomputed | V1 repository | V2 recomputed | V2 repository |
|---|---|---|---|---|---|
| tlm | 0.95 | 0/2213=0.0 | 0.0 | 0/1861=0.0 | 0 |
| tlm | 0.9 | 0/2213=0.0 | 0.0 | 0/1861=0.0 | 0 |
| tlm | 0.85 | 0/2213=0.0 | 0.0 | 0/1861=0.0 | 0 |
| tlm | 0.8 | 0/2213=0.0 | 0.0 | 0/1861=0.0 | 0 |
| tlm | 0.75 | 0/2213=0.0 | 0.0 | 0/1861=0.0 | 0 |
| tlm | 0.7 | 0/2213=0.0 | 0.0 | 0/1861=0.0 | 0 |
| tlm | 0.65 | 431/2213=0.1947582467239042 | 0.1947582467239042 | 292/1861=0.1569048898441698 | not stated |
| tlm | 0.6 | 944/2213=0.4265702666064166 | 0.4265702666064166 | 663/1861=0.35626007522837183 | not stated |
| jacc | 0.3 | 0/2213=0.0 | 0.0 | 0/1861=0.0 | 0 |
| jacc | 0.5 | 0/2213=0.0 | 0.0 | 0/1861=0.0 | 0 |
| jacc | 0.7 | 0/2213=0.0 | 0.0 | 0/1861=0.0 | 0 |
| bge | 0.95 | 1/2213=0.00045187528242205153 | 0.00045187528242205153 | 1/1861=0.0005373455131649651 | 0.0005373455131649651 |
| bge | 0.92 | 11/2213=0.004970628106642567 | 0.004970628106642567 | 10/1861=0.0053734551316496505 | 0.0053734551316496505 |
| bge | 0.9 | 43/2213=0.019430637144148215 | 0.019430637144148215 | 30/1861=0.016120365394948953 | 0.016120365394948953 |
| bge | 0.88 | 154/2213=0.06958879349299593 | 0.06958879349299593 | 112/1861=0.06018269747447609 | 0.06018269747447609 |
| bge | 0.86 | 375/2213=0.16945323090826933 | 0.16945323090826933 | 275/1861=0.1477700161203654 | 0.1477700161203654 |
| bge | 0.85 | 545/2213=0.24627202892001807 | 0.24627202892001807 | 403/1861=0.21655024180548094 | 0.21655024180548094 |
| bge | 0.8 | 1476/2213=0.666967916854948 | 0.667 | 1180/1861=0.6340677055346587 | not stated |
| bge | 0.75 | 2053/2213=0.9276999548124718 | 0.9277 | 1710/1861=0.9188608275120903 | not stated |
| bge | 0.7 | 2198/2213=0.9932218707636692 | 0.9932 | 1848/1861=0.9930145083288554 | not stated |


TLM and saved-BGE cosine calculations divide by the saved vectors' norms; producer-method raw dot counts are retained in the CSV. FP16 quantisation changes one BGE count at0.80 under raw-dot versus renormalised measurement; this remains within tolerance. The CPU statement-embedding leg itself is NOT AVAILABLE: the permitted inputs have no BAAI/bge-base-en-v1.5 weights or tokenizer. Saved BGE measurements verify arithmetic on supplied embeddings, not their provenance or fresh CPU encoding. No model or package was downloaded. The per-problem v2 maxima are in all L2-PROBLEM rows.

Word3 Jaccard follows the committed measurement: lower-case word3 grams hashed by CRC32 into2^18 buckets, then fp16 Jaccard. It is not collision-free lexical Jaccard. The locked cluster labels reproduce exactly. Replacing saved-vector dot products with normalized cosine leaves all component counts unchanged, although a few threshold edges differ. Source: `python3 /tmp/a1_root.py` and `python3 /tmp/a1_coscheck.py`.

| TLM threshold | Clusters found | Largest found | Repository clusters/largest |
|---|---|---|---|
| 0.95 | 9808 | 6 | 9808/6 |
| 0.9 | 9797 | 6 | 9797/6 |
| 0.85 | 9764 | 24 | 9764/24 |
| 0.8 | 9638 | 36 | 9638/36 |
| 0.75 | 9310 | 63 | 9310/63 |
| 0.7 | 8602 | 310 | 8602/310 |
| 0.65 | 7415 | 1868 | 7415/1868 |
| 0.6 | 5835 | 3810 | 5835/3810 |


| Saved BGE threshold | Cosine-only clusters | Largest cluster | Repository comparison |
|---|---|---|---|
| 0.95 | 9863 | 19 | not stated |
| 0.92 | 9738 | 31 | not stated |
| 0.9 | 9531 | 38 | not stated |
| 0.88 | 8986 | 146 | not stated |
| 0.86 | 7984 | 1518 | not stated |
| 0.85 | 7322 | 2255 | not stated |
| 0.8 | 3319 | 7215 | not stated |
| 0.75 | 711 | 10293 | not stated |
| 0.7 | 54 | 11010 | not stated |


The neighbour lists do not reproduce identically from saved fp16 embeddings:136 lists change order and14 change top20 membership. The maximum omitted-versus-included boundary gap is1.099705696105957e-05; the maximum saved-dot versus rounded reported-cosine difference is7.198934555052716e-05. The original pre-save full-precision vectors are absent, so exact reconstruction of those lists is unavailable. All recorded run selections match the supplied lists; seeded random targets and exclusion checks reproduce with zero mismatches. Source: `python3 /tmp/a1_root.py`, SA-13.

Gate7 has20 random passes in605,880 pairs:20/605,880=3.3009836931405556e-05. Rank1 has8,378/30,294=0.2765564138113158. Across all20 nearest targets the share is9,188/605,880=0.015164719086287713. Thus27.7% refers to the single nearest target. The605,880-row random control rounding to0.0000 is a positive small rate, not zero. Source: root gate7 recount; source table in L2/CL-6 rows. Exact per-rank ratios are generated from the counted numerators; displayed decimals are illustrative.

Functional leakage covers2,089 ordered problem pairs and9,208 recorded passing program-target pairs in the sampled panel. Of these,51 ordered problem pairs represent202 program-target records crossing v1, flagging25 distinct heldout problems; no recorded pair crosses v2. Every one of the202 records is listed below and in L2-C-PAIR rows. This checks the measured panel, not every possible cross-split program/problem combination. Source: `python3 /tmp/a1_root.py; python3 /tmp/a1_extra.py`.

**Leg3.** not applicable. Package P1 has no measured retrieval metric R_raw; the training/retrieval package is P2, outside scope. Therefore neither the supplied-vector BGE lambda30/1,861 at0.90 nor the zero v2 functional lambda has an applicable P1 retrieval metric to filter. Source: P1 scope in `repo/docs/packages/P1_binding_table/README.md:18` and package numerical reports; L3-P1.

**Chain of custody.** The inherited-artifact list is None; there is no inherited mismatch requiring a stop. The following available closure artifacts match the supplied HASHES.txt entries. Split hashes also match frozen-repository records. The original complete problem file and verdict JSONL files are absent and cannot be authenticated by hashing their transformed/subset tables. The archive named by the frozen manifest is also absent; its archive SHA256 cannot be checked. HASHES.txt is in the supplied bundle and is not itself authenticated by a frozen committed hash.

| Artifact | Computed SHA256 | Recorded SHA256 | Verdict |
|---|---|---|---|
| bundle/split/split_v1.json | 66dd18b7a9a92258bd657fc114a6537a5fbed2ec03b16c9052ab6242a5702048 | 66dd18b7a9a92258bd657fc114a6537a5fbed2ec03b16c9052ab6242a5702048 | PASS |
| bundle/split/split_v2.json | 2f15ecc7409e39d2fbf80a0f0c5380fadaaefbe3eb5799ad0b9ada0c91acee96 | 2f15ecc7409e39d2fbf80a0f0c5380fadaaefbe3eb5799ad0b9ada0c91acee96 | PASS |
| bundle/embeddings/uids.json | 4a27d88b45a3b5b9e3a6dc1f2edf432a1874265a5e8f9e38da31f363bc46eb6f | 4a27d88b45a3b5b9e3a6dc1f2edf432a1874265a5e8f9e38da31f363bc46eb6f | PASS |
| bundle/embeddings/embeddings_standardised_fp16.npy | 9f7067896ad230f2e2823a5df89eca9ee06327dc51024adb937f1d92bd03f04f | 9f7067896ad230f2e2823a5df89eca9ee06327dc51024adb937f1d92bd03f04f | PASS |
| bundle/embeddings/embeddings_bge_fp16.npy | 2ca9dac9b2182556f324cfdadddb4ca0bc81fb47919651692480d4bf56fb32ed | 2ca9dac9b2182556f324cfdadddb4ca0bc81fb47919651692480d4bf56fb32ed | PASS |
| bundle/tables/neighbours.jsonl | 11cab640a4d60119846ddc8ec9b09191d9e861d7649895d360b740938b80aa1d | 11cab640a4d60119846ddc8ec9b09191d9e861d7649895d360b740938b80aa1d | PASS |
| bundle/split/moved.json | d3e3c26e44ca8d33db6b7f0270affecdfbde827b46517fa9da91f5a9ba5b26f0 | d3e3c26e44ca8d33db6b7f0270affecdfbde827b46517fa9da91f5a9ba5b26f0 | PASS |
| gzip -dc bundle/tables/parents.jsonl.gz (uncompressed bytes) | 59d068f13afc25de318697793a95ae4e4bfc3fd48e756619180c3d1c63eab8a1 | 59d068f13afc25de318697793a95ae4e4bfc3fd48e756619180c3d1c63eab8a1 | PASS |


Before/after hashing found zero changed or missing protected input files among360 permitted tracked/bundle files. Command: `python3 /tmp/a1_deliver.py`, CC-INPUTS-UNCHANGED. No repository or bundle file was created, changed or deleted.

**Every FAIL and PARTIAL.** The following list is exhaustive for CSV rows with those verdicts. `value_found` and `value_claimed` in the CSV retain the detailed numbers; source lines and audit commands are retained here.

| ID | Verdict | Evidence and discrepancy | Source | Audit command/method |
|---|---|---|---|---|
| SA-4 | PARTIAL | Strengthening and strata counts reproduce. Per-stratum gate4 error-rate sample is absent; gate5 execution is deferred under the explicit Leg0 prohibition. See SA-4-ADJ. | bundle/tables/problems.csv; repo/results/gate1/strengthen_report.md; repo/results/gate4/verifier_error_strata.json | Count certified/recovered rows, new tests and test-source/survival cross-table; command: python3 /tmp/a1_early_analysis.py |
| SA-9-RECORDED-24 | FAIL | Static comparison of recorded results only; SA-9 and every L0 row remain NOT AVAILABLE. A disagreement here does not establish which execution is correct. | bundle/reexec/adjudication_pairs.jsonl; repo/results/gate5/adjudication.md | python3 /tmp/a1_gate5_analysis.py; Wilson formula in python3 /tmp/a1_deliver.py |
| SA-11 | PARTIAL | Saved embeddings reproduce stated rates. New CPU BGE statement embedding is NOT AVAILABLE: model weights/tokenizer absent; do not confuse saved-vector recomputation with independent encoder execution. | repo/results/gate6/leakage.json:2; repo/results/gate6/split_v2/report_v2.md:20; bundle/embeddings/; bundle/statements/statements.jsonl | OPENBLAS_NUM_THREADS=4 OMP_NUM_THREADS=4 python3 /tmp/a1_root.py; python3 /tmp/a1_extra.py |
| SA-13 | PARTIAL | 136 neighbour lists change order and14 change membership using saved fp16 vectors; largest top20 boundary gap1.099705696105957e-05. Full-precision pre-save vectors absent. All run selections match recorded lists exactly.27.7% describes rank1, not all20 neighbours. | repo/docs/packages/P1_binding_table/gate7_report.md:7; repo/results/gate7/report.md:10; bundle/tables/neighbours.jsonl; bundle/tables/gate7_runs.csv.gz | OPENBLAS_NUM_THREADS=4 OMP_NUM_THREADS=4 python3 /tmp/a1_root.py; python3 /tmp/a1_extra.py |
| CL-1 | PARTIAL | Retained tables reproduce many counts. Original raw records, reference/mutant verdicts, execution logs and some per-stage metadata are unavailable. A displayed verification-time estimate differs by less than one second. | repo/docs/packages/P1_binding_table/gate1_report.md | Detailed numerical checks in CL-1-* rows; command: python3 /tmp/a1_early_analysis.py |
| CL-1-P05 | PARTIAL | Recovered problem count and 8739 new tests reproduce. Independently recomputed ordinary 95% Wilson interval for reported 11/24 is [0.2789105835168143,0.6492544644689336], or 28%-65% at nearest whole percent, rather than stated27%-66%. Tolerance: 0.005 at each proportion endpoint for whole-percent rounding; both displayed endpoints differ beyond this. Original per-candidate controls required to verify looser-rule603/818 and candidate acceptance are absent. The 24 statement snippets are retained; per-example judgement labels are absent. | repo/docs/packages/P1_binding_table/gate1_report.md:58; repo/results/gate1/recover/recover_report.md; bundle/tables/problems.csv | Count recovered rows; parse candidate/acceptance table; recompute Wilson interval for reported 11/24; command: python3 /tmp/a1_early_analysis.py |
| CL-1-E03 | PARTIAL | Displayed operands yield 57341485.6, but 28829.303971845144 seconds, which rounds to 28829 seconds rather than 28830. This is an estimate based on an already rounded mean. | repo/docs/packages/P1_binding_table/gate1_report.md:103 | Multiply displayed operands without prior rounding; command: python3 /tmp/a1_early_analysis.py |
| CL-2 | PARTIAL | Repertoire/parents numbers reproduce; original scan/adjudication records and scheduler/sample cost logs are absent. Aggregate reports alone do not verify their own counts. | repo/docs/packages/P1_binding_table/gates234_report.md | Detailed checks CL-2-*; command: python3 /tmp/a1_early_analysis.py |
| CL-2-T01 | PARTIAL | Program counts/settings reproduce. Complete per-task success logs, node/wall timings and sample-record GPU-hour costs unavailable; ledger supplies billing amounts only. | repo/docs/packages/P1_binding_table/gates234_report.md:9; bundle/tables/programs.csv.gz; repo/scripts/gate2/make_tasks.py | Count table records, temperatures/draws/tokens; read generation settings; command: python3 /tmp/a1_early_analysis.py |
| CL-2-T02 | PARTIAL | Verdict table has matching full-suite lengths; scheduler execution count/timing not independently present. No verification program run. | repo/docs/packages/P1_binding_table/gates234_report.md:10; bundle/tables/programs.csv.gz; repo/ledger/spend_ledger.csv | Count verdict profiles; parse ledger gate2 verification amount; command: python3 /tmp/a1_early_analysis.py |
| CL-2-P03 | PARTIAL | Position/alternative/typed caps are readable in scripts. Original proposals are absent, so actual application/seed-derived sampling cannot be independently checked. Parent count/cap and Jaccard selection reproduce in SA5. | repo/docs/packages/P1_binding_table/gates234_report.md:49-50; repo/scripts/gate4/scan_propose.py | Read recipe source constants and compare prose; command: python3 /tmp/a1_early_finalize.py |
| CL-3 | PARTIAL | Full-position classifications reproduce; typed variant counts, scheduling timings/proposal provenance absent. Ledger rows independently available. | repo/docs/packages/P1_binding_table/gate4b_report.md | Detailed CL-3-* checks; command: python3 /tmp/a1_early_analysis.py |
| CL-3-T04 | PARTIAL | The All row gives834.9GPUh and10.5GPUh per million alternatives.834.9/78.184337million alternatives=10.678609450892957 (nearest0.1:10.7); dividing by all78.888260million variants gives10.58332380508836 (nearest0.1:10.6). Verification-only824.5/78.184337million alternatives=10.54559... could round10.5, but that excludes proposal and analysis costs while row saysAll. | repo/docs/packages/P1_binding_table/gate4b_report.md:12; repo/ledger/spend_ledger.csv | Add displayed billed stage amounts and divide by 78888260 variants; command: python3 /tmp/a1_early_analysis.py |
| CL-3-P01 | PARTIAL | 824.5/300=2.748333... (rounds 2.7 at one decimal), while 834.9/300=2.783 rounds2.8. Interim300 and prelaunch980 provenance unavailable; denominator semantics unclear. | repo/docs/packages/P1_binding_table/gate4b_report.md:14 | Divide parsed final verification/total cost by displayed interim 300GPUh; command: python3 /tmp/a1_early_analysis.py |
| CL-3-P03 | PARTIAL | Per-parent pattern counters are retained, but per-alternative verdict patterns needed to independently reclassify this subcategory are absent. The two subcategories reproduce by summing counters; their underlying per-alternative test verdicts are absent, so the subcategorization itself cannot be reclassified. | repo/docs/packages/P1_binding_table/gate4b_report.md:28; bundle/tables/position_classes.csv.gz | Sum retained per-parent essential-pattern counters; command: python3 /tmp/a1_early_analysis.py |
| CL-4 | FAIL | Aggregate: detailed subrows follow. | repo/docs/packages/P1_binding_table/gate5_report.md | python3 /tmp/a1_gate5_analysis.py (independent script; reads only named CSV/JSONL and Markdown inputs); See CL-4 subrows |
| CL-4-T09 | PARTIAL | Count and billed amount match. Shortest-node runtime of 34 min is not present outside the report; scheduler records are missing. Ledger independently records node-hours and longest runtime, but those are recorded values, not re-executed timings. | repo/docs/packages/P1_binding_table/gate5_report.md:9; bundle/tables/gate5_cells.csv; bundle/tables/gate5_by_parent.csv.gz; repo/ledger/spend_ledger.csv:14 | python3 /tmp/a1_gate5_analysis.py (independent script; reads only named CSV/JSONL and Markdown inputs); Recount stage 1 variants, parents, excluded parents; parse ledger billing/runtime |
| CL-4-T10 | PARTIAL | Billing and number of runs match the ledger; per-run timings absent from provided records. | repo/docs/packages/P1_binding_table/gate5_report.md:10; repo/ledger/spend_ledger.csv:15 | python3 /tmp/a1_gate5_analysis.py (independent script; reads only named CSV/JSONL and Markdown inputs); Parse ledger amount and recorded two-run description |
| CL-4-T26 | PARTIAL | The table retains only all-edits-passed-alone tallies. Counts split by exact number of failing-alone edits (needed for 0.003 and <=0.012) are missing; the full per-variant verdict files are on ALPS. The all-alone shares match. | repo/docs/packages/P1_binding_table/gate5_report.md:26; bundle/tables/gate5_cells.csv | python3 /tmp/a1_gate5_analysis.py (independent script; reads only named CSV/JSONL and Markdown inputs); Recompute all-edits-passed-alone conditional rates for stage1 B |
| CL-4-T28 | FAIL | Stage1 exact totals are 6,744,693 and 3,726,566, discrepancies +932 and +794. The listed rates match within .001. The report says the counts were obtained by multiplying shares; multiplying rounded shares is not an exact count. | repo/docs/packages/P1_binding_table/gate5_report.md:28; bundle/tables/gate5_cells.csv | python3 /tmp/a1_gate5_analysis.py (independent script; reads only named CSV/JSONL and Markdown inputs); Compute exact stage1 A basin numerators divided by passing counts; sum exact numerators |
| CL-4-P59 | PARTIAL | Arithmetic reproduces estimates, but the adjudication rates are reported inputs not independently re-executed. Thus this checks calculation only, not behavioural equivalence. | repo/docs/packages/P1_binding_table/gate5_report.md:59; bundle/tables/gate5_cells.csv; repo/results/gate5/adjudication.md:7-15 | python3 /tmp/a1_gate5_analysis.py (independent script; reads only named CSV/JSONL and Markdown inputs); Multiply independently counted stages1+2 passing cells by1 minus report-adjudication ratio; arithmetic-only estimate |
| CL-4-P67 | FAIL | The lower endpoint is5, not25. Full-level includes non-ladder interface sizes below25. | repo/docs/packages/P1_binding_table/gate5_report.md:67; bundle/tables/gate5_by_parent.csv.gz; bundle/tables/position_classes.csv.gz | python3 /tmp/a1_gate5_analysis.py (independent script; reads only named CSV/JSONL and Markdown inputs); Join full-level parent IDs to interface counts |
| CL-5 | PARTIAL | Table recomputations agree. Fresh BGE execution, CUDA random calibration sample and runtime logs unavailable; several reading-count classifications cannot be verified from their displayed excerpts. | repo/docs/packages/P1_binding_table/gate6_report.md | OPENBLAS_NUM_THREADS=4 OMP_NUM_THREADS=4 python3 /tmp/a1_root.py; python3 /tmp/a1_extra.py |
| CL-5-T10 | PARTIAL | Configuration matches static code. Model files/hidden states not present; architecture layer count and actual encoding cannot be independently checked. | repo/docs/packages/P1_binding_table/gate6_report.md:10; repo/scripts/gate6/gate6_embed_split.py:19 | Read source configuration and pooling at repo/scripts/gate6/gate6_embed_split.py:19,33-54; no code execution |
| CL-5-T32 | PARTIAL | Linked quantiles and correlation reproduce. CUDA random sample pair indices are absent; calibration random quantiles cannot be reproduced from that exact sample. | repo/docs/packages/P1_binding_table/gate6_report.md:32; repo/results/gate6/report_independent_encoder.md:16 | OPENBLAS_NUM_THREADS=4 OMP_NUM_THREADS=4 python3 /tmp/a1_root.py; python3 /tmp/a1_extra.py |
| CL-5-P35 | PARTIAL | The candidate criterion uses TLM cosine to the SAME nearest-BGE training neighbour, not the separately maximal TLM cosine. Candidate count138 reproduces. The reading file displays16 candidate pairs;12 actually read and the sibling/topic classifications have no retained adjudication record. | repo/docs/packages/P1_binding_table/gate6_report.md:35; repo/results/gate6/reading_sample.md:3 | OPENBLAS_NUM_THREADS=4 OMP_NUM_THREADS=4 python3 /tmp/a1_root.py; python3 /tmp/a1_extra.py; python3 /tmp/a1_reading_criterion_check.py |
| CL-6 | PARTIAL | See row26 partial counts discrepancy and saved-vector neighbour quantisation; false-pass rates are inherited from a deferred adjudication, not re-executed. | repo/docs/packages/P1_binding_table/gate7_report.md | OPENBLAS_NUM_THREADS=4 OMP_NUM_THREADS=4 python3 /tmp/a1_root.py; python3 /tmp/a1_extra.py |
| CL-6-P07 | PARTIAL | All panel dimensions verified;32 nodes is a script declaration, not validated by missing job logs. | repo/docs/packages/P1_binding_table/gate7_report.md:7; repo/scripts/gate7/gate7_run.sbatch | OPENBLAS_NUM_THREADS=4 OMP_NUM_THREADS=4 python3 /tmp/a1_root.py; python3 /tmp/a1_extra.py |
| CL-6-T18 | PARTIAL | Reported numbers use all pair test runs, including successful pairs, although the row label says failed test run. Rank1 passing-test share is0.34368865100000134 over1482298 all runs, but0.05300491287363684 over1027301 test runs of failed pairs. | repo/docs/packages/P1_binding_table/gate7_report.md:18 | python3 /tmp/a1_gate7_profile_check.py |
| CL-6-P26 | PARTIAL | Exact counts are3844+17546+19523+36007=76920; text has3844+17547+19525+36020=76936. Rounded shares still agree; about76900 is a valid approximation. | repo/docs/packages/P1_binding_table/gate7_report.md:26 | OPENBLAS_NUM_THREADS=4 OMP_NUM_THREADS=4 python3 /tmp/a1_root.py; python3 /tmp/a1_extra.py |
| CL-7 | FAIL | The unqualified94% lower bound fails including armA; variant totals mix snapshots. Other missing evidence is separately marked. Dates/labels/identifiers and explicitly labelled pilot-pointer sentences are not empirical claims audited here. | repo/docs/OUTLINE.md:94; repo/docs/OUTLINE.md:108 | Independent table recount; see CL-7-R2/R3 sentence rows |
| CL-7-R2-S1 | PARTIAL | All table-level counts/shares reproduce. All-code clonotype underlying failing code absent; gate4 raw adjudication absent, so10.7% cannot be independently verified. | repo/docs/OUTLINE.md:94 | OPENBLAS_NUM_THREADS=4 OMP_NUM_THREADS=4 python3 /tmp/a1_root.py; python3 /tmp/a1_extra.py |
| CL-7-R2-S5 | FAIL | Unqualified at-least94% claim is false for armA and pooled combinations at6 edits (~90.7%). Package gate5_report.md:26 restricts additivity table to controls B,C,D; scope missing here. Exact number-of-failing-alone sub-bins needed for<1.2% rescue part are absent. | repo/docs/OUTLINE.md:94 | OPENBLAS_NUM_THREADS=4 OMP_NUM_THREADS=4 python3 /tmp/a1_root.py; python3 /tmp/a1_extra.py |
| CL-7-R2-S7 | PARTIAL | No same stage/inclusion snapshot jointly rounds to6.8million passing and3.7million below0.8 at one decimal. Current final full-included counts are6960153/3937530. Stages1+2 full-included are6797459/3778230; stage1 is6744693/3726566. | repo/docs/OUTLINE.md:94 | OPENBLAS_NUM_THREADS=4 OMP_NUM_THREADS=4 python3 /tmp/a1_root.py; python3 /tmp/a1_extra.py |
| CL-8 | PARTIAL | Most tables reproduce; S1/S5 raw records absent; essential subtype reconstruction limited to stored counters. Numeric table reproduction does not audit rendering. | repo/source_data/P1/; repo/figures/P1/make_source_data.py | python3 /tmp/a1_figures_audit.py |
| CL-8-fig2e_position_classes | PARTIAL | bundle/tables/position_classes.csv.gz; neutral/interface/unclassified independently recomputed from each n/p pair; essential subclass counts parsed and sum checked. Per-alternative test verdict patterns are absent. | repo/source_data/P1/fig2e_position_classes.csv; bundle/tables/position_classes.csv.gz; neutral/interface/unclassified independently recomputed from each n/p pair; essential subclass counts parsed and sum checked. Per-alternative test verdict patterns are absent. | Independent table aggregation; python3 /tmp/a1_figures_audit.py |
| CL-9 | PARTIAL | Each attribution has its own row. Current-study analogical numbers are covered by corresponding numerical audit rows. | repo/docs/OUTLINE.md:86; repo/docs/OUTLINE.md:90; repo/docs/OUTLINE.md:100; repo/docs/packages/P1_binding_table/P1_PACKAGE.md:95 | Extract and visually inspect bundled PDFs using pdftotext/Poppler; no external lookup |


**Every NOT AVAILABLE.** This table identifies each missing artifact or deliberately deferred execution. A retained report containing the claimed number does not replace the missing underlying evidence.

| ID | What is missing or deferred | Source sought | Method |
|---|---|---|---|
| SA-1-RAW | Raw APPS, TACO and CodeContests downloads and per-raw-record normalized table are absent; manifest hashes are not raw data. | repo/results/gate1/data_manifest.json; bundle/ | Artifact availability inspection; command: python3 /tmp/a1_early_analysis.py |
| SA-2 | Leg 0 deferred to a Linux container | repo/results/gate1/controls_report.md; bundle/reexec/problems.jsonl | Artifact availability inspection; command: python3 /tmp/a1_early_analysis.py |
| SA-4-ADJ | Gate4 adjudication sample absent. Gate5 sample exists but executing its parent/variant programs is Leg 0 deferred to a Linux container. | repo/results/gate4/verifier_error_strata.json; bundle/reexec/adjudication_pairs.jsonl | Artifact availability inspection; command: python3 /tmp/a1_early_analysis.py |
| SA-9 | Leg 0 deferred to a Linux container | repo/results/gate5/adjudication.md; bundle/reexec/adjudication_pairs.jsonl | python3 /tmp/a1_gate5_analysis.py (independent script; reads only named CSV/JSONL and Markdown inputs); Leg 0 |
| CL-1-T04 | Leg 0 deferred to a Linux container | repo/docs/packages/P1_binding_table/gate1_report.md:12 | Artifact availability inspection; command: python3 /tmp/a1_early_analysis.py |
| CL-1-T05 | Leg 0 deferred to a Linux container | repo/docs/packages/P1_binding_table/gate1_report.md:13 | Artifact availability inspection; command: python3 /tmp/a1_early_analysis.py |
| CL-1-C01 | Leg 0 deferred to a Linux container; original complete control verdict records unavailable. | repo/docs/packages/P1_binding_table/gate1_report.md:35 | Artifact availability inspection; command: python3 /tmp/a1_early_analysis.py |
| CL-1-C02 | Leg 0 deferred to a Linux container; original complete control verdict records unavailable. | repo/docs/packages/P1_binding_table/gate1_report.md:36 | Artifact availability inspection; command: python3 /tmp/a1_early_analysis.py |
| CL-1-C03 | Leg 0 deferred to a Linux container; original complete control verdict records unavailable. | repo/docs/packages/P1_binding_table/gate1_report.md:37 | Artifact availability inspection; command: python3 /tmp/a1_early_analysis.py |
| CL-1-C04 | Leg 0 deferred to a Linux container; original complete control verdict records unavailable. | repo/docs/packages/P1_binding_table/gate1_report.md:38 | Artifact availability inspection; command: python3 /tmp/a1_early_analysis.py |
| CL-1-C05 | Leg 0 deferred to a Linux container; original complete control verdict records unavailable. | repo/docs/packages/P1_binding_table/gate1_report.md:39 | Artifact availability inspection; command: python3 /tmp/a1_early_analysis.py |
| CL-1-P02 | Complete original controls.jsonl absent; counts in reports are not independent verification. Leg 0 deferred to a Linux container. | repo/docs/packages/P1_binding_table/gate1_report.md:41 | Artifact availability inspection; command: python3 /tmp/a1_early_analysis.py |
| CL-1-P04 | Exact original files absent; hashes alone cannot verify their contents. | repo/docs/packages/P1_binding_table/gate1_report.md:53 | Artifact availability inspection; command: python3 /tmp/a1_early_analysis.py |
| CL-1-P07 | Leg 0 deferred to a Linux container; raw paired calibration verdict table not retained as an A1 artifact. | repo/docs/packages/P1_binding_table/gate1_report.md:84 | Artifact availability inspection; command: python3 /tmp/a1_early_analysis.py |
| CL-1-P08 | Complete mutant and strengthening provenance records absent; only aggregate reports retained. | repo/docs/packages/P1_binding_table/gate1_report.md:90-92 | Artifact availability inspection; command: python3 /tmp/a1_early_analysis.py |
| CL-2-T04 | Original gate4 scan variant verdicts absent; report/summary alone cannot verify count. Cost ledger arithmetic handled in SA14. | repo/docs/packages/P1_binding_table/gates234_report.md:12 | Artifact availability inspection; command: python3 /tmp/a1_early_analysis.py |
| CL-2-P01 | Per-sample timing/cost fields are not included in programs.csv.gz; aggregate report cannot independently verify them. | repo/docs/packages/P1_binding_table/gates234_report.md:15 | Artifact availability inspection; command: python3 /tmp/a1_early_analysis.py |
| CL-2-R06 | Original sparse gate4 per-position alternative verdict table is absent; summary.json only repeats aggregates. | repo/docs/packages/P1_binding_table/gates234_report.md:26; repo/results/gate4/summary.json | Artifact availability inspection; command: python3 /tmp/a1_early_analysis.py |
| CL-2-R07 | Gate4 adjudication sample and sparse-scan verdicts absent; Leg 0 deferred to a Linux container. | repo/docs/packages/P1_binding_table/gates234_report.md:27; repo/results/gate4/summary.json | Artifact availability inspection; command: python3 /tmp/a1_early_analysis.py |
| CL-2-O01 | Original sparse gate4 variant verdict rows absent; copying the aggregate source report would not verify them. | repo/docs/packages/P1_binding_table/gates234_report.md:35; repo/results/gate4/report.md | Artifact availability inspection; command: python3 /tmp/a1_early_analysis.py |
| CL-2-O02 | Original sparse gate4 variant verdict rows absent; copying the aggregate source report would not verify them. | repo/docs/packages/P1_binding_table/gates234_report.md:36; repo/results/gate4/report.md | Artifact availability inspection; command: python3 /tmp/a1_early_analysis.py |
| CL-2-O03 | Original sparse gate4 variant verdict rows absent; copying the aggregate source report would not verify them. | repo/docs/packages/P1_binding_table/gates234_report.md:37; repo/results/gate4/report.md | Artifact availability inspection; command: python3 /tmp/a1_early_analysis.py |
| CL-2-O04 | Original sparse gate4 variant verdict rows absent; copying the aggregate source report would not verify them. | repo/docs/packages/P1_binding_table/gates234_report.md:38; repo/results/gate4/report.md | Artifact availability inspection; command: python3 /tmp/a1_early_analysis.py |
| CL-2-O05 | Original sparse gate4 variant verdict rows absent; copying the aggregate source report would not verify them. | repo/docs/packages/P1_binding_table/gates234_report.md:39; repo/results/gate4/report.md | Artifact availability inspection; command: python3 /tmp/a1_early_analysis.py |
| CL-2-O06 | Original sparse gate4 variant verdict rows absent; copying the aggregate source report would not verify them. | repo/docs/packages/P1_binding_table/gates234_report.md:40; repo/results/gate4/report.md | Artifact availability inspection; command: python3 /tmp/a1_early_analysis.py |
| CL-2-O07 | Original sparse gate4 variant verdict rows absent; copying the aggregate source report would not verify them. | repo/docs/packages/P1_binding_table/gates234_report.md:41; repo/results/gate4/report.md | Artifact availability inspection; command: python3 /tmp/a1_early_analysis.py |
| CL-2-O08 | Original sparse gate4 variant verdict rows absent; copying the aggregate source report would not verify them. | repo/docs/packages/P1_binding_table/gates234_report.md:42; repo/results/gate4/report.md | Artifact availability inspection; command: python3 /tmp/a1_early_analysis.py |
| CL-2-P02 | Original sparse-scan per-variant verdict records absent. | repo/docs/packages/P1_binding_table/gates234_report.md:44 | Artifact availability inspection; command: python3 /tmp/a1_early_analysis.py |
| CL-3-T01 | Parent count and proposal constants readable, but per-position proposal logits/compilation records and scheduler logs absent. Ledger billing separately audited. | repo/docs/packages/P1_binding_table/gate4b_report.md:9 | Artifact availability inspection; command: python3 /tmp/a1_early_analysis.py |
| CL-3-T02 | 78184337 alternative rows reproduce via per-position counts; typed verdicts and original scheduler timings absent. | repo/docs/packages/P1_binding_table/gate4b_report.md:10 | Artifact availability inspection; command: python3 /tmp/a1_early_analysis.py |
| CL-3-T03 | Scheduler job timing absent; ledger billing separately audited. | repo/docs/packages/P1_binding_table/gate4b_report.md:11 | Artifact availability inspection; command: python3 /tmp/a1_early_analysis.py |
| CL-3-P06 | Gate4 original adjudication absent; transfer of its rate to code-model alternatives is explicitly an unmeasured assumption and cannot be verified from this bundle. | repo/docs/packages/P1_binding_table/gate4b_report.md:49 | Artifact availability inspection; command: python3 /tmp/a1_early_analysis.py |
| CL-3-P07 | gate4/dms_out/interface.jsonl is absent; position counts suffice for this audit but cannot verify original byte size. | repo/docs/packages/P1_binding_table/gate4b_report.md:53 | Artifact availability inspection; command: python3 /tmp/a1_early_analysis.py |
| CL-4-T45 | Leg 0 deferred to a Linux container. Full adjudication pair-level records are absent; sample records alone cannot reconstruct full counts. Ratios parsed from a report are not independent verification. | repo/docs/packages/P1_binding_table/gate5_report.md:45; repo/results/gate5/adjudication.md:7; bundle/reexec/adjudication_pairs.jsonl | python3 /tmp/a1_gate5_analysis.py (independent script; reads only named CSV/JSONL and Markdown inputs); Parse full-report integers and recompute their ratio only; Leg0 not run |
| CL-4-T46 | Leg 0 deferred to a Linux container. Full adjudication pair-level records are absent; sample records alone cannot reconstruct full counts. Ratios parsed from a report are not independent verification. | repo/docs/packages/P1_binding_table/gate5_report.md:46; repo/results/gate5/adjudication.md:8; bundle/reexec/adjudication_pairs.jsonl | python3 /tmp/a1_gate5_analysis.py (independent script; reads only named CSV/JSONL and Markdown inputs); Parse full-report integers and recompute their ratio only; Leg0 not run |
| CL-4-T47 | Leg 0 deferred to a Linux container. Full adjudication pair-level records are absent; sample records alone cannot reconstruct full counts. Ratios parsed from a report are not independent verification. | repo/docs/packages/P1_binding_table/gate5_report.md:47; repo/results/gate5/adjudication.md:9; bundle/reexec/adjudication_pairs.jsonl | python3 /tmp/a1_gate5_analysis.py (independent script; reads only named CSV/JSONL and Markdown inputs); Parse full-report integers and recompute their ratio only; Leg0 not run |
| CL-4-T48 | Leg 0 deferred to a Linux container. Full adjudication pair-level records are absent; sample records alone cannot reconstruct full counts. Ratios parsed from a report are not independent verification. | repo/docs/packages/P1_binding_table/gate5_report.md:48; repo/results/gate5/adjudication.md:10; bundle/reexec/adjudication_pairs.jsonl | python3 /tmp/a1_gate5_analysis.py (independent script; reads only named CSV/JSONL and Markdown inputs); Parse full-report integers and recompute their ratio only; Leg0 not run |
| CL-4-T49 | Leg 0 deferred to a Linux container. Full adjudication pair-level records are absent; sample records alone cannot reconstruct full counts. Ratios parsed from a report are not independent verification. | repo/docs/packages/P1_binding_table/gate5_report.md:49; repo/results/gate5/adjudication.md:11; bundle/reexec/adjudication_pairs.jsonl | python3 /tmp/a1_gate5_analysis.py (independent script; reads only named CSV/JSONL and Markdown inputs); Parse full-report integers and recompute their ratio only; Leg0 not run |
| CL-4-T50 | Leg 0 deferred to a Linux container. Full adjudication pair-level records are absent; sample records alone cannot reconstruct full counts. Ratios parsed from a report are not independent verification. | repo/docs/packages/P1_binding_table/gate5_report.md:50; repo/results/gate5/adjudication.md:12; bundle/reexec/adjudication_pairs.jsonl | python3 /tmp/a1_gate5_analysis.py (independent script; reads only named CSV/JSONL and Markdown inputs); Parse full-report integers and recompute their ratio only; Leg0 not run |
| CL-4-T51 | Leg 0 deferred to a Linux container. Full adjudication pair-level records are absent; sample records alone cannot reconstruct full counts. Ratios parsed from a report are not independent verification. | repo/docs/packages/P1_binding_table/gate5_report.md:51; repo/results/gate5/adjudication.md:13; bundle/reexec/adjudication_pairs.jsonl | python3 /tmp/a1_gate5_analysis.py (independent script; reads only named CSV/JSONL and Markdown inputs); Parse full-report integers and recompute their ratio only; Leg0 not run |
| CL-4-T52 | Leg 0 deferred to a Linux container. Full adjudication pair-level records are absent; sample records alone cannot reconstruct full counts. Ratios parsed from a report are not independent verification. | repo/docs/packages/P1_binding_table/gate5_report.md:52; repo/results/gate5/adjudication.md:14; bundle/reexec/adjudication_pairs.jsonl | python3 /tmp/a1_gate5_analysis.py (independent script; reads only named CSV/JSONL and Markdown inputs); Parse full-report integers and recompute their ratio only; Leg0 not run |
| CL-4-T53 | Leg 0 deferred to a Linux container. Full adjudication pair-level records are absent; sample records alone cannot reconstruct full counts. Ratios parsed from a report are not independent verification. | repo/docs/packages/P1_binding_table/gate5_report.md:53; repo/results/gate5/adjudication.md:15; bundle/reexec/adjudication_pairs.jsonl | python3 /tmp/a1_gate5_analysis.py (independent script; reads only named CSV/JSONL and Markdown inputs); Parse full-report integers and recompute their ratio only; Leg0 not run |
| CL-4-T54 | Leg 0 deferred to a Linux container. Full adjudication pair-level records are absent; sample records alone cannot reconstruct full counts. Ratios parsed from a report are not independent verification. | repo/docs/packages/P1_binding_table/gate5_report.md:54; repo/results/gate5/adjudication.md:16; bundle/reexec/adjudication_pairs.jsonl | python3 /tmp/a1_gate5_analysis.py (independent script; reads only named CSV/JSONL and Markdown inputs); Parse full-report integers and recompute their ratio only; Leg0 not run |
| CL-4-T55 | Leg 0 deferred to a Linux container. Full adjudication pair-level records are absent; sample records alone cannot reconstruct full counts. Ratios parsed from a report are not independent verification. | repo/docs/packages/P1_binding_table/gate5_report.md:55; repo/results/gate5/adjudication.md:17; bundle/reexec/adjudication_pairs.jsonl | python3 /tmp/a1_gate5_analysis.py (independent script; reads only named CSV/JSONL and Markdown inputs); Parse full-report integers and recompute their ratio only; Leg0 not run |
| CL-4-P57 | Leg 0 deferred to a Linux container. Full adjudication pair records are missing; arithmetic on report aggregates is not independent verification. | repo/docs/packages/P1_binding_table/gate5_report.md:57; repo/results/gate5/adjudication.md:18-26 | python3 /tmp/a1_gate5_analysis.py (independent script; reads only named CSV/JSONL and Markdown inputs); Parse reported full-adjudication numerator/denominator; runtime independent verification unavailable |
| CL-5-T17 | Timing/job logs proving these counts and duration are not included. | repo/docs/packages/P1_binding_table/gate6_report.md:17 | OPENBLAS_NUM_THREADS=4 OMP_NUM_THREADS=4 python3 /tmp/a1_root.py; python3 /tmp/a1_extra.py |
| CL-6-P31 | Fresh execution deferred; no parent-specific adjudication evidence in inputs. Leg 0 deferred to a Linux container | repo/docs/packages/P1_binding_table/gate7_report.md:31 | OPENBLAS_NUM_THREADS=4 OMP_NUM_THREADS=4 python3 /tmp/a1_root.py; python3 /tmp/a1_extra.py |
| CL-7-R2-S8 | Leg 0 deferred to a Linux container | repo/docs/OUTLINE.md:94 | OPENBLAS_NUM_THREADS=4 OMP_NUM_THREADS=4 python3 /tmp/a1_root.py; python3 /tmp/a1_extra.py |
| CL-8-figS1_verifier_error_strata | Full gate 4 adjudication sample and per-variant gate 4 verdicts are absent; bundle gate 5 sample is a different experiment. | repo/source_data/P1/figS1_verifier_error_strata.csv; repo/results/gate4/verifier_error_strata.json | Read producer and source table; no independent raw table exists in bundle. |
| CL-8-figS5_scan_summary | Gate 4 per-position scan verdict/proposal records are absent. Summary.json is the producer input, not raw evidence from which its reported counts can be independently verified. | repo/source_data/P1/figS5_scan_summary.csv; repo/results/gate4/summary.json | Read producer and source table; no independent raw table exists in bundle. |
| CL-9-R2-Taft | No Taft paper is present among the three bundled refs. Citation year is parsed, not independently verified. | repo/docs/OUTLINE.md:87; bundle/refs/ | pdftotext -layout bundled PDF to /tmp/a1_dtsfm.txt or /tmp/a1_vibe.txt; locate quoted quantitative statement by PDF page. No outside lookup. |
| CL-9-R2-Mason | The Mason paper is absent from bundle/refs/. | repo/docs/OUTLINE.md:91; bundle/refs/ | pdftotext -layout bundled PDF to /tmp/a1_dtsfm.txt or /tmp/a1_vibe.txt; locate quoted quantitative statement by PDF page. No outside lookup. |
| CL-9-P1-Taft-rescue | Bundled references are dtSFM, vibe-coding SFMs, Vaswani; no Taft paper. | repo/docs/packages/P1_binding_table/P1_PACKAGE.md:95 | Parse red block and inventory bundle/refs/ |
| L0-SANDBOX | Leg 0 deferred to a Linux container | repo/scripts/sandbox/; repo/docs/packages/P1_binding_table/gate1_report.md:12 | Not executed, as instructed |
| L0-CONTROLS | Leg 0 deferred to a Linux container | repo/results/gate1/controls_report.md; bundle/reexec/problems.jsonl | Not executed, as instructed |
| L0-GENERATED | Leg 0 deferred to a Linux container | bundle/reexec/problems.jsonl | Not executed, as instructed |
| L0-ADJUDICATION | Leg 0 deferred to a Linux container | bundle/reexec/adjudication_pairs.jsonl | Not executed, as instructed |
| L2-B-CPU | Model weights and tokenizer are absent; repository-and-bundle-only restriction prevents fetching them. Saved BGE vectors cannot verify their provenance. | bundle/statements/statements.jsonl; repo/scripts/gate6/gate6b_independent_leakage.py:17 | Input inventory only; no model download and no execution of committed script |
| CC-PROBLEMS-ORIGINAL | Statements/problems summary/sample are transformed/subset artifacts and cannot reproduce original file bytes. | bundle/HASHES.txt:1; repo/docs/packages/P1_binding_table/gate1_report.md:64 | OPENBLAS_NUM_THREADS=4 OMP_NUM_THREADS=4 python3 /tmp/a1_root.py; python3 /tmp/a1_extra.py |
| CC-G2-VERDICTS | Original verdict JSONL files absent. CSV/position summaries transform their bytes; logical recounts do not verify original SHA256. | bundle/HASHES.txt (gate2 verdict entries) | OPENBLAS_NUM_THREADS=4 OMP_NUM_THREADS=4 python3 /tmp/a1_root.py; python3 /tmp/a1_extra.py |
| CC-G4-VERDICTS | Original verdict JSONL files absent. CSV/position summaries transform their bytes; logical recounts do not verify original SHA256. | bundle/HASHES.txt (gate4 verdict entries) | OPENBLAS_NUM_THREADS=4 OMP_NUM_THREADS=4 python3 /tmp/a1_root.py; python3 /tmp/a1_extra.py |
| CC-G5-VERDICTS | Original verdict JSONL files absent. CSV/position summaries transform their bytes; logical recounts do not verify original SHA256. | bundle/HASHES.txt (gate5 verdict entries) | OPENBLAS_NUM_THREADS=4 OMP_NUM_THREADS=4 python3 /tmp/a1_root.py; python3 /tmp/a1_extra.py |
| CC-G7-VERDICTS | Original verdict JSONL files absent. CSV/position summaries transform their bytes; logical recounts do not verify original SHA256. | bundle/HASHES.txt (gate7 verdict entries) | OPENBLAS_NUM_THREADS=4 OMP_NUM_THREADS=4 python3 /tmp/a1_root.py; python3 /tmp/a1_extra.py |
| CC-ARCHIVE | Only unpacked bundle provided; archive bytes cannot be reconstructed uniquely from extracted files. HASHES.txt is supplied within the bundle. | repo/audit/A1/BUNDLE_MANIFEST.md:3 | Read manifest and permitted input inventory |


**Unfavourable results and disclosures.** "Same format" below means a numerical result is explicitly displayed alongside favorable results. It does not imply a subjective assessment of emphasis. Report-only execution rates are identified as such; they are not presented as reproduced rates.

| Result/limit | File and line | How the write-up states it |
|---|---|---|
| Statement-rule precision weak and exclusion-rule coverage incomplete | repo/docs/packages/P1_binding_table/gate1_report.md:58,88-89 | Explicit in narrative assumptions; contradicted stale sentence about no sample. Wilson bounds recomputed in CL-1-P05. |
| Strengthening only slightly lowers reported mutant survival; test-count strata lack monotonic relation to survival | repo/docs/packages/P1_binding_table/gate1_report.md:90-91; repo/results/gate1/strengthen_report.md:9-16 | Stated explicitly in the same report, but original mutant records absent; the rates remain unaudited. |
| Some added tests rely on a single reference and integer perturbations may exceed stated constraints | repo/docs/packages/P1_binding_table/gate1_report.md:92-93 | Explicitly stated under assumptions; single-reference count is report-only. |
| Uncertified problems and absence of any passing generated program | repo/docs/packages/P1_binding_table/gate1_report.md:95; repo/docs/packages/P1_binding_table/gates234_report.md:21-22,54 | Both displayed in results and assumptions. Counts independently recomputed. |
| Token-trigram clonotype diversity barely discriminates programs | repo/docs/packages/P1_binding_table/gates234_report.md:23,58 | Stated directly in a results diagnosis and decision text; all/failing cluster counts independently summed from retained table, passing clusters regenerated. |
| Higher generation temperature lowers all lineage pass rates; equal temperature cost contradicted expectation | repo/docs/packages/P1_binding_table/gates234_report.md:15,24 | Stated directly alongside favourable results. Pass-rate comparison reproduced, cost fields unavailable. |
| Some declared-break variants pass the suite; adjudication has non-equivalent programs and unavailable fresh inputs; parents can be wrong | repo/docs/packages/P1_binding_table/gates234_report.md:27,51; repo/results/gate4/verifier_error_strata.json | Explicitly states conditional error and fresh-input exclusions. Original gate4 sample missing; rates parsed only. |
| Full scan leaves unclassified positions, scans model-likely alternatives only, and does not measure neutral unexercised code or effect of suite errors on interface class | repo/docs/packages/P1_binding_table/gate4b_report.md:47-51 | Stated explicitly in assumptions, with primary class counts in results. Counts reconstructed; unmeasured effects remain unverified. |
| Interim full-scan cost estimate was substantially below actual billing | repo/docs/packages/P1_binding_table/gate4b_report.md:14 | Stated directly in narrative cost discussion; underlying interim estimate data missing. |
| Interaction lowers armA pass share with distance; armB below armC at3/4 edits; stage1 balance misses0.30 at2/3/4/24/full; finalfull minority remains0.2992957389468732. Described quantitatively in same table style as favourable results. | repo/docs/packages/P1_binding_table/gate5_report.md:24-29,33,35 | Explicit quantitative result/limit; numerical evidence in CL-4 rows, execution claims deferred. |
| Verification cost2.4times prelaunch estimate and topup cost2.6to4times stage1; stated explicitly beside measured cost. | repo/docs/packages/P1_binding_table/gate5_report.md:16,37 | Explicit quantitative result/limit; numerical evidence in CL-4 rows, execution claims deferred. |
| Unknown essential-rescue mechanism; distinct clonotypes among far variants unmeasured; fresh-input disagreement rises with distance; parent correctness on fresh inputs unverified; high-distance positives less certain; stage3 not sampled. Stated explicitly, though disagreement is labelled false-pass despite uncertainty over which program is wrong. | repo/docs/packages/P1_binding_table/gate5_report.md:27,28,59,65-66 | Explicit quantitative result/limit; numerical evidence in CL-4 rows, execution claims deferred. |
| Whole-interface disagreement below24-edit level with reason unknown;9to18percent unavailable fresh-input samples; quantitatively stated. | repo/docs/packages/P1_binding_table/gate5_report.md:59 | Explicit quantitative result/limit; numerical evidence in CL-4 rows, execution claims deferred. |
| Reported positive-reference controls do not universally pass; surviving mutant controls remain weak. | repo/docs/packages/P1_binding_table/gate1_report.md:35; repo/docs/packages/P1_binding_table/gate1_report.md:39; repo/docs/packages/P1_binding_table/P1_PACKAGE.md:65 | Explicit rates/counts next to results. Controls are NOT AVAILABLE for re-execution; rates parsed only. |
| The nominally preserving rename operator is reported below perfect pass rate. | repo/docs/packages/P1_binding_table/gates234_report.md:35; repo/docs/packages/P1_binding_table/gates234_report.md:44 | Explicit0.9995/99.95% result in same operator table. Underlying sparse-scan verdicts absent. |
| TLM leakage exceeds10% at0.65 and0.60 in both splits; saved BGE leakage exceeds10% at0.86 and every lower displayed threshold. | repo/docs/packages/P1_binding_table/gate6_report.md:29; repo/results/gate6/report_independent_encoder.md:9; repo/results/gate6/split_v2/report_v2.md:24 | Quantitative source tables use same format as favorable zero/low-leakage rows. Recomputed values and all thresholds listed in Leg2 table above; outline does not enumerate these higher-leakage thresholds. |
| Independent-encoder calibration reports high heldout fractions at random/linked-pair percentile thresholds. | repo/results/gate6/report_independent_encoder.md:20 | All six reported fractions exceed10%; stated numerically in same table. Exact random sample and full precision adaptive cutoffs absent; threshold calibration partly NOT AVAILABLE. |
| Whole clusters chain into large groups below locked tau; problem novelty is not topic novelty. | repo/docs/packages/P1_binding_table/gate6_report.md:19; repo/docs/packages/P1_binding_table/gate6_report.md:42 | Explicit measured largest-cluster shares and topic limit in diagnosis alongside favorable leakage results. |
| Random control passes20 times, and some random pairs pass some tests. | repo/docs/packages/P1_binding_table/gate7_report.md:15; repo/docs/packages/P1_binding_table/gate7_report.md:18; repo/docs/OUTLINE.md:105 | Black report gives exact20 count and nonzero chance level in same numerical results format. Red mirror instead says unrelated antigens are never bound; that wording does not preserve the measured nonzero result. |
| Functional panel positives may include suite false passes; parent-specific cross-problem false-pass rate is unmeasured. | repo/docs/packages/P1_binding_table/gate7_report.md:31 | Explicit assumption below results; its magnitude is not measured for these parents. |
| Controls shown as0.000 retain nonzero passing counts at several levels. | repo/docs/OUTLINE.md:94; repo/docs/packages/P1_binding_table/gate5_report.md:25 | Package uses rounded decimals; outline says controls fall to zero. Exact positive rates are in SA-8. |
| The first runner is described as giving timeouts under load and empty input for some read patterns. | repo/docs/packages/P1_binding_table/P1_PACKAGE.md:65 | Explicit operational failure beside favorable replacement-runner metrics. No execution was attempted. |
| Gate5/gate7 verification billing exceeds prelaunch estimates and interim extrapolation failed. | repo/docs/packages/P1_binding_table/P1_PACKAGE.md:68; repo/docs/packages/P1_binding_table/P1_PACKAGE.md:70 | Measured and estimated costs displayed together; ledger sums verified, execution explanations not independently observed. |


**Explicit unverified assumptions.** To avoid selecting only some limits, every bullet under "What was assumed, and what is not known" in the six named reports is transcribed below with its line. These are parsed statements, not endorsements or independently established facts. This also includes assumptions without a number.

| Source | Parsed assumption | Disclosure |
|---|---|---|
| repo/docs/packages/P1_binding_table/gate1_report.md:88 | The statement rules for special judges, interactive problems and tolerances are patterns, not a checker. They exclude 8,068 problems, and some of those have a unique answer. No sample of the excluded problems has been read. The controls catch the opposite error, a problem with several valid answers that the patterns missed, through reference disagreement, and found 435. | Explicitly labelled unverified/unknown in assumptions, rather than a favorable-result claim. |
| repo/docs/packages/P1_binding_table/gate1_report.md:89 | Problems with decimal output are excluded as a class, because the comparison is exact on tokens. That removes problems whose answers are real numbers. | Explicitly labelled unverified/unknown in assumptions, rather than a favorable-result claim. |
| repo/docs/packages/P1_binding_table/gate1_report.md:90 | The mutant survival rate is an upper bound on the false-pass rate: equivalent mutants (a deleted line that changes nothing, a constant in code that does not run) are counted. Strengthening moved it from 0.142 to 0.137, which says that the surviving mutants are mostly not distinguishable by integer perturbations, and says nothing about how many are equivalent. | Explicitly labelled unverified/unknown in assumptions, rather than a favorable-result claim. |
| repo/docs/packages/P1_binding_table/gate1_report.md:91 | Survival does not fall as the number of tests rises: 0.155 for 3 to 5 tests, 0.104 for 6 to 11, 0.092 for 12 to 23, 0.142 for 24 to 40. The count of tests is a poor measure of strength; 6,577 of the 6,961 certified problems have 24 to 40 original tests, so test count gives almost no contrast between strata. | Explicitly labelled unverified/unknown in assumptions, rather than a favorable-result claim. |
| repo/docs/packages/P1_binding_table/gate1_report.md:92 | 9,469 of the 113,409 new tests rest on one reference, because the problem has one passing reference. They are labelled `strengthened_ref1`. | Explicitly labelled unverified/unknown in assumptions, rather than a favorable-result claim. |
| repo/docs/packages/P1_binding_table/gate1_report.md:93 | New inputs are integer perturbations of existing inputs. They stay inside the input format only when the references accept them, which the acceptance rule checks, and they are not guaranteed to stay inside the stated constraints. | Explicitly labelled unverified/unknown in assumptions, rather than a favorable-result claim. |
| repo/docs/packages/P1_binding_table/gate1_report.md:94 | A program can read system files in the sandbox (`/usr`, `/etc`, the Python environment); it cannot see the home, scratch or project directories. The sandbox uses user, process, network, IPC and UTS namespaces, a read-only host, memory-backed writable areas and resource limits. It is not a virtual machine: the kernel is shared, and no system-call filter is installed because the Landlock security module is not enabled on these nodes. | Explicitly labelled unverified/unknown in assumptions, rather than a favorable-result claim. |
| repo/docs/packages/P1_binding_table/gate1_report.md:95 | The 3,555 uncertified problems have a suite and no reference. A generated program that passes every test certifies a problem; until then its label rests on the suite alone. | Explicitly labelled unverified/unknown in assumptions, rather than a favorable-result claim. |
| repo/docs/packages/P1_binding_table/gates234_report.md:48 | Clonotype structure is defined on token 3-grams; no identifier-normalised or syntax-tree definition was tried. | Explicitly labelled unverified/unknown in assumptions, rather than a favorable-result claim. |
| repo/docs/packages/P1_binding_table/gates234_report.md:49 | Parents are at most 5 per problem, the leaders of the largest passing clonotypes at 0.80; 12 positions per parent, one per equal slice of the eligible tokens, at random with a seed from the parent id; at most 10 compilable alternatives per position; at most 40 typed variants; 160 per parent. | Explicitly labelled unverified/unknown in assumptions, rather than a favorable-result claim. |
| repo/docs/packages/P1_binding_table/gates234_report.md:50 | A position is classified only with 5 or more alternatives; tolerant means at least half pass every test, intolerant none, mixed otherwise. | Explicitly labelled unverified/unknown in assumptions, rather than a favorable-result claim. |
| repo/docs/packages/P1_binding_table/gates234_report.md:51 | Adjudication takes the parent as reference on fresh inputs made by integer perturbation of the problem's inputs. A parent that passes the suite can itself be wrong on an input outside the suite. Problems whose inputs have fewer than two small integers get no fresh input (17.1% of the sample). | Explicitly labelled unverified/unknown in assumptions, rather than a favorable-result claim. |
| repo/docs/packages/P1_binding_table/gates234_report.md:52 | Verifier error was measured over all strata together; the split by suite strength (the S1 strata) has not been computed. | Explicitly labelled unverified/unknown in assumptions, rather than a favorable-result claim. |
| repo/docs/packages/P1_binding_table/gates234_report.md:53 | Lineage pass rates are measured on all 11,065 problems and are not comparable to the lineage screen, which used 181 certified problems of one source. | Explicitly labelled unverified/unknown in assumptions, rather than a favorable-result claim. |
| repo/docs/packages/P1_binding_table/gates234_report.md:54 | The uncertified problems with no passing program (2,204) have a suite and no program that satisfies it. | Explicitly labelled unverified/unknown in assumptions, rather than a favorable-result claim. |
| repo/docs/packages/P1_binding_table/gate4b_report.md:46 | A position is a token of the parent program that is not whitespace; its alternatives are the first 20 of the 80 most likely replacements, by one frozen code model, for which the whole program still compiles. A replacement that breaks the syntax is therefore not among them, so an essential position is not simply a position where any change breaks the syntax. | Explicitly labelled unverified/unknown in assumptions, rather than a favorable-result claim. |
| repo/docs/packages/P1_binding_table/gate4b_report.md:47 | A position is classified only with 5 or more alternatives; 797,659 of 4,969,097 positions (0.161) are not classified. Essential means none of the alternatives passes every test, neutral means all of them do, and interface means some do. | Explicitly labelled unverified/unknown in assumptions, rather than a favorable-result claim. |
| repo/docs/packages/P1_binding_table/gate4b_report.md:48 | The classes describe what the suite can see. A position in code that no test exercises is neutral, whatever its function, and the share of such positions has not been measured. The class shares differ by the source of the tests (essential 0.506 for public tests to 0.610 for generated tests), which is consistent with the strength of the verifier setting what is visible. | Explicitly labelled unverified/unknown in assumptions, rather than a favorable-result claim. |
| repo/docs/packages/P1_binding_table/gate4b_report.md:49 | The suite's false-pass rate (suite errors, 0.107 of the checkable declared-break variants in gate 4) applies to the alternatives that pass every test, so some alternatives counted as passing are wrong programs. The effect on the interface set has not been measured. | Explicitly labelled unverified/unknown in assumptions, rather than a favorable-result claim. |
| repo/docs/packages/P1_binding_table/gate4b_report.md:50 | The typed variants were verified and are stored with the alternatives, and were not analysed here. | Explicitly labelled unverified/unknown in assumptions, rather than a favorable-result claim. |
| repo/docs/packages/P1_binding_table/gate4b_report.md:51 | Only the top 20 alternatives are scanned. A replacement the code model finds unlikely is not tested, so the essential class is relative to that proposal set. | Explicitly labelled unverified/unknown in assumptions, rather than a favorable-result claim. |
| repo/docs/packages/P1_binding_table/gate5_report.md:63 | Positions are drawn uniformly without replacement among the interface positions of a parent (arm A and B), among all positions that have alternatives (arm C), and an alternative uniformly among those allowed. Two edits can fall in the same statement. | Explicitly labelled unverified/unknown in assumptions, rather than a favorable-result claim. |
| repo/docs/packages/P1_binding_table/gate5_report.md:64 | Variants are distinct within a level of one parent and one arm; across arms they are not compared. | Explicitly labelled unverified/unknown in assumptions, rather than a favorable-result claim. |
| repo/docs/packages/P1_binding_table/gate5_report.md:65 | The adjudication measures disagreement with the parent on fresh inputs. A variant that is not equivalent can be right where the parent is wrong, and the parent can be wrong on a fresh input although it passes the suite. The adjudication covers the problems that allow a fresh input (82% to 91% of the samples by level) and stage 3 variants were not sampled. | Explicitly labelled unverified/unknown in assumptions, rather than a favorable-result claim. |
| repo/docs/packages/P1_binding_table/gate5_report.md:66 | The share of passing variants below Jaccard 0.8 says they differ from the parent as clonotypes do at the rule of gate 3. They can be similar to each other. | Explicitly labelled unverified/unknown in assumptions, rather than a favorable-result claim. |
| repo/docs/packages/P1_binding_table/gate5_report.md:67 | The whole-interface level pools parents with different interface sizes (25 to 310 positions), so its edit distance is not one number. | Explicitly labelled unverified/unknown in assumptions, rather than a favorable-result claim. |
| repo/docs/packages/P1_binding_table/gate5_report.md:68 | Arm D shows rescue of an essential edit in less than 1% of the combinations, and the draw gives one essential edit per variant, so the share does not say how many essential positions can be edited together. | Explicitly labelled unverified/unknown in assumptions, rather than a favorable-result claim. |
| repo/docs/packages/P1_binding_table/gate5_report.md:69 | The balance threshold of 0.30 was set before the results; a different threshold gives a different top-up. The pooled balance mixes arms with different compositions: arm A is 69% of the variants at 2 edits and contributes the passing variants, and arms B, C and D contribute the failing ones. | Explicitly labelled unverified/unknown in assumptions, rather than a favorable-result claim. |
| repo/docs/packages/P1_binding_table/gate6_report.md:46 | The statement cosine of the TLM encoder is the standardised cosine at layer 14 and was chosen before the layer re-test of the training step; if the layer changes, the leakage is measured again for that split (rule 2). | Explicitly labelled unverified/unknown in assumptions, rather than a favorable-result claim. |
| repo/docs/packages/P1_binding_table/gate6_report.md:47 | The statement cosine of the TLM encoder is a measure of similarity of statements. The passing share of gate 7 puts a scale on it: a parent passes the tests of a neighbour in 59% of the pairs at cosine 0.8 to 0.9 and in 3.7% at 0.7 to 0.8. | Explicitly labelled unverified/unknown in assumptions, rather than a favorable-result claim. |
| repo/docs/packages/P1_binding_table/gate6_report.md:48 | The independent encoder was not used to build the split. Adding its links (cosine at least 0.90) to the rule would move the 43 problems that have such a neighbour and would also link topic neighbours; that is a change of the locked rule and is not made. | Explicitly labelled unverified/unknown in assumptions, rather than a favorable-result claim. |
| repo/docs/packages/P1_binding_table/gate6_report.md:49 | The 25 held-out problems flagged by functional evidence were removed from the held-out set on 26 November 2026, in split v2 (next section). The locked split of 25 November (v1) is kept for the record. | Explicitly labelled unverified/unknown in assumptions, rather than a favorable-result claim. |
| repo/docs/packages/P1_binding_table/gate6_report.md:50 | The reading covered 12 of 138 disputed pairs and the 11 most similar pairs; it is a sample and is not a classification of all pairs. | Explicitly labelled unverified/unknown in assumptions, rather than a favorable-result claim. |
| repo/docs/packages/P1_binding_table/gate6_report.md:51 | A post-lock stream of problems is not part of this gate. | Explicitly labelled unverified/unknown in assumptions, rather than a favorable-result claim. |
| repo/docs/packages/P1_binding_table/gate7_report.md:30 | The 20 nearest problems are taken by the cosine of the TLM encoder at layer 14, standardised; a neighbour by another measure is not tested here. | Explicitly labelled unverified/unknown in assumptions, rather than a favorable-result claim. |
| repo/docs/packages/P1_binding_table/gate7_report.md:31 | A parent that passes the tests of a neighbour is called a solution of that problem. It passes the suite, and the false-pass rate of the suite (gate 5 adjudication, 4.5% to 25.8% by edit-distance stratum for edited variants, not measured for parents against other problems) can make some of the 9,208 pairs wrong. | Explicitly labelled unverified/unknown in assumptions, rather than a favorable-result claim. |
| repo/docs/packages/P1_binding_table/gate7_report.md:32 | The verdict counts the test runs of the neighbour with the input read from a file and the time limit of the neighbour. | Explicitly labelled unverified/unknown in assumptions, rather than a favorable-result claim. |
| repo/docs/packages/P1_binding_table/gate7_report.md:33 | The random problems are drawn uniformly from all 11,065 problems and not matched to the parent in difficulty or in length of the tests. | Explicitly labelled unverified/unknown in assumptions, rather than a favorable-result claim. |
| repo/docs/packages/P1_binding_table/gate7_report.md:34 | The functional leakage across the split derived from these pairs is in the report of gate 6. | Explicitly labelled unverified/unknown in assumptions, rather than a favorable-result claim. |


No trained retrieval metric at or near its random level is present in P1. The random-problem pass rate above is the measured control, not a retrieval score. Source: P1 scope and CL-6 table recount.

**Other observations outside the numbered checks.** These are descriptions of retained artifacts; no opinion is offered.

| Evidence | Observation |
|---|---|
| repo/docs/packages/P1_binding_table/gate1_report.md:58 vs :88 | The same report says a 24-problem exclusion sample was read and later says no sample has been read. |
| repo/docs/packages/P1_binding_table/gates234_report.md:48; bundle/tables/clonotype_levels.jsonl; repo/results/gate3/clonotype_levels.md | The report says no identifier-normalised or syntax-tree definition was tried; retained clonotype-level tables include names and tree results. |
| repo/docs/packages/P1_binding_table/gates234_report.md:52; repo/results/gate4/verifier_error_strata.json | The report says the suite-strength error split has not been computed, while retained per-stratum results exist. |
| repo/results/gate1/dedup_record.jsonl:4130,4134,5632,5637; repo/scripts/gate1/dedup.py:82 | Four deduplication records have jaccard=-1, a sentinel used for a transitive cluster relation lacking a directly stored edge. This is not a negative measured Jaccard. Counts reproduce; original removed statements are unavailable. |
| repo/docs/packages/P1_binding_table/gate1_report.md:58; command python3 /tmp/a1_early_analysis.py | The reported 95% Wilson interval27%-66% for11/24 does not equal the independently computed ordinary Wilson interval27.89105835168143%-64.92544644689336% (28%-65% rounded to nearest whole percent). No alternative Wilson convention is specified. |
| repo/docs/packages/P1_binding_table/gate5_report.md:28 | Stage1 armA exact passing/below0.8 counts differ from narrative; seeCL-4-T28. |
| repo/docs/packages/P1_binding_table/gate5_report.md:67 | Full-interface level lower endpoint5 versus stated25; seeCL-4-P67. |
| repo/docs/OUTLINE.md:94; bundle/tables/gate5_cells.csv | The outline combines final library size with 6.8million armA passing and3.7million below0.8. No single stage snapshot (including or excluding full) jointly rounds to6.8and3.7 million at one-decimal precision. Stage1+2 including full, the adjudication snapshot, has6797459 passing and3778230 below0.8; final including full has6960153 and3937530. CL-4-P59 arithmetic uses stages1+2, explicitly consistent with gate5_report.md:41and65; it is not the finalstage3 library. |
| repo/docs/OUTLINE.md:94; repo/docs/packages/P1_binding_table/gate5_report.md:26; bundle/tables/gate5_cells.csv | Outline unqualified all-edits-passed-alone >=94percent up to6edits is false if armA is included. ArmA at6=1060742/1169456; allarms=1061306/1170024. Package quantity row26 explicitly says additivity armsB,C,D; this restricted quantity is consistent, with pooled564/568 and armB64/68. The scope qualifier is lost in the outline. |
| Artifact analysis | {'scope': 'Molecular mirror', 'note': 'No ::: mol blocks exist in the six package gate reports. OUTLINE R2/R3 blocks are lines 86-92 and 100-106. Their published quantitative attributions are listed separately above; the laboratory reading at line 105 makes a factual zero-random-binding analogy that conflicts with the measured nonzero random panel (root gate7 check).'} |
| repo/figures/P1/make_source_data.py:34 groups n_tests_kept; repo/source_data/P1/fig2c_tests_per_problem.csv; bundle/tables/problems.csv; repo/docs/packages/P1_binding_table/P1_PACKAGE.md:28 calls for tests per problem; repo/docs/packages/P1_binding_table/figure2_legends.md:11 only describes fraction-of-tests panel; repo/figures/P1/make_figures.py:38-42 reads only failing-fraction CSV and never reads test-count CSV. | {'scope': 'Source-data semantic discrepancy; no incorrect plotted full-suite distribution is asserted in current legend', 'evidence': 'repo/figures/P1/make_source_data.py:34 groups n_tests_kept; repo/source_data/P1/fig2c_tests_per_problem.csv; bundle/tables/problems.csv; repo/docs/packages/P1_binding_table/P1_PACKAGE.md:28 calls for tests per problem; repo/docs/packages/P1_binding_table/figure2_legends.md:11 only describes fraction-of-tests panel; repo/figures/P1/make_figures.py:38-42 reads only failing-fraction CSV and never reads test-count CSV.', 'computed': {'n_problems': 11065, 'n_missing_kept': 549, 'missing_kept_recovered': 549, 'n_recovered': 549, 'n_strengthened': 6272, 'n_kept_differs_from_full': 5817, 'n_full_missing': 0, 'plotted_rows_total_problems': 10516, 'n_kept_tests_total': 369805.0, 'n_full_tests_total': 512017, 'n_new_tests_total': 122148, 'full_mean': 46.27356529597831, 'kept_mean': 35.16593761886649, 'full_hist': {'3': 543, '4': 168, '5': 114, '6': 50, '7': 42, '8': 38, '9': 18, '10': 92, '11': 20, '12': 14, '13': 11, '14': 8, '15': 14, '16': 12, '17': 6, '18': 10, '19': 11, '20': 12, '21': 9, '22': 10, '23': 90, '24': 63, '25': 31, '26': 19, '27': 17, '28': 13, '29': 18, '30': 19, '31': 13, '32': 23, '33': 12, '34': 23, '35': 16, '36': 14, '37': 10, '38': 15, '39': 12, '40': 3520, '41': 22, '42': 21, '43': 14, '44': 14, '45': 7, '46': 16, '47': 22, '48': 19, '49': 21, '50': 17, '51': 15, '52': 21, '53': 21, '54': 29, '55': 22, '56': 24, '57': 24, '58': 20, '59': 30, '60': 5556}, 'kept_hist': {'3': 627, '4': 222, '5': 139, '6': 62, '7': 51, '8': 42, '9': 29, '10': 101, '11': 26, '12': 23, '13': 16, '14': 17, '15': 21, '16': 19, '17': 6, '18': 15, '19': 7, '20': 14, '21': 9, '22': 8, '23': 6, '24': 5, '25': 4, '26': 8, '27': 7, '28': 9, '29': 14, '30': 10, '31': 3, '32': 16, '33': 8, '34': 17, '35': 11, '36': 5, '37': 9, '38': 9, '39': 12, '40': 8909}}, 'finding': 'The test-count source table reproduces its producer exactly, but summarizes original suites of the base set, excludes all recovered problems, and is unused by the current rendering program. It should not be read as the distribution of final strengthened suites. Retain PASS for numeric reproduction, disclose this limitation separately.'} |
| repo/docs/packages/P1_binding_table/gate7_report.md:18; python3 /tmp/a1_gate7_profile_check.py | The alleged failed-test-run profile includes successful pairs. Rank1 all-run passing-letter share is0.34368865100000134; failed-pair-only share is0.05300491287363684. The numeric table reproduces for its actual all-run denominator. |
| repo/docs/packages/P1_binding_table/gate7_report.md:26; python3 /tmp/a1_root.py | Partial-test counts are3844,17546,19523,36007 (sum76920), versus3844,17547,19525,36020 (sum76936) in prose; rounded shares agree. |
| repo/docs/OUTLINE.md:94; python3 /tmp/a1_gate5_analysis.py | Stage-specific armA passing/below0.8 totals do not jointly round to6.8million/3.7million. The final table is6960153/3937530; stages1+2 are6797459/3778230; stage1 is6744693/3726566. |
| repo/docs/OUTLINE.md:108; repo/docs/packages/P1_binding_table/gate6_report.md:53 | OUTLINE R3 describes v1; the gate6 report later documents v2. The versions have different heldout counts and leakage fractions. |
| repo/figures/P1/make_source_data.py:34; python3 /tmp/a1_tests_histogram_check.py | The tests-per-problem CSV groups n_tests_kept, which equals original test count for10516 nonmissing rows and is blank for all549 recovered rows. It totals369805 original tests, while final suites total512017 over11065 problems (mean46.27356529597831). The current rendering script does not read this histogram, and rendering is outside audit scope. |
| repo/scripts/gate3/gate3.py:20; SA-5 | Program clonotypes are greedy clusters around earlier representatives and depend on input order; statement clusters in gate6 are graph connected components. The audit reproduced the declared greedy parent-selection procedure. |
| repo/scripts/gate6/gate6_embed_split.py:52; repo/docs/packages/P1_binding_table/gate6_report.md:10 | Statement-feature standardisation is fit across all problems before the split. This preprocessing is stated in the report and uses no labels according to static code. |
| repo/results/gate6/reading_sample.md:3; python3 /tmp/a1_reading_criterion_check.py | The138 candidate count refers to TLM cosine of the same nearest-BGE pair, not the maximum TLM similarity to any training problem. Applying the latter criterion measures a different quantity. |


**Molecular mirror.** Numeric attributions were checked against the bundled papers, without external searching. The dtSFM80% cluster threshold is found on PDF page24; the six-SFM10% leakage exclusion rule is found on PDF page11 of the vibe-coding manuscript. Mason9-of10 and both Taft attributions are NOT AVAILABLE because those papers are absent. Vaswani is present but no corresponding P1 R2/R3 red numeric attribution required it. Detailed per-attribution rows are CL-9-*; the PDF skill was used for extraction and visual inspection.

**All v1 crossing recorded program-target pairs.** Source: `bundle/tables/gate7_runs.csv.gz`, filtered to all-pass verdicts and unequal v1 roles by `python3 /tmp/a1_extra.py`. These202 rows are51 ordered problem pairs; no such row crosses v2. A pass here means the recorded table contains only `p` verdict letters, with a verdict length matching the full-suite metadata; no program was run.

| Parent program id | Program role v1 | Target problem | Target role v1 | Recorded cosine |
|---|---|---|---|---|
| taco:train:00001:1485\|yicoder9b\|0 | train | code_contests:train:00031:202 | heldout | 0.6802 |
| taco:train:00001:1485\|phi4\|1 | train | code_contests:train:00031:202 | heldout | 0.6802 |
| taco:train:00001:1485\|deepseek67b\|11 | train | code_contests:train:00031:202 | heldout | 0.6802 |
| taco:train:00001:1485\|deepseek67b\|7 | train | code_contests:train:00031:202 | heldout | 0.6802 |
| taco:train:00001:1485\|yicoder9b\|1 | train | code_contests:train:00031:202 | heldout | 0.6802 |
| code_contests:train:00012:279\|phi4\|0 | heldout | code_contests:train:00027:190 | train | 0.6412 |
| code_contests:train:00012:279\|phi4\|1 | heldout | code_contests:train:00027:190 | train | 0.6412 |
| code_contests:train:00012:279\|phi4\|2 | heldout | code_contests:train:00027:190 | train | 0.6412 |
| code_contests:train:00012:279\|phi4\|3 | heldout | code_contests:train:00027:190 | train | 0.6412 |
| code_contests:train:00012:279\|phi4\|4 | heldout | code_contests:train:00027:190 | train | 0.6412 |
| code_contests:train:00028:270\|granite8b\|6 | heldout | code_contests:train:00007:217 | train | 0.0887 |
| code_contests:train:00020:311\|deepseek67b\|0 | train | code_contests:train:00025:168 | heldout | 0.5123 |
| code_contests:train:00020:311\|deepseek67b\|1 | train | code_contests:train:00025:168 | heldout | 0.5123 |
| code_contests:train:00020:311\|deepseek67b\|3 | train | code_contests:train:00025:168 | heldout | 0.5123 |
| code_contests:train:00020:311\|phi4\|0 | train | code_contests:train:00025:168 | heldout | 0.5123 |
| code_contests:train:00020:311\|granite8b\|7 | train | code_contests:train:00025:168 | heldout | 0.5123 |
| taco:train:00008:493\|phi4\|2 | heldout | code_contests:train:00011:297 | train | -0.2891 |
| code_contests:train:00027:242\|deepseek67b\|2 | heldout | taco:train:00004:1535 | train | 0.5326 |
| code_contests:train:00027:242\|phi4\|1 | heldout | taco:train:00004:1535 | train | 0.5326 |
| code_contests:train:00027:242\|qwen32b\|6 | heldout | taco:train:00004:1535 | train | 0.5326 |
| code_contests:train:00027:242\|granite8b\|8 | heldout | taco:train:00004:1535 | train | 0.5326 |
| code_contests:train:00027:242\|granite8b\|1 | heldout | taco:train:00004:1535 | train | 0.5326 |
| code_contests:train:00033:173\|deepseek67b\|2 | heldout | taco:train:00004:1535 | train | 0.5483 |
| code_contests:train:00033:173\|qwen15b\|4 | heldout | taco:train:00004:1535 | train | 0.5483 |
| code_contests:train:00033:173\|deepseek67b\|11 | heldout | taco:train:00004:1535 | train | 0.5483 |
| code_contests:train:00033:173\|phi4\|2 | heldout | taco:train:00004:1535 | train | 0.5483 |
| code_contests:train:00033:173\|granite8b\|0 | heldout | taco:train:00004:1535 | train | 0.5483 |
| code_contests:train:00017:127\|qwen32b\|4 | train | code_contests:train:00027:15 | heldout | 0.4759 |
| code_contests:train:00017:127\|qwen32b\|5 | train | code_contests:train:00027:15 | heldout | 0.4759 |
| code_contests:train:00017:127\|yicoder9b\|0 | train | code_contests:train:00027:15 | heldout | 0.4759 |
| code_contests:train:00017:127\|deepseek67b\|0 | train | code_contests:train:00027:15 | heldout | 0.4759 |
| code_contests:train:00017:127\|deepseek67b\|1 | train | code_contests:train:00027:15 | heldout | 0.4759 |
| taco:train:00003:1461\|phi4\|0 | heldout | taco:train:00002:1994 | train | 0.6848 |
| taco:train:00003:1461\|phi4\|3 | heldout | taco:train:00002:1994 | train | 0.6848 |
| taco:train:00003:1461\|deepseek67b\|0 | heldout | taco:train:00002:1994 | train | 0.6848 |
| taco:train:00003:1461\|deepseek67b\|1 | heldout | taco:train:00002:1994 | train | 0.6848 |
| taco:train:00003:1461\|deepseek67b\|2 | heldout | taco:train:00002:1994 | train | 0.6848 |
| code_contests:train:00012:279\|phi4\|0 | heldout | taco:train:00004:728 | train | 0.6311 |
| code_contests:train:00012:279\|phi4\|1 | heldout | taco:train:00004:728 | train | 0.6311 |
| code_contests:train:00012:279\|phi4\|2 | heldout | taco:train:00004:728 | train | 0.6311 |
| code_contests:train:00012:279\|phi4\|3 | heldout | taco:train:00004:728 | train | 0.6311 |
| code_contests:train:00012:279\|phi4\|4 | heldout | taco:train:00004:728 | train | 0.6311 |
| taco:train:00002:633\|granite8b\|12 | train | code_contests:train:00033:173 | heldout | 0.5527 |
| taco:train:00002:633\|qwen7b\|13 | train | code_contests:train:00033:173 | heldout | 0.5527 |
| code_contests:train:00024:21\|phi4\|2 | train | code_contests:train:00033:173 | heldout | 0.4589 |
| code_contests:train:00024:21\|phi4\|11 | train | code_contests:train:00033:173 | heldout | 0.4589 |
| code_contests:train:00014:290\|deepseek67b\|14 | train | code_contests:train:00033:173 | heldout | 0.5882 |
| code_contests:train:00014:290\|phi4\|3 | train | code_contests:train:00033:173 | heldout | 0.5882 |
| code_contests:train:00014:290\|qwen15b\|0 | train | code_contests:train:00033:173 | heldout | 0.5882 |
| code_contests:train:00014:290\|qwen15b\|5 | train | code_contests:train:00033:173 | heldout | 0.5882 |
| code_contests:train:00014:290\|qwen32b\|1 | train | code_contests:train:00033:173 | heldout | 0.5882 |
| code_contests:train:00035:331\|phi4\|5 | heldout | code_contests:train:00008:168 | train | -0.0976 |
| code_contests:train:00037:57\|phi4\|0 | heldout | code_contests:train:00004:280 | train | 0.5648 |
| code_contests:train:00037:57\|qwen32b\|1 | heldout | code_contests:train:00004:280 | train | 0.5648 |
| code_contests:train:00037:57\|yicoder9b\|0 | heldout | code_contests:train:00004:280 | train | 0.5648 |
| code_contests:train:00037:57\|deepseek67b\|9 | heldout | code_contests:train:00004:280 | train | 0.5648 |
| code_contests:train:00037:57\|deepseek67b\|10 | heldout | code_contests:train:00004:280 | train | 0.5648 |
| code_contests:train:00006:8\|phi4\|2 | train | taco:train:00000:603 | heldout | 0.4608 |
| code_contests:train:00006:8\|phi4\|3 | train | taco:train:00000:603 | heldout | 0.4608 |
| code_contests:train:00006:8\|phi4\|4 | train | taco:train:00000:603 | heldout | 0.4608 |
| code_contests:train:00006:8\|phi4\|5 | train | taco:train:00000:603 | heldout | 0.4608 |
| code_contests:train:00006:8\|phi4\|6 | train | taco:train:00000:603 | heldout | 0.4608 |
| taco:train:00001:2084\|phi4\|1 | train | taco:train:00000:603 | heldout | 0.6283 |
| taco:train:00001:2084\|phi4\|6 | train | taco:train:00000:603 | heldout | 0.6283 |
| taco:train:00001:2084\|phi4\|8 | train | taco:train:00000:603 | heldout | 0.6283 |
| taco:train:00001:2084\|phi4\|12 | train | taco:train:00000:603 | heldout | 0.6283 |
| taco:train:00005:741\|deepseek67b\|4 | heldout | taco:train:00000:1921 | train | 0.638 |
| taco:train:00005:741\|granite8b\|5 | heldout | taco:train:00000:1921 | train | 0.638 |
| taco:train:00005:741\|granite8b\|6 | heldout | taco:train:00000:1921 | train | 0.638 |
| taco:train:00005:741\|phi4\|4 | heldout | taco:train:00000:1921 | train | 0.638 |
| taco:train:00005:741\|qwen32b\|3 | heldout | taco:train:00000:1921 | train | 0.638 |
| code_contests:train:00009:25\|qwen7b\|5 | heldout | taco:train:00000:1921 | train | 0.5936 |
| code_contests:train:00009:25\|yicoder9b\|5 | heldout | taco:train:00000:1921 | train | 0.5936 |
| code_contests:train:00009:25\|deepseek67b\|2 | heldout | taco:train:00000:1921 | train | 0.5936 |
| code_contests:train:00009:25\|deepseek67b\|4 | heldout | taco:train:00000:1921 | train | 0.5936 |
| code_contests:train:00009:25\|deepseek67b\|5 | heldout | taco:train:00000:1921 | train | 0.5936 |
| code_contests:train:00001:178\|deepseek67b\|0 | heldout | code_contests:train:00026:313 | train | 0.5256 |
| code_contests:train:00001:178\|granite8b\|0 | heldout | code_contests:train:00026:313 | train | 0.5256 |
| code_contests:train:00001:178\|granite8b\|2 | heldout | code_contests:train:00026:313 | train | 0.5256 |
| code_contests:train:00001:178\|granite8b\|1 | heldout | code_contests:train:00026:313 | train | 0.5256 |
| code_contests:train:00001:178\|deepseek67b\|5 | heldout | code_contests:train:00026:313 | train | 0.5256 |
| code_contests:train:00026:269\|phi4\|0 | train | code_contests:train:00034:8 | heldout | 0.4322 |
| code_contests:train:00026:269\|yicoder9b\|0 | train | code_contests:train:00034:8 | heldout | 0.4322 |
| code_contests:train:00026:269\|deepseek67b\|5 | train | code_contests:train:00034:8 | heldout | 0.4322 |
| code_contests:train:00026:269\|yicoder9b\|5 | train | code_contests:train:00034:8 | heldout | 0.4322 |
| code_contests:train:00026:269\|qwen15b\|2 | train | code_contests:train:00034:8 | heldout | 0.4322 |
| code_contests:train:00024:108\|granite8b\|0 | train | code_contests:train:00001:178 | heldout | 0.5685 |
| code_contests:train:00024:108\|deepseek67b\|1 | train | code_contests:train:00001:178 | heldout | 0.5685 |
| code_contests:train:00024:108\|granite8b\|4 | train | code_contests:train:00001:178 | heldout | 0.5685 |
| code_contests:train:00024:108\|granite8b\|14 | train | code_contests:train:00001:178 | heldout | 0.5685 |
| code_contests:train:00024:108\|phi4\|4 | train | code_contests:train:00001:178 | heldout | 0.5685 |
| code_contests:train:00026:313\|deepseek67b\|6 | train | code_contests:train:00001:178 | heldout | 0.5256 |
| code_contests:train:00026:313\|granite8b\|11 | train | code_contests:train:00001:178 | heldout | 0.5256 |
| code_contests:train:00026:313\|deepseek67b\|2 | train | code_contests:train:00001:178 | heldout | 0.5256 |
| code_contests:train:00026:313\|phi4\|1 | train | code_contests:train:00001:178 | heldout | 0.5256 |
| code_contests:train:00026:313\|qwen32b\|2 | train | code_contests:train:00001:178 | heldout | 0.5256 |
| code_contests:train:00025:168\|deepseek67b\|0 | heldout | code_contests:train:00020:311 | train | 0.5123 |
| code_contests:train:00025:168\|granite8b\|1 | heldout | code_contests:train:00020:311 | train | 0.5123 |
| code_contests:train:00025:168\|granite8b\|13 | heldout | code_contests:train:00020:311 | train | 0.5123 |
| code_contests:train:00025:168\|deepseek67b\|4 | heldout | code_contests:train:00020:311 | train | 0.5123 |
| code_contests:train:00031:202\|yicoder9b\|0 | heldout | taco:train:00001:1485 | train | 0.6802 |
| code_contests:train:00031:202\|deepseek67b\|0 | heldout | taco:train:00001:1485 | train | 0.6802 |
| code_contests:train:00031:202\|phi4\|4 | heldout | taco:train:00001:1485 | train | 0.6802 |
| code_contests:train:00031:202\|qwen32b\|0 | heldout | taco:train:00001:1485 | train | 0.6802 |
| code_contests:train:00031:202\|qwen7b\|6 | heldout | taco:train:00001:1485 | train | 0.6802 |
| code_contests:train:00008:86\|phi4\|8 | train | code_contests:train:00018:150 | heldout | 0.5064 |
| code_contests:train:00008:86\|phi4\|12 | train | code_contests:train:00018:150 | heldout | 0.5064 |
| code_contests:train:00018:150\|deepseek67b\|4 | heldout | code_contests:train:00008:86 | train | 0.5064 |
| code_contests:train:00018:150\|deepseek67b\|5 | heldout | code_contests:train:00008:86 | train | 0.5064 |
| code_contests:train:00018:150\|qwen32b\|2 | heldout | code_contests:train:00008:86 | train | 0.5064 |
| code_contests:train:00018:150\|qwen32b\|8 | heldout | code_contests:train:00008:86 | train | 0.5064 |
| code_contests:train:00021:206\|phi4\|1 | heldout | code_contests:train:00021:207 | train | 0.024 |
| code_contests:train:00012:93\|phi4\|6 | heldout | taco:train:00000:460 | train | 0.496 |
| code_contests:train:00012:93\|phi4\|10 | heldout | taco:train:00000:460 | train | 0.496 |
| code_contests:train:00020:65\|phi4\|1 | heldout | taco:train:00000:460 | train | 0.4463 |
| taco:train:00006:2588\|deepseek67b\|0 | heldout | code_contests:train:00025:194 | train | -0.055 |
| code_contests:train:00023:340\|phi4\|0 | train | taco:train:00005:741 | heldout | 0.5865 |
| code_contests:train:00023:340\|phi4\|1 | train | taco:train:00005:741 | heldout | 0.5865 |
| code_contests:train:00023:340\|phi4\|2 | train | taco:train:00005:741 | heldout | 0.5865 |
| code_contests:train:00023:340\|phi4\|3 | train | taco:train:00005:741 | heldout | 0.5865 |
| code_contests:train:00023:340\|phi4\|4 | train | taco:train:00005:741 | heldout | 0.5865 |
| taco:train:00000:1921\|deepseek67b\|2 | train | taco:train:00005:741 | heldout | 0.638 |
| taco:train:00000:1921\|granite8b\|13 | train | taco:train:00005:741 | heldout | 0.638 |
| taco:train:00000:1921\|phi4\|0 | train | taco:train:00005:741 | heldout | 0.638 |
| taco:train:00000:1921\|phi4\|1 | train | taco:train:00005:741 | heldout | 0.638 |
| taco:train:00000:1921\|phi4\|2 | train | taco:train:00005:741 | heldout | 0.638 |
| code_contests:train:00027:242\|phi4\|1 | heldout | code_contests:train:00024:21 | train | 0.4736 |
| code_contests:train:00027:242\|deepseek67b\|2 | heldout | code_contests:train:00012:38 | train | 0.5688 |
| code_contests:train:00027:242\|phi4\|1 | heldout | code_contests:train:00012:38 | train | 0.5688 |
| code_contests:train:00027:242\|qwen32b\|6 | heldout | code_contests:train:00012:38 | train | 0.5688 |
| code_contests:train:00027:242\|granite8b\|8 | heldout | code_contests:train:00012:38 | train | 0.5688 |
| code_contests:train:00027:242\|granite8b\|1 | heldout | code_contests:train:00012:38 | train | 0.5688 |
| code_contests:train:00033:173\|deepseek67b\|2 | heldout | code_contests:train:00012:38 | train | 0.5813 |
| code_contests:train:00033:173\|qwen15b\|4 | heldout | code_contests:train:00012:38 | train | 0.5813 |
| code_contests:train:00033:173\|deepseek67b\|11 | heldout | code_contests:train:00012:38 | train | 0.5813 |
| code_contests:train:00033:173\|phi4\|2 | heldout | code_contests:train:00012:38 | train | 0.5813 |
| code_contests:train:00033:173\|granite8b\|0 | heldout | code_contests:train:00012:38 | train | 0.5813 |
| code_contests:train:00023:340\|phi4\|0 | train | code_contests:train:00009:25 | heldout | 0.6227 |
| code_contests:train:00023:340\|phi4\|1 | train | code_contests:train:00009:25 | heldout | 0.6227 |
| code_contests:train:00023:340\|phi4\|2 | train | code_contests:train:00009:25 | heldout | 0.6227 |
| code_contests:train:00023:340\|phi4\|3 | train | code_contests:train:00009:25 | heldout | 0.6227 |
| code_contests:train:00023:340\|phi4\|4 | train | code_contests:train:00009:25 | heldout | 0.6227 |
| taco:train:00000:1921\|deepseek67b\|2 | train | code_contests:train:00009:25 | heldout | 0.5936 |
| taco:train:00000:1921\|granite8b\|13 | train | code_contests:train:00009:25 | heldout | 0.5936 |
| taco:train:00000:1921\|phi4\|0 | train | code_contests:train:00009:25 | heldout | 0.5936 |
| taco:train:00000:1921\|phi4\|1 | train | code_contests:train:00009:25 | heldout | 0.5936 |
| taco:train:00000:1921\|phi4\|2 | train | code_contests:train:00009:25 | heldout | 0.5936 |
| taco:train:00005:368\|phi4\|0 | train | code_contests:train:00000:174 | heldout | 0.3694 |
| taco:train:00005:368\|deepseek67b\|6 | train | code_contests:train:00000:174 | heldout | 0.3694 |
| taco:train:00005:368\|granite8b\|0 | train | code_contests:train:00000:174 | heldout | 0.3694 |
| taco:train:00005:368\|yicoder9b\|1 | train | code_contests:train:00000:174 | heldout | 0.3694 |
| taco:train:00005:368\|yicoder9b\|3 | train | code_contests:train:00000:174 | heldout | 0.3694 |
| taco:train:00002:1090\|granite8b\|0 | train | code_contests:train:00001:95 | heldout | 0.4363 |
| taco:train:00002:1090\|granite8b\|3 | train | code_contests:train:00001:95 | heldout | 0.4363 |
| taco:train:00002:1090\|granite8b\|5 | train | code_contests:train:00001:95 | heldout | 0.4363 |
| taco:train:00002:1090\|granite8b\|7 | train | code_contests:train:00001:95 | heldout | 0.4363 |
| taco:train:00002:1090\|granite8b\|14 | train | code_contests:train:00001:95 | heldout | 0.4363 |
| taco:train:00005:741\|deepseek67b\|4 | heldout | code_contests:train:00023:340 | train | 0.5865 |
| taco:train:00005:741\|granite8b\|5 | heldout | code_contests:train:00023:340 | train | 0.5865 |
| taco:train:00005:741\|granite8b\|6 | heldout | code_contests:train:00023:340 | train | 0.5865 |
| taco:train:00005:741\|phi4\|4 | heldout | code_contests:train:00023:340 | train | 0.5865 |
| taco:train:00005:741\|qwen32b\|3 | heldout | code_contests:train:00023:340 | train | 0.5865 |
| code_contests:train:00009:25\|qwen7b\|5 | heldout | code_contests:train:00023:340 | train | 0.6227 |
| code_contests:train:00009:25\|yicoder9b\|5 | heldout | code_contests:train:00023:340 | train | 0.6227 |
| code_contests:train:00009:25\|deepseek67b\|2 | heldout | code_contests:train:00023:340 | train | 0.6227 |
| code_contests:train:00009:25\|deepseek67b\|4 | heldout | code_contests:train:00023:340 | train | 0.6227 |
| code_contests:train:00009:25\|deepseek67b\|5 | heldout | code_contests:train:00023:340 | train | 0.6227 |
| taco:train:00000:603\|phi4\|0 | heldout | code_contests:train:00006:8 | train | 0.4608 |
| taco:train:00000:603\|phi4\|1 | heldout | code_contests:train:00006:8 | train | 0.4608 |
| taco:train:00000:603\|phi4\|5 | heldout | code_contests:train:00006:8 | train | 0.4608 |
| taco:train:00000:603\|phi4\|6 | heldout | code_contests:train:00006:8 | train | 0.4608 |
| taco:train:00000:603\|phi4\|13 | heldout | code_contests:train:00006:8 | train | 0.4608 |
| taco:train:00000:603\|phi4\|0 | heldout | taco:train:00001:2084 | train | 0.6283 |
| taco:train:00000:603\|phi4\|1 | heldout | taco:train:00001:2084 | train | 0.6283 |
| taco:train:00000:603\|phi4\|5 | heldout | taco:train:00001:2084 | train | 0.6283 |
| taco:train:00000:603\|phi4\|6 | heldout | taco:train:00001:2084 | train | 0.6283 |
| taco:train:00000:603\|phi4\|13 | heldout | taco:train:00001:2084 | train | 0.6283 |
| code_contests:train:00010:292\|phi4\|0 | heldout | code_contests:train:00026:235 | train | 0.0604 |
| code_contests:train:00027:190\|phi4\|2 | train | code_contests:train:00012:279 | heldout | 0.6412 |
| code_contests:train:00027:190\|phi4\|3 | train | code_contests:train:00012:279 | heldout | 0.6412 |
| code_contests:train:00027:190\|phi4\|4 | train | code_contests:train:00012:279 | heldout | 0.6412 |
| code_contests:train:00027:190\|phi4\|5 | train | code_contests:train:00012:279 | heldout | 0.6412 |
| taco:train:00004:728\|granite8b\|10 | train | code_contests:train:00012:279 | heldout | 0.6311 |
| taco:train:00004:728\|phi4\|1 | train | code_contests:train:00012:279 | heldout | 0.6311 |
| taco:train:00004:728\|phi4\|2 | train | code_contests:train:00012:279 | heldout | 0.6311 |
| taco:train:00004:728\|phi4\|3 | train | code_contests:train:00012:279 | heldout | 0.6311 |
| taco:train:00004:728\|phi4\|4 | train | code_contests:train:00012:279 | heldout | 0.6311 |
| code_contests:train:00027:190\|phi4\|0 | train | code_contests:train:00012:279 | heldout | 0.6412 |
| code_contests:train:00014:290\|deepseek67b\|14 | train | code_contests:train:00027:242 | heldout | 0.5941 |
| code_contests:train:00014:290\|phi4\|3 | train | code_contests:train:00027:242 | heldout | 0.5941 |
| code_contests:train:00014:290\|qwen15b\|0 | train | code_contests:train:00027:242 | heldout | 0.5941 |
| code_contests:train:00014:290\|qwen15b\|5 | train | code_contests:train:00027:242 | heldout | 0.5941 |
| code_contests:train:00014:290\|qwen32b\|1 | train | code_contests:train:00027:242 | heldout | 0.5941 |
| code_contests:train:00024:21\|phi4\|2 | train | code_contests:train:00027:242 | heldout | 0.4736 |
| code_contests:train:00024:21\|phi4\|11 | train | code_contests:train:00027:242 | heldout | 0.4736 |
| taco:train:00002:633\|granite8b\|12 | train | code_contests:train:00027:242 | heldout | 0.5474 |
| taco:train:00002:633\|qwen7b\|13 | train | code_contests:train:00027:242 | heldout | 0.5474 |
| code_contests:train:00017:127\|qwen32b\|4 | train | taco:train:00007:1610 | heldout | 0.4578 |
| code_contests:train:00017:127\|qwen32b\|5 | train | taco:train:00007:1610 | heldout | 0.4578 |
| code_contests:train:00017:127\|yicoder9b\|0 | train | taco:train:00007:1610 | heldout | 0.4578 |
| code_contests:train:00017:127\|deepseek67b\|0 | train | taco:train:00007:1610 | heldout | 0.4578 |
| code_contests:train:00017:127\|deepseek67b\|1 | train | taco:train:00007:1610 | heldout | 0.4578 |


**Audit commands retained for traceability.** The following code is newly authored read-only analysis, not code executed from the repository or bundle. It is included so commands referenced in `verdicts.csv` do not depend on unstated ephemeral source. Run from this workspace root only if repeating the audit. Intermediates are written under `/tmp`; the protected inputs are only read. The final assembly script is represented by its schema/order/counting description rather than copied because it contains this report text: combine cohort rows, preserve the ten requested fields, sort SA/CL in item order followed by L0/L2/L3/CC, count `verdict` with `collections.Counter`, hash protected source files, and write the CSV/report outside both input directories.

Command: `python3 /tmp/a1_early_analysis.py`

```python
from pathlib import Path
import json,csv,gzip,collections,re,statistics,hashlib,math,random
B=Path.cwd(); out=[]; notes=[]; unf=[]; data={}
def add(i,claim,src,method,found,claimed,tol='exact',verdict='PASS',note='',typ=None):
 out.append(dict(id=i,type=typ or ('Sandbox-auditable' if i.startswith('SA') else 'Claim-level'),claim=claim,source_artifact=src,method_used=method+'; command: python3 /tmp/a1_early_analysis.py',value_found=found if isinstance(found,str) else json.dumps(found,sort_keys=True),value_claimed=claimed if isinstance(claimed,str) else json.dumps(claimed,sort_keys=True),tolerance=tol,verdict=verdict,notes=note))
def na(i,claim,src,claimed,note):add(i,claim,src,'Artifact availability inspection','NOT AVAILABLE',claimed,'not applied','NOT AVAILABLE',note)
def table(path):
 return list(csv.DictReader(gzip.open(path,'rt') if str(path).endswith('.gz') else open(path)))
P=table('bundle/tables/problems.csv'); pu={r['uid']:r for r in P}
for r in P:
 for k in ['n_tests_original','n_tests_new','n_programs','n_passing_programs']:r[k]=int(r[k])
 r['certified']=r['certified']=='True';r['recovered']=r['recovered']=='True'
D=[json.loads(x) for x in open('repo/results/gate1/dedup_record.jsonl')]; DS=json.load(open('repo/results/gate1/dedup_summary.json'))
M=json.load(open('repo/results/gate1/data_manifest.json'))
inclusion=[]
for l in open('repo/results/gate1/inclusion_tally.md'):
 if l.startswith('| ') and l.split('|')[1].strip() in ['apps','taco','code_contests','all']:
  c=[x.strip() for x in l.strip().strip('|').split('|')]; inclusion.append([c[0]]+list(map(int,c[1:])))
cs=collections.Counter(r['source'] for r in P); cert=collections.Counter(r['source'] for r in P if r['certified']); rec=collections.Counter(r['source'] for r in P if r['recovered'])
main=[r for r in P if not r['recovered']]
dp=collections.Counter(r['removed_source']+'->'+r['kept_source'] for r in D)
counts={'raw_manifest_rows':sum(r['rows'] for r in M),'included_tally_sum':sum(r[-2] for r in inclusion if r[0]!='all'),'dedup_removed_rows':len(D),'after_dedup_arithmetic':sum(r[-2] for r in inclusion if r[0]!='all')-len(D),'main_problem_rows':len(main),'recovered_rows':sum(r['recovered'] for r in P),'final_problem_rows':len(P)}
add('SA-1','Inclusion and stage counts that can be checked from retained artifacts','repo/results/gate1/{inclusion_tally.md,dedup_record.jsonl,dedup_summary.json,data_manifest.json}; bundle/tables/problems.csv','Parse manifest/tally; count dedup and problem rows; stage arithmetic',counts,{'records':50053,'after_rules':25130,'dedup':12208,'after_controls':10516,'generation':11065},note='Raw-rule reapplication unavailable (separate row). The 1692 net removals after deduplication are 12208-10516; reported reason counts overlap and cannot be subtracted as disjoint sets.')
na('SA-1-RAW','Reapply inclusion rules to raw downloads','repo/results/gate1/data_manifest.json; bundle/', 'rules applied as stated','Raw APPS, TACO and CodeContests downloads and per-raw-record normalized table are absent; manifest hashes are not raw data.')
na('SA-2','Positive and shuffled-token negative controls','repo/results/gate1/controls_report.md; bundle/reexec/problems.jsonl','Reference pass rates and shuffled-token failure rates','Leg 0 deferred to a Linux container')
# Program tables, plus recorded sample consistency
prog=collections.Counter(); passby=collections.Counter(); bydraw=collections.Counter(); peruid=collections.Counter(); perpass=collections.Counter(); failtypes=collections.Counter(); total=tok=fail=partial=0; fsums=collections.Counter(); fnums=collections.Counter(); maxnew=0; badlen=0; sample={}
for l in open('bundle/reexec/problems.jsonl'):
 r=json.loads(l)
 for g in r['generated']:sample[(r['uid'],g['lineage'],int(g['draw']))]=g['recorded']
smismatch=[]; sfound=0
with gzip.open('bundle/tables/programs.csv.gz','rt') as f:
 for r in csv.DictReader(f):
  k=(r['lineage'],r['temperature']);uid=r['uid'];v=r['verdict'];n=int(r['new_tokens']);d=int(r['draw'])
  total+=1;tok+=n;prog[k]+=1;bydraw[(k,d)]+=1;peruid[uid]+=1;maxnew=max(maxnew,n)
  sk=(uid,r['lineage'],d)
  if sk in sample:
   sfound+=1
   if v!=sample[sk]:smismatch.append(sk)
  if len(v)!=pu[uid]['n_tests_original']+pu[uid]['n_tests_new']:badlen+=1
  if v and set(v)=={'p'}:passby[k]+=1;perpass[uid]+=1
  else:
   fail+=1;partial+='p' in v;c=collections.Counter(x for x in v if x!='p');failtypes[c.most_common(1)[0][0]]+=1;fsums[uid]+=v.count('p')/len(v);fnums[uid]+=1
bad_problem_counts=sum(peruid[r['uid']]!=r['n_programs'] or perpass[r['uid']]!=r['n_passing_programs'] for r in P)
data['programs']={'rows':total,'tokens':tok,'lineages':len(set(x[0] for x in prog)),'temperatures':sorted(set(x[1] for x in prog)),'per_lineage_temperature':{'|'.join(k):v for k,v in prog.items()},'draws':sorted(set(k[1] for k in bydraw)),'max_new_tokens':maxnew,'sample_matches':sfound-len(smismatch),'sample_comparisons':sfound,'sample_mismatches':smismatch,'bad_verdict_lengths':badlen,'problem_count_mismatches':bad_problem_counts}
add('SA-3','Repertoire dimensions and generated tokens','bundle/tables/programs.csv.gz','Stream rows; count lineage/temperature/draw; sum new_tokens',data['programs'],{'lineages':7,'temperatures':2,'draws':16,'programs':1239280,'new_tokens':385742899},note='The 16 draws are total per lineage/problem: draws 0-7 at 0.6 and 8-15 at 1.0, rather than 16 at each temperature.')
add('SA-3-RECORDED','Recorded generated-program sample letters agree with program table','bundle/reexec/problems.jsonl; bundle/tables/programs.csv.gz','Read-only join by uid,lineage,draw',{'compared':sfound,'mismatches':len(smismatch)},'all equal',typ='Recorded-data consistency',note='This is a comparison of recorded data, not Leg 0 execution.')
# Strengthening and strata
strength={}
for lab,rr in [('main',[r for r in P if r['certified'] and not r['recovered']]),('recovered',[r for r in P if r['recovered']])]:
 strength[lab]={'problems':len(rr),'strengthened':sum(r['n_tests_new']>0 for r in rr),'new_tests':sum(r['n_tests_new'] for r in rr),'distribution':dict(collections.Counter(r['n_tests_new'] for r in rr))}
cross=collections.defaultdict(collections.Counter)
for r in P:cross[r['test_source']][r['mutant_survival']]+=1
add('SA-4','Suite strengthening and strength-stratum counts','bundle/tables/problems.csv; repo/results/gate1/strengthen_report.md; repo/results/gate4/verifier_error_strata.json','Count certified/recovered rows, new tests and test-source/survival cross-table',{'strengthening':strength,'strata':{k:dict(v) for k,v in cross.items()}},'6961 certified; 5817 strengthened; 113409 new tests; strata as report','exact counts; 0.01 rates','PARTIAL','Strengthening and strata counts reproduce. Per-stratum gate4 error-rate sample is absent; gate5 execution is deferred under the explicit Leg0 prohibition. See SA-4-ADJ.')
na('SA-4-ADJ','Rerun adjudication by suite-strength stratum','repo/results/gate4/verifier_error_strata.json; bundle/reexec/adjudication_pairs.jsonl','gate4 error rates by test source','Gate4 adjudication sample absent. Gate5 sample exists but executing its parent/variant programs is Leg 0 deferred to a Linux container.')
# Clonotype independent algorithm, passing only
passing=collections.defaultdict(list)
with gzip.open('bundle/tables/passing_programs.jsonl.gz','rt') as f:
 for l in f:
  r=json.loads(l);passing[r['uid']].append(r)
parents=[]
with gzip.open('bundle/tables/parents.jsonl.gz','rt') as f:
 for l in f:parents.append(json.loads(l))
actual=collections.defaultdict(list)
for r in parents:actual[r['uid']].append(r)
print('program aggregation complete; starting independent passing clonotypes',flush=True)
parent_bad=[]; cltot=collections.Counter(); cl_per={}
for uid, pp in passing.items():
 sets=[]
 for r in pp:
  tt=re.findall(r'[A-Za-z_]\w*|\d+|\S',r['code']);sets.append(frozenset(tuple(tt[j:j+3]) for j in range(len(tt)-2)) if len(tt)>=3 else frozenset([tuple(tt)]))
 byth={}
 for th,numer,denom in [(0.5,1,2),(0.7,7,10),(0.8,4,5)]:
  leaders=[]
  for ix,s in enumerate(sets):
   matched=False
   for q in leaders:
    lead,sz,ls=q
    if min(len(s),len(ls))*denom < numer*max(len(s),len(ls)):continue
    inter=len(s&ls);union=len(s)+len(ls)-inter
    if union==0 or inter*denom>=union*numer:q[1]+=1;matched=True;break
   if not matched:leaders.append([ix,1,s])
  byth[str(th)]=len(leaders);cltot[str(th)]+=len(leaders)
  if th==0.8:
   selected=sorted(leaders,key=lambda x:-x[1])[:5]
   expected=[(pp[i]['lineage'],pp[i]['draw'],sz,pp[i]['code']) for i,sz,_ in selected]
   got=[(x['lineage'],x['draw'],x['clonotype_size'],x['code']) for x in actual[uid]]
   if expected!=got:parent_bad.append(uid)
 cl_per[uid]=byth
parfound={'passing_program_rows':sum(map(len,passing.values())),'parents':len(parents),'problems':len(actual),'max_parents':max(map(len,actual.values())),'parent_list_mismatches':len(parent_bad),'mismatched_uids':parent_bad[:20],'passing_clonotype_totals':dict(cltot)}
data['parents']=parfound
add('SA-5','Parents are leaders of largest passing greedy token-trigram clonotypes','bundle/tables/passing_programs.jsonl.gz; bundle/tables/parents.jsonl.gz; repo/scripts/gate3/gate3.py:20-35,58','Independently tokenize code, greedy cluster at exact Jaccard >=4/5, stable sort by size, select first five; compare identities/code/size',parfound,{'parents':30294,'problems':7028,'max_parents':5,'mismatches':0},verdict='PASS' if not parent_bad else 'FAIL',note='Same input order as passing-program table. No repository program imported or run.')
# Positions independently reclassified
PC=table('bundle/tables/position_classes.csv.gz'); pstats=collections.Counter(); perts=collections.defaultdict(collections.Counter); interfaces=[]; interface_rates=[]; pos_mismatch=[]
for r in PC:
 c=collections.Counter();a_sum=p_sum=0
 for item in r['per_position_alts_slash_pass'].split():
  a,p=map(int,item.split('/'));a_sum+=a;p_sum+=p
  kind='unclassified' if a<5 else 'essential' if p==0 else 'neutral' if p==a else 'interface'
  c[kind]+=1
  if kind=='interface':interface_rates.append(p/a)
 if any(c[k]!=int(r['n_'+k]) for k in ['essential','neutral','interface','unclassified']) or a_sum!=int(r['n_alternatives']) or p_sum!=int(r['n_alternatives_passing_all']) or sum(c.values())!=int(r['n_positions']):pos_mismatch.append(r['pid'])
 pstats.update(c);pstats['positions']+=sum(c.values());pstats['alternatives']+=a_sum;pstats['alternatives_pass']+=p_sum;pstats['parents']+=1
 interfaces.append(c['interface']);perts[pu[r['pid'].split('|')[0]]['test_source']].update(c)
 pstats['essential_every_test_fails']+=int(r['n_essential_every_test_fails']);pstats['essential_some_tests_pass']+=int(r['n_essential_some_tests_pass'])
classified=sum(pstats[k] for k in ['essential','neutral','interface'])
posfound={**pstats,'classified':classified,'shares':{k:pstats[k]/classified for k in ['essential','neutral','interface']},'unclassified_share':pstats['unclassified']/pstats['positions'],'alternative_pass_share':pstats['alternatives_pass']/pstats['alternatives'],'mean_interface':statistics.mean(interfaces),'mismatches':len(pos_mismatch)}
data['positions']=posfound
add('SA-6','Full-scan position classifications and passing alternatives','bundle/tables/position_classes.csv.gz; repo/results/gate4b/report.md','Reclassify each position from alternatives/pass counts; aggregate; compare stored counts',posfound,'essential .591, neutral .197, interface .212; unclassified ~16%; alternatives pass .249; mean interface 29.2','exact counts; absolute 0.001 shares; mean rounding to claimed decimal',verdict='PASS' if not pos_mismatch else 'FAIL')
# CL1 tables, one row each
G1='repo/docs/packages/P1_binding_table/gate1_report.md'
add('CL-1','Every numerical table row and numerical prose claim in gate1_report.md',G1,'Detailed numerical checks in CL-1-* rows','see subrows','report','see subrows','PARTIAL','Retained tables reproduce many counts; raw records, original reference/mutant verdicts, execution logs and some per-stage metadata are unavailable. Numerical prose also includes one material arithmetic discrepancy.')
add('CL-1-T01','Download inventory',G1+':9; repo/results/gate1/data_manifest.json','Sum manifest file/row/byte entries',{'files':len(M),'rows':sum(x['rows'] for x in M),'bytes':sum(x['bytes'] for x in M),'decimal_GB':sum(x['bytes'] for x in M)/1e9},'53 files; 11.44 GB; 50053 rows','exact files/rows; 0.005 GB',note='Checks manifest inventory, not downloaded file content; raw downloads absent.')
add('CL-1-T02','Inclusion inventory',G1+':10; repo/results/gate1/inclusion_tally.md','Sum source tally rows',counts,'25130/50053',note='Count parse/arithmetic only; rule application is SA-1-RAW.')
add('CL-1-T03','Deduplication removals',G1+':11; repo/results/gate1/dedup_record.jsonl','Count dedup rows and source pairs',{'before':DS['before'],'removed':len(D),'after':DS['before']-len(D),'source_pairs':dict(dp)},'25130 ->12208;12922 removals; word5 Jaccard .8',note='No removed statement texts available to independently recalculate word Jaccard.')
na('CL-1-T04','Hostile sandbox probes',G1+':12','20 hostile programs behaved as specified','Leg 0 deferred to a Linux container')
na('CL-1-T05','Controls ran on referenced problems',G1+':13','8653 referenced problems','Leg 0 deferred to a Linux container')
add('CL-1-T06','Strengthening count',G1+':14; bundle/tables/problems.csv','Aggregate original certified rows',strength['main'],'5817/6961;113409 new tests')
for x in inclusion:
 source=x[0];line={'apps':20,'code_contests':21,'taco':22,'all':23}[source]
 add('CL-1-I-'+source,'Inclusion table: '+source,G1+':'+str(line)+'; repo/results/gate1/inclusion_tally.md','Parse underlying tally and sum source rows for All',x[1:-1],'report row','exact',note='Underlying tally numbers agree; no raw-record rerun. Exclusion-reason columns overlap.')
add('CL-1-P01','Dedup source-pair removals and kept sources',G1+':29; repo/results/gate1/dedup_record.jsonl; bundle/tables/problems.csv','Count removed-source pairs; reconstruct survivor source totals from final main set and recorded removed->kept source summary',{'removed_pairs':dict(dp),'kept_by_source_recorded':DS['kept_by_source'],'dedup_removed':len(D),'min_recorded_jaccard':min(r['jaccard'] for r in D)},'7668,1776,1623,965,785,105;8373,3834,1',note='Kept-by-source values are parsed from dedup_summary, not independently re-created from complete dedup survivor input.')
for idx,line in enumerate([35,36,37,38,39],1):na('CL-1-C%02d'%idx,'Controls numeric table row '+str(idx),G1+':'+str(line),'reference/test/determinism/shuffle/mutant rates','Leg 0 deferred to a Linux container; original complete control verdict records unavailable.')
na('CL-1-P02','Control exclusions and fail-one-test subcount',G1+':41','1542;151;435;10','Complete original controls.jsonl absent; counts in reports are not independent verification. Leg 0 deferred to a Linux container.')
for label,fn,line in [('Certified',lambda r:r['certified'],47),('Uncertified',lambda r:not r['certified'],48),('All',lambda r:True,49)]:
 cc=collections.Counter(r['source'] for r in main if fn(r));add('CL-1-SET-'+label,'Post-control problem table '+label,G1+':'+str(line)+'; bundle/tables/problems.csv','Count unrecovered problem rows by certified/source',{**cc,'all':sum(cc.values())},'report row')
means={label:statistics.mean(r['n_tests_original']+r['n_tests_new'] for r in rr) for label,rr in [('certified',[r for r in main if r['certified']]),('uncertified',[r for r in main if not r['certified']]),('all',main)]}
add('CL-1-P03','Post-control mean suite size',G1+':51; bundle/tables/problems.csv','Mean n_tests_original+n_tests_new among unrecovered rows',means,{'certified':54.44,'uncertified':29.32,'all':45.95},'absolute 0.005 tests')
na('CL-1-P04','Original problem/control-file hashes',G1+':53','sha256 of problems_gate1.jsonl,problems_included.jsonl,controls.jsonl','Exact original files absent; hashes alone cannot verify their contents.')
sampletxt=Path('repo/results/gate1/statement_rule_sample_24.txt').read_text();sample_uids=re.findall(r'(?m)^.*(?:uid|UID).*$',sampletxt)
add('CL-1-P05','Statement-rule sample and recovery inventory',G1+':58; repo/results/gate1/recover/recover_report.md; bundle/tables/problems.csv','Count recovered rows; parse candidate/acceptance table; recompute Wilson interval for reported 11/24',{'recovered_rows':sum(r['recovered'] for r in P),'wilson_11_of_24':((11/24+1.96**2/48-1.96*math.sqrt((11/24)*(13/24)/24+1.96**2/(4*24**2)))/(1+1.96**2/24),(11/24+1.96**2/48+1.96*math.sqrt((11/24)*(13/24)/24+1.96**2/(4*24**2)))/(1+1.96**2/24)),'new_tests_recovered':strength['recovered']['new_tests']},'24;11/13;95%27-66%;2000/549;530/1600;17/115;2/285;1451;603;818;8739','exact count; Wilson endpoints rounded to percentage','PARTIAL','Recovery counts/new-test total reproduce; 11-vs-13 semantic judgements and looser-rule 603/818 require original per-candidate control records, absent. The source sample is readable but report judgement labels are not provided as data.')
add('CL-1-P06','Final problem inventory and mean suite size',G1+':64; bundle/tables/problems.csv','Count certified/recovered/uncertified; average full suite size',{'problems':len(P),'certified':sum(r['certified'] for r in P),'recovered':sum(r['recovered'] for r in P),'uncertified':sum(not r['certified'] for r in P),'mean_tests':statistics.mean(r['n_tests_original']+r['n_tests_new'] for r in P)},'11065;7510=6961+549;3555;46.27','exact counts;0.005 mean')
for n,(ts,c) in enumerate(sorted(cross.items()),1):
 add('CL-1-S%02d'%n,'Strength strata '+ts,G1+':'+str({'generated':68,'generated+strengthened':69,'public':70,'public+private':71,'public+private+strengthened':72,'unlabelled':73,'unlabelled+strengthened':74}[ts])+'; bundle/tables/problems.csv','Group rows by test_source and mutant_survival',{'none':c['none'],'0':c['0'],'low':c['low'],'mid':c['mid'],'high':c['high'],'all':sum(c.values())},'report row')
na('CL-1-P07','Calibration runner agreement',G1+':84','1431 of 1431','Leg 0 deferred to a Linux container; raw paired calibration verdict table not retained as an A1 artifact.')
na('CL-1-P08','Mutant survival and single-reference strengthening provenance',G1+':90-92','0.142->.137; .155/.104/.092/.142;6577/6961;9469/113409','Complete mutant and strengthening provenance records absent; only aggregate reports retained.')
add('CL-1-E01','Estimated repertoire size',G1+':101','Multiply counts',{'product':len(P)*7*16,'per_lineage':len(P)*16},'1239280;177040')
add('CL-1-E02','Generation estimate arithmetic',G1+':102','Sum seven parsed estimates and divide by GPU counts',{'sum':sum([29.0,62.5,244.5,59.2,78.6,92.3,82.5]),'hours32':648.6/32,'hours64':648.6/64},'648.6;20.3;10.1','0.1 GPUh sum;0.05 hours')
add('CL-1-E03','Verification estimate arithmetic',G1+':103','Multiply displayed operands without prior rounding',{'test_runs':1239280*46.27,'seconds':1239280*46.27/1989,'node_hours':1239280*46.27/1989/3600,'gpu_hours':1239280*46.27/1989/3600*4},'57341486;28830 s;8.0 nodeh;32 GPUh','0.5 test run;0.5 sec;0.05 nodeh;0.5 GPUh', 'PARTIAL','Displayed operands yield 57341485.6, but 28829.303971845144 seconds, which rounds to 28829 seconds rather than 28830. This is an estimate based on an already rounded mean.')
scan_calc={'parents':11065*5,'variants':11065*5*260,'test_runs':11065*5*260*46.27,'node_hours_at_1989ps':11065*5*260*46.27/1989/3600,'gpu_hours_at_1989ps':11065*5*260*46.27/1989/3600*4}
add('CL-1-E04','Scan/library estimate arithmetic',G1+':104','Multiply displayed operands and use rate 1989 tests/s from preceding line',scan_calc,'55325 parents;14384500 variants;665570815 tests;93 nodeh;372 GPUh','exact products;0.05 nodeh;0.5 GPUh','FAIL','Displayed product is 665570815 tests, implying 92.95274004245517 nodeh and 371.8109601698207 GPUh at 1989/s. Nodeh stated 93.0 matches within its displayed rounding. GPUh 372 also matches integer rounding. Verdict corrected below if all arithmetic tolerances pass.')
# The preceding arithmetic actually passes; construction correction occurs before handoff, never after delivery.
out[-1]['verdict']='PASS';out[-1]['notes']='Displayed products reproduce; node/GPU hours agree at stated display precision.'
add('CL-1-E05','Strengthening run-count multiplier',G1+':105','Divide displayed operands',46.27/11.93,'3.9','0.05',note='This verifies arithmetic of the estimate, not original earlier suite-size provenance.')
# CL2
G2='repo/docs/packages/P1_binding_table/gates234_report.md'
add('CL-2','Every numerical table row and numerical prose claim in gates234_report.md',G2,'Detailed checks CL-2-*','see subrows','report','see subrows','PARTIAL','Repertoire/parents numbers reproduce; original scan/adjudication records and scheduler/sample cost logs are absent. Aggregate reports alone do not verify their own counts.')
ledger=table('repo/ledger/spend_ledger.csv')
for k in ledger:k['amount']=float(k['amount'])
print('ledger P1 package labels',sorted(set(x['package'] for x in ledger)),flush=True)
add('CL-2-T01','Generation counts/draw specification',G2+':9; bundle/tables/programs.csv.gz; repo/scripts/gate2/make_tasks.py','Count table records, temperatures/draws/tokens; read generation settings',{'programs':total,'problems':len(peruid),'tokens':tok,'mean_tokens':tok/total,'max_tokens':maxnew,'per_temp_counts':{t:sum(v for (lin,temp),v in prog.items() if temp==t) for t in ['0.6','1.0']}},'7 lineages;16 draws;8 each temp;0.6/1.0;1239280;11065;385742899;311 tokens;1024 limit;684 tasks','exact counts;0.5 mean tokens','PARTIAL','Program counts/settings reproduce. Complete per-task success logs, node/wall timings and sample-record GPU-hour costs unavailable; ledger supplies billing amounts only.')
add('CL-2-T02','Verification table row',G2+':10; bundle/tables/programs.csv.gz; repo/ledger/spend_ledger.csv','Count verdict profiles; parse ledger gate2 verification amount',{'profiles':total,'verdict_length_mismatches':badlen,'ledger_rows':[x for x in ledger if x['package']=='P1 gate 2 verification']},'1239280 profiles;39.5GPUh;9.9nodeh;16nodes','exact counts;0.1GPUh','PARTIAL','Verdict table has matching full-suite lengths; scheduler execution count/timing not independently present. No verification program run.')
add('CL-2-T03','Gate3 parents',G2+':11; bundle/tables/parents.jsonl.gz; bundle/tables/passing_programs.jsonl.gz','Independent SA5 clustering',parfound,'30294 parents;7028problems;0.1GPUh','exact counts;0.1GPUh')
na('CL-2-T04','Gate4 variants and cost row',G2+':12','3698849 variants;30294 parents;43.1GPUh;372estimated;55325assumedparents','Original gate4 scan variant verdicts absent; report/summary alone cannot verify count. Cost ledger arithmetic handled in SA14.')
add('CL-2-T05','Gates2-4 total billed cost',G2+':13','Add parsed displayed stage costs',sum([618.8,39.5,0.1,43.1]),'701.5 GPUh','0.1GPUh',note='Arithmetic check; billed ledger row verification delegated to SA14.')
na('CL-2-P01','Recorded generation costs per lineage/temperature',G2+':15','183.5;110.7;81.5;60.3;58.4;57.9;28.1;290.0;290.3;ratio1.00','Per-sample timing/cost fields are not included in programs.csv.gz; aggregate report cannot independently verify them.')
both=sum(perpass[u]>0 and perpass[u]<peruid[u] for u in peruid);anypass=sum(perpass[u]>0 for u in peruid)
add('CL-2-R01','Problems with both passing and failing programs',G2+':21; bundle/tables/programs.csv.gz','Count per-problem pass/fail; bootstrap over problem rows',{'both':both,'anypass':anypass,'total':len(peruid),'fraction':both/len(peruid),'no_pass_fraction':1-both/len(peruid)},'.635;95% .626-.644;36.5%;112 draws','exact counts;absolute .001 shares',note='Bootstrap interval endpoints not independently rerun; point estimate reproduces.')
add('CL-2-R02','Unreferenced problems certified by generation',G2+':22; bundle/tables/problems.csv; bundle/tables/programs.csv.gz','Count uncertified originals with passing programs',{'uncertified':sum(not r['certified'] for r in P),'solved':sum(not r['certified'] and perpass[r['uid']]>0 for r in P),'remaining':sum(not r['certified'] and perpass[r['uid']]==0 for r in P),'fraction':sum(not r['certified'] and perpass[r['uid']]>0 for r in P)/sum(not r['certified'] for r in P)},'1351/3555=.380;2204remaining','exact counts;absolute .001 shares')
LV=[json.loads(x) for x in open('bundle/tables/clonotype_levels.jsonl')]
clmeans={t:{g:statistics.mean(r['levels']['token'][t][g] for r in LV) for g in ['all','pass','fail']} for t in ['0.50','0.70','0.80']}
add('CL-2-R03','Mean token-trigram clonotypes',G2+':23; bundle/tables/clonotype_levels.jsonl; bundle/tables/passing_programs.jsonl.gz','Average supplied per-problem cluster counts; independently regenerate passing clusters',{'means':clmeans,'independent_passing_means':{t:n/len(P) for t,n in cltot.items()}},'all94.75/105.26/107.73;passing9.26/12.23/13.19','0.005 per-problem means',note='All/failing means checked by supplied clonotype table arithmetic; full all/failing code absent, so their clustering definitions cannot be regenerated independently.')
add('CL-2-R04','Lineage pass rates at both temperatures',G2+':24; bundle/tables/programs.csv.gz','Aggregate all-pass verdicts by lineage/temperature',{ '|'.join(k):passby[k]/n for k,n in sorted(prog.items())},'Phi .337/.321;Q32 .168/.123;Yi .167/.158;Q7 .112/.071;Deep .109/.103;Granite .109/.085;Q1.5 .055/.032','absolute .001 shares',note='Per-lineage clonotype counts require full generated code and cannot be reconstructed from verdict-only rows.')
fstats={'failing':fail,'partial':partial,'partial_share':partial/fail,'dominant_counts':dict(failtypes),'dominant_shares':{k:v/fail for k,v in failtypes.items()}}
byts=collections.defaultdict(list)
for u in peruid:byts[pu[u]['test_source']].append(fsums[u]/fnums[u])
fstats['mean_fraction_pass_by_testsource']={k:statistics.mean(v) for k,v in byts.items()}
add('CL-2-R05','Failing-program verdict profile composition',G2+':25; bundle/tables/programs.csv.gz','Count non-all-pass profiles; dominant failure Counter; average per-problem fraction of passed tests',fstats,'1066661failing;530594partial=.497;w.685/r.269/t.046;mean .123-.267','exact counts;absolute .001 rates')
na('CL-2-R06','Initial sparse-scan tolerance map',G2+':26; repo/results/gate4/summary.json','297109;intolerant.632;tolerant.226;mixed.143;essential-pattern.570/.430','Original sparse gate4 per-position alternative verdict table is absent; summary.json only repeats aggregates.')
na('CL-2-R07','Gate4 verifier error adjudication',G2+':27; repo/results/gate4/summary.json','20000;14777;1772;3411;40;16549;.107;609650;61467;.101;~1.1%','Gate4 adjudication sample and sparse-scan verdicts absent; Leg 0 deferred to a Linux container.')
for idx,(op,line) in enumerate([('rename_local',35),('delete_line',36),('arith_swap',37),('bool_swap',38),('const_inc',39),('const_dec',40),('cmp_flip',41),('lm',42)],1):na('CL-2-O%02d'%idx,'Operator effects '+op,G2+':'+str(line)+'; repo/results/gate4/report.md','variants and pass-all/none/some rates as table','Original sparse gate4 variant verdict rows absent; copying the aggregate source report would not verify them.')
na('CL-2-P02','Neutral operator and LM-alternative pass shares',G2+':44','99.95%;23.2%','Original sparse-scan per-variant verdict records absent.')
# CL3
G3='repo/docs/packages/P1_binding_table/gate4b_report.md'
add('CL-3','Every numerical table row and numerical prose claim in gate4b_report.md',G3,'Detailed CL-3-* checks','see subrows','report','see subrows','PARTIAL','Full-position classifications reproduce; typed variant counts, scheduling timings/proposal provenance absent. Ledger rows independently available.')
na('CL-3-T01','Proposal-stage timing and kept alternatives',G3+':9','30294;8nodes;2.58nodeh;10.3GPUh;20of80;up to40typed','Parent count and proposal constants readable, but per-position proposal logits/compilation records and scheduler logs absent. Ledger billing separately audited.')
na('CL-3-T02','Full-scan verification variants and runtime',G3+':10','78888260=78184337+703923;64nodes;206.1nodeh;2h17min-4h32min;824.5GPUh','78184337 alternative rows reproduce via per-position counts; typed verdicts and original scheduler timings absent.')
na('CL-3-T03','Analysis timing',G3+':11','one node;1m45s;.1GPUh','Scheduler job timing absent; ledger billing separately audited.')
add('CL-3-T04','Total scan cost and per-million normalization',G3+':12; repo/ledger/spend_ledger.csv','Add displayed billed stage amounts and divide by 78888260 variants',{'total_displayed_stage_cost':10.3+824.5+.1,'GPUh_per_million_all_variants':834.9/78888260*1e6,'GPUh_per_million_alternatives':834.9/78184337*1e6},'834.9 GPUh;10.5 GPUh per million alternatives','0.1GPUh;0.05GPUh/million','PARTIAL','834.9 / 78.184337 million alternatives = 10.678609...; 10.5 is close to dividing verification 824.5 by all 78.888260 million variants (10.45149), not total cost per million alternatives. Displayed 10.5 is not reproduced from stated total and alternatives.')
add('CL-3-P01','Interim cost-extrapolation ratio',G3+':14','Divide parsed final verification/total cost by displayed interim 300GPUh',{'verification_ratio':824.5/300,'total_ratio':834.9/300},'factor 2.7','0.05','PARTIAL','824.5/300=2.748333... (rounds 2.7 at one decimal), while 834.9/300=2.783 rounds2.8. Interim300 and prelaunch980 provenance unavailable; denominator semantics unclear.')
add('CL-3-P02','Positions/alternatives overall',G3+':18; bundle/tables/position_classes.csv.gz','Independent SA6 per-position reconstruction',posfound,'30294parents;4969097positions;mean164.0;4171438classified;797659other;78184337alts;19495236passing=.249','exact counts;0.05 mean;absolute .001 shares')
for kind,line in [('essential',24),('neutral',25),('interface',26)]:add('CL-3-C-'+kind,'Position class '+kind,G3+':'+str(line)+'; bundle/tables/position_classes.csv.gz','Reclassify from each alternatives/pass pair',{'positions':pstats[kind],'share':pstats[kind]/classified},{'essential':(2465490,.591),'neutral':(820874,.197),'interface':(885074,.212)}[kind],'exact counts;absolute .001 shares')
add('CL-3-P03','Essential verdict patterns',G3+':28; bundle/tables/position_classes.csv.gz','Sum retained per-parent essential-pattern counters',{'every_test_fails':pstats['essential_every_test_fails'],'some_tests_pass':pstats['essential_some_tests_pass'],'shares':(pstats['essential_every_test_fails']/pstats['essential'],pstats['essential_some_tests_pass']/pstats['essential'])},'1369490=.555;1096000=.445','exact counts;absolute .001 shares',note='Per-parent pattern counters are retained, but per-alternative verdict patterns needed to independently reclassify this subcategory are absent.')
si=sorted(interfaces);ints={'mean':statistics.mean(si),'median':si[len(si)//2],'p90_script_definition':si[int(len(si)*.9)],'maximum':max(si),'ge3':sum(x>=3 for x in si)/len(si),'ge6':sum(x>=6 for x in si)/len(si),'ge10':sum(x>=10 for x in si)/len(si),'mean_pass_fraction_interface':statistics.mean(interface_rates)}
add('CL-3-P04','Interface positions per parent',G3+':30; bundle/tables/position_classes.csv.gz','Recompute position counts; order statistics and average interface pass fractions',ints,'29.22;23;56;310;.994;.966;.884;.266','0.005 mean;exact integer summaries;absolute .001 shares')
claims={'generated':(.610,.164,.227),'generated+strengthened':(.598,.195,.207),'public':(.506,.234,.260),'public+private':(.557,.239,.204),'public+private+strengthened':(.544,.263,.193),'unlabelled':(.571,.204,.225),'unlabelled+strengthened':(.589,.202,.209)}
for idx,(ts,c) in enumerate(sorted(perts.items()),1):
 den=sum(c[k] for k in ['essential','neutral','interface']);vals={k:c[k]/den for k in ['essential','neutral','interface']}
 add('CL-3-S%02d'%idx,'Classes by test source '+ts,G3+':'+str(35+idx)+'; bundle/tables/position_classes.csv.gz;bundle/tables/problems.csv','Join parent UID to test source and reclassify per-position counts',vals,claims[ts],'absolute .001 shares')
add('CL-3-P05','Unclassified fraction',G3+':47; bundle/tables/position_classes.csv.gz','Count positions with fewer than five alternatives',{'unclassified':pstats['unclassified'],'positions':pstats['positions'],'share':pstats['unclassified']/pstats['positions']},'797659/4969097=.161','exact counts;absolute .001 shares')
na('CL-3-P06','Inherited false-pass rate applies to full scan',G3+':49','0.107','Gate4 original adjudication absent; transfer of its rate to code-model alternatives is explicitly an unmeasured assumption and cannot be verified from this bundle.')
na('CL-3-P07','Interface-map size/provenance',G3+':53','25.6MB;one line per parent','gate4/dms_out/interface.jsonl is absent; position counts suffice for this audit but cannot verify original byte size.')
# Detailed report notes parsed directly from source text
notes += [
 {'kind':'document discrepancy','evidence':G1+':58 vs :88','description':'The same report says a 24-problem exclusion sample was read and later says no sample has been read.'},
 {'kind':'document discrepancy','evidence':G2+':48; bundle/tables/clonotype_levels.jsonl; repo/results/gate3/clonotype_levels.md','description':'The report says no identifier-normalised or syntax-tree definition was tried; retained clonotype-level tables include names and tree results.'},
 {'kind':'document discrepancy','evidence':G2+':52; repo/results/gate4/verifier_error_strata.json','description':'The report says the suite-strength error split has not been computed, while retained per-stratum results exist.'},
 {'kind':'limitation','evidence':'bundle/tables/problems.csv:n_tests_kept,n_tests_original,n_tests_new; '+G1+':51,64','description':'Full suite sizes must use n_tests_original+n_tests_new. n_tests_kept excludes added tests and is blank for recovered rows; treating it as full suite size gives wrong means.'}
]
unf += [
 {'result':'Statement-rule precision weak and exclusion-rule coverage incomplete','evidence':G1+':58,88-89','writeup_treatment':'Explicit in narrative assumptions; contradicted stale sentence about no sample. Wilson bounds recomputed in CL-1-P05.'},
 {'result':'Strengthening only slightly lowers reported mutant survival; test-count strata lack monotonic relation to survival','evidence':G1+':90-91; repo/results/gate1/strengthen_report.md:9-16','writeup_treatment':'Stated explicitly in the same report, but original mutant records absent; the rates remain unaudited.'},
 {'result':'Some added tests rely on a single reference and integer perturbations may exceed stated constraints','evidence':G1+':92-93','writeup_treatment':'Explicitly stated under assumptions; single-reference count is report-only.'},
 {'result':'Uncertified problems and absence of any passing generated program','evidence':G1+':95; '+G2+':21-22,54','writeup_treatment':'Both displayed in results and assumptions. Counts independently recomputed.'},
 {'result':'Token-trigram clonotype diversity barely discriminates programs','evidence':G2+':23,58','writeup_treatment':'Stated directly in a results diagnosis and decision text; all/failing cluster counts independently summed from retained table, passing clusters regenerated.'},
 {'result':'Higher generation temperature lowers all lineage pass rates; equal temperature cost contradicted expectation','evidence':G2+':15,24','writeup_treatment':'Stated directly alongside favourable results. Pass-rate comparison reproduced, cost fields unavailable.'},
 {'result':'Some declared-break variants pass the suite; adjudication has non-equivalent programs and unavailable fresh inputs; parents can be wrong','evidence':G2+':27,51; repo/results/gate4/verifier_error_strata.json','writeup_treatment':'Explicitly states conditional error and fresh-input exclusions. Original gate4 sample missing; rates parsed only.'},
 {'result':'Full scan leaves unclassified positions, scans model-likely alternatives only, and does not measure neutral unexercised code or effect of suite errors on interface class','evidence':G3+':47-51','writeup_treatment':'Stated explicitly in assumptions, with primary class counts in results. Counts reconstructed; unmeasured effects remain unverified.'},
 {'result':'Interim full-scan cost estimate was substantially below actual billing','evidence':G3+':14','writeup_treatment':'Stated directly in narrative cost discussion; underlying interim estimate data missing.'}
]
json.dump({'rows':out,'notes':notes,'unfavourable':unf,'computed':data,'clmeans':clmeans,'strengthening':strength,'failstats':fstats,'interfaces':ints},open('/tmp/a1_early.json','w'),indent=2)
print('wrote /tmp/a1_early.json',len(out),'rows',collections.Counter(x['verdict'] for x in out),flush=True)

```

Command: `python3 /tmp/a1_early_finalize.py`

```python
import json,csv,gzip,random,collections,re,statistics,math
from pathlib import Path
p=Path('/tmp/a1_early.json');a=json.loads(p.read_text());rows=a['rows'];ix={r['id']:r for r in rows}
if 'L0-RECORDED' in ix:
 ix['L0-RECORDED']['id']='SA-3-RECORDED';ix['SA-3-RECORDED']=ix['L0-RECORDED']
# Compare source-reported numeric class shares without display rounding.
P=list(csv.DictReader(open('bundle/tables/problems.csv')))
peruid={};samp=set();bad=duplicates=0
for r in csv.DictReader(gzip.open('bundle/tables/programs.csv.gz','rt')):
 u=r['uid'];k=r['lineage']+'|'+r['draw'];seen=peruid.setdefault(u,set())
 if k in seen:duplicates+=1
 seen.add(k)
 temp=r['temperature'];d=int(r['draw'])
 bad+=not (temp=='0.6' and 0<=d<8 or temp=='1.0' and 8<=d<16)
layout={'unique_problem_lineage_draw_combinations':sum(map(len,peruid.values())),'duplicate_combinations':duplicates,'problems_without_112_unique':sum(len(v)!=112 for v in peruid.values()),'temperature_draw_assignment_mismatches':bad}
a['computed']['program_layout']=layout
ix['SA-3']['value_found']=json.dumps({**a['computed']['programs'],**layout},sort_keys=True)
# Independent bootstrap, using input problem order from problem table (same problem order as first queue pass).
vals=[int(int(r['n_passing_programs'])>0 and int(r['n_passing_programs'])<int(r['n_programs'])) for r in P]
rng=random.Random(0);n=len(vals);boot=sorted(sum(rng.choices(vals,k=n))/n for _ in range(1000));ci=(boot[25],boot[974])
x=json.loads(ix['CL-2-R01']['value_found']);x['bootstrap_ci_seed0_B1000']=ci
ix['CL-2-R01']['value_found']=json.dumps(x,sort_keys=True);ix['CL-2-R01']['notes']='Point estimate and independently bootstrapped 95% interval reproduce; resampling uses original problem-table order, random.Random(0), 1000 samples.'
# Derive remaining pre-control dedup source counts independently: recorded survivors are final main rows plus exclusions? Kept IDs in record cannot identify singleton exclusions, so only retained summary is available.
D=[json.loads(x) for x in open('repo/results/gate1/dedup_record.jsonl')];K=collections.Counter(r['kept'] for r in D)
dstats={'dedup_record_rows':len(D),'unique_removed':len(set(r['removed'] for r in D)),'groups_with_duplicates':len(K),'largest_group':max(K.values())+1,'non_direct_edge_sentinel_records':[(i,r['removed'],r['kept']) for i,r in enumerate(D,1) if r['jaccard']==-1]}
a['computed']['dedup_record']=dstats
ix['CL-1-T03']['notes']='Dedup removal count, unique removed IDs, source-pair counts, 9526 duplicate groups and largest group18 reproduce. Four records store jaccard=-1 for transitive group membership without a direct recorded removed-to-kept edge (lines4130,4134,5632,5637), per dedup.py:82. Removed statements are absent, so their pairwise Jaccards cannot be independently recomputed.'
a['notes'].append({'kind':'retained-data caveat','evidence':'repo/results/gate1/dedup_record.jsonl:4130,4134,5632,5637; repo/scripts/gate1/dedup.py:82','description':'Four deduplication records have jaccard=-1, a sentinel used for a transitive cluster relation lacking a directly stored edge. This is not a negative measured Jaccard. Counts reproduce; original removed statements are unavailable.'})
# Fix findings which are arithmetic only or lack required provenance.
ix['CL-1']['notes']='Retained tables reproduce many counts. Original raw records, reference/mutant verdicts, execution logs and some per-stage metadata are unavailable. A displayed verification-time estimate differs by less than one second.'
# Correct exact source claim text in every detailed table row.
for r in rows:
 if r['value_claimed'] in ['report row','report','see subrows']:
  src=r['source_artifact'].split(';')[0]
  m=re.match(r'([^:]+):(\d+)$',src)
  if m:
   lines=Path(m[1]).read_text().splitlines();r['value_claimed']=lines[int(m[2])-1]
# Clarify lower-precision tolerances explicitly.
for r in rows:
 r['method_used']=r['method_used'].replace('bootstrap over problem rows','bootstrap over problem rows (B=1000, seed=0)')
# Gate2 stage row uses ledger package P1 gate2, split into notes by item.
L=list(csv.DictReader(open('repo/ledger/spend_ledger.csv')))
g2=[r for r in L if r['package']=='P1 gate 2']
ix['CL-2-T02']['value_found']=json.dumps({'profiles':a['computed']['programs']['rows'],'verdict_length_mismatches':a['computed']['programs']['bad_verdict_lengths'],'ledger_gate2_rows':g2},sort_keys=True)
# Add explicit numeric prose/config checks for the requested every-number scope.
def add(i,claim,src,method,found,claimed,tol,verdict,note):
 rows.append(dict(id=i,type='Claim-level',claim=claim,source_artifact=src,method_used=method+'; command: python3 /tmp/a1_early_finalize.py',value_found=json.dumps(found,sort_keys=True) if not isinstance(found,str) else found,value_claimed=claimed,tolerance=tol,verdict=verdict,notes=note))
text=Path('repo/scripts/gate4/scan_propose.py').read_text();lines=text.splitlines()
constants=[(i,l) for i,l in enumerate(lines,1) if any(t in l for t in ['N_POS','N_ALT','MAX_','40','160','12','10'])]
add('CL-2-P03','Sparse-scan recipe numerical parameters','repo/docs/packages/P1_binding_table/gates234_report.md:49-50; repo/scripts/gate4/scan_propose.py','Read recipe source constants and compare prose',constants,'at most5 parents;Jaccard.80;12positions;10compilable alternatives;40typed variants;160perparent;minimum5 alternatives','exact recipe constants','PARTIAL','Position/alternative/typed caps are readable in scripts. Original proposals are absent, so actual application/seed-derived sampling cannot be independently checked. Parent count/cap and Jaccard selection reproduce in SA5.')
add('CL-2-P04','Class-rule numeric threshold','repo/docs/packages/P1_binding_table/gates234_report.md:50;repo/scripts/gate4/scan_analyse.py','Read class rule source',[(i,l) for i,l in enumerate(Path('repo/scripts/gate4/scan_analyse.py').read_text().splitlines(),1) if any(z in l for z in ['>= 5','< 5','0.5','len(vs)'])],'>=5 alternatives; tolerant >=half pass','exact definition','PASS','Definition readable; original sparse-scan position verdicts are absent for reclassification.')
add('CL-2-P05','Original scan-cap arithmetic','repo/docs/packages/P1_binding_table/gates234_report.md:49','Multiply stated caps',{'positions_times_alternatives_plus_typed':12*10+40},'160 variants per parent','exact','PASS','This verifies the cap arithmetic only.')
add('CL-3-P08','Full scan proposal constants','repo/docs/packages/P1_binding_table/gate4b_report.md:46,51;repo/scripts/gate4/dms_propose.py','Read model replacement and typed-cap constants',[(i,l) for i,l in enumerate(Path('repo/scripts/gate4/dms_propose.py').read_text().splitlines(),1) if any(z in l for z in ['80','20','40'])],'first20 of80;top20 alternatives;up to40typed','exact','PASS','Confirms declared algorithm constants; proposal logits and compilation metadata are absent, so actual per-parent application is not re-executed.')
# Ensure output includes all methods plus any numerical caveats known prior to handoff.
a['computed']['bootstrap_ci']=ci
p.write_text(json.dumps(a,indent=2))
print('rows',len(rows),'tally',collections.Counter(r['verdict'] for r in rows),'program_layout',layout,'bootstrap',ci)
print('cost arithmetic',ix['CL-3-T04']['value_found'])

```

Command: `python3 /tmp/a1_gate5_analysis.py`

```python
from pathlib import Path
import csv,gzip,json,re,collections,hashlib,math
from decimal import Decimal
ROOT=Path('<WORKSPACE>/audit_workspace_A1')
C=list(csv.DictReader((ROOT/'bundle/tables/gate5_cells.csv').open()))
P=list(csv.DictReader(gzip.open(ROOT/'bundle/tables/position_classes.csv.gz','rt')))
B=list(csv.DictReader(gzip.open(ROOT/'bundle/tables/gate5_by_parent.csv.gz','rt')))
LED=list(csv.DictReader((ROOT/'repo/ledger/spend_ledger.csv').open()))
cols=['variants','passing','all_edits_passed_alone','all_edits_passed_alone_and_pass','pass_jaccard_below_0.8','pass_jaccard_below_0.7','pass_jaccard_below_0.5']
levels=['2','3','4','6','8','12','16','24','full']; rows=[]
CMD='python3 /tmp/a1_gate5_analysis.py (independent script; reads only named CSV/JSONL and Markdown inputs)'
def cells(stages=('s1','s2','s3'),arm=None,level=None):
 rr=[r for r in C if r['stage'] in stages and (arm is None or r['arm']==arm) and (level is None or r['edit_distance']==str(level))]
 return {k:sum(int(r[k]) for r in rr) for k in cols}
def rate(c):return c['passing']/c['variants']
def serial(x):return json.dumps(x,sort_keys=True,ensure_ascii=False) if isinstance(x,(dict,list,tuple)) else str(x)
def add(id,claim,source,method,found,claimed,tol,verdict,notes='',type='Claim-level'):
 rows.append(dict(id=id,type=type,claim=claim,source_artifact=source,method_used=CMD+'; '+method,value_found=serial(found),value_claimed=serial(claimed),tolerance=tol,verdict=verdict,notes=notes))
stages={s:cells((s,))['variants'] for s in ('s1','s2','s3')}
allp={b['pid'] for b in B}; pidmap={p['pid']:p for p in P};ctrl={p['pid'] for p in P if int(hashlib.blake2b(('ctrl|'+p['pid']).encode(),digest_size=4).hexdigest(),16)%10==0}
aggparent=collections.defaultdict(lambda:[0,0])
for b in B:
 q=aggparent[b['arm'],b['edit_distance']];q[0]+=int(b['variants']);q[1]+=int(b['passing'])
parent_discrep=[(a,k) for (a,k),(n,p) in aggparent.items() if (n,p)!=(cells(arm=a,level=k)['variants'],cells(arm=a,level=k)['passing'])]
actual_ctrl={b['pid'] for b in B if b['arm']!='A'}
static_refs='repo/scripts/gate5/gate5_build_verify.py:4-14,25-29,69-108; repo/scripts/gate5/gate5_topup.py:17-20,81-102; repo/scripts/gate5/gate5_topup3.py:17-20,84-105; repo/docs/SPECIFICATION.md:162-172'
add('SA-7','Arm definitions, edit ladder, draws, seeds, control tenth and variant count',static_refs+'; bundle/tables/gate5_cells.csv; bundle/tables/gate5_by_parent.csv.gz','Read scripts without executing; sum cell counts; reconcile per-parent table; recompute blake2b control membership',dict(stages=stages,total=sum(stages.values()),parents=len(allp),eligible_control_parents=len(actual_ctrl),all_hash_selected_parents=len(ctrl),control_membership_mismatch=len(actual_ctrl-ctrl),by_parent_cell_mismatches=len(parent_discrep),ladder=[2,3,4,6,8,12,16,24],draws=[20,40,80,10]),'12,923,568; arms A/B/C/D, ladder and draws as stated','Exact counts; static code comparison','PASS','Position/proposal raw alternatives are absent, so uniqueness and actual edited code cannot be re-executed. The requested script-reading and cell-count methods were completed. Extra full-interface level is added only when interface size is not already on the ladder.','Sandbox-auditable')
armrates={a:{k:rate(cells(arm=a,level=k)) for k in levels} for a in 'ABCD'}
minority={k:min(cells(level=k)['passing'],cells(level=k)['variants']-cells(level=k)['passing'])/cells(level=k)['variants'] for k in levels}
# Compare reported final per-arm pass shares, parent counts and variants to cell/by-parent tables.
final_lines=(ROOT/'repo/results/gate5/final_report.md').read_text().splitlines();arm=None;comparisons=[]
for n,l in enumerate(final_lines,1):
 if l.startswith('## Arm '):arm=l.split()[2]
 if arm and l.startswith('| ') and l.split('|')[1].strip() in levels:
  z=[x.strip() for x in l.split('|')[1:-1]]
  if len(z)==9:
   k=z[0];reported=float(z[3].split()[0]);c=cells(arm=arm,level=k);pc=len({b['pid'] for b in B if b['arm']==arm and b['edit_distance']==k})
   comparisons.append(dict(line=n,arm=arm,level=k,passing=rate(c),claimed=reported,pass_error=abs(rate(c)-reported),parents=pc,claimed_parents=int(z[1]),variants=c['variants'],claimed_variants=int(z[2])))
passrate_errors=[x for x in comparisons if x['pass_error']>0.001 or x['parents']!=x['claimed_parents'] or x['variants']!=x['claimed_variants']]
add('SA-8','Passing share by arm/edit distance and minority share >=0.299','bundle/tables/gate5_cells.csv; bundle/tables/gate5_by_parent.csv.gz; repo/results/gate5/final_report.md:10-74','Sum stages, divide passing by variants, compare each final-report arm row; pool arms for minority',dict(arm_rates=armrates,minority=minority,report_mismatches=passrate_errors),'Final-report shares; minimum minority 0.299','0.001 absolute shares; exact parent/variant counts','PASS' if not passrate_errors and min(minority.values())>=.299 else 'FAIL',type='Sandbox-auditable')
add('SA-9','Adjudication re-execution','repo/results/gate5/adjudication.md; bundle/reexec/adjudication_pairs.jsonl','Leg 0','not executed','Shares not equivalent by level and zero control','95% sample interval (not applied; no execution)','NOT AVAILABLE','Leg 0 deferred to a Linux container','Sandbox-auditable')
costs=collections.defaultdict(Decimal)
for r in LED:
 if r['package'].startswith('P1'): costs[r['package']]+=Decimal(r['amount'])
total=sum(costs.values(),Decimal(0))
add('SA-14','Billed GPU-hours through gate 7, by gate','repo/ledger/spend_ledger.csv:2-20; repo/docs/packages/P1_binding_table/P1_PACKAGE.md:74-90','Sum Decimal amounts of P1 ledger rows, excluding P2',dict(by_package={k:str(v) for k,v in costs.items()},total=str(total)),'1973.3 total; stage amounts in P1_PACKAGE cost table','0.1 GPU-hours, Decimal comparison without rounding','PASS','Gate 5 ledger subtotal is 379.1 versus narrative 379.0, a difference exactly at the allowed tolerance. Total difference is 0.03.','Sandbox-auditable')
add('CL-4','Every numerical row and numerical prose in gate5_report.md','repo/docs/packages/P1_binding_table/gate5_report.md','See CL-4 subrows','Cell counts reveal incorrect stage-1 basin totals and full-interface size lower endpoint; runtime/adjudication records partly absent','All numbers reproducible','Exact counts; 0.001 shares; cost 0.1 GPU-hours','FAIL','Aggregate: detailed subrows follow.')
src='repo/docs/packages/P1_binding_table/gate5_report.md'
add('CL-4-T09','Build/verification row',src+':9; bundle/tables/gate5_cells.csv; bundle/tables/gate5_by_parent.csv.gz; repo/ledger/spend_ledger.csv:14','Recount stage 1 variants, parents, excluded parents; parse ledger billing/runtime',dict(variants=stages['s1'],parents=len(allp),excluded=len(P)-len(allp),billed='307.9',node_hours='76.98',longest='2 h 44 min',shortest='not available'),'12,123,198 variants;30,248 parents;46 excluded;76.98 node-hours;34 min shortest;2h44 longest;307.9 GPU-hours','Exact counts;0.1 GPU-hours','PARTIAL','Count and billed amount match. Shortest-node runtime of 34 min is not present outside the report; scheduler records are missing. Ledger independently records node-hours and longest runtime, but those are recorded values, not re-executed timings.')
add('CL-4-T10','Analysis cost and two run durations',src+':10; repo/ledger/spend_ledger.csv:15','Parse ledger amount and recorded two-run description',dict(billed='0.3',runs=2,durations='not available'),'0.3 GPU-hours;two runs;1m20s and2m14s','0.1 GPU-hours','PARTIAL','Billing and number of runs match the ledger; per-run timings absent from provided records.')
add('CL-4-T11','Stage 1 total and rate',src+':11; repo/ledger/spend_ledger.csv:14-15','Sum Decimal ledger amounts; divide by independently recounted variants',dict(billed='308.2',GPU_hours_per_million=308.2/stages['s1']*1e6),'308.2;25.4 per million','0.1 GPU-hours or GPU-hours/million','PASS')
add('CL-4-T12','Stage 2 top-up count and cost',src+':12; repo/ledger/spend_ledger.csv:16','Sum stage2 cells; parse ledger node-hours and split cost',dict(variants=stages['s2'],nodes=16,node_hours='5.81',billed='24.0',verification_only_rate=23.25/stages['s2']*1e6),'347,355;16 nodes;5.81 node-hours;24.0;67 GPU-hours/million','Exact counts;0.1 GPU-hours;0.5 GPU-hours/million for integer-displayed rate','PASS','Rate 67 uses verification-only 23.25 from ledger note; including all 24.0 yields '+str(24/stages['s2']*1e6)+'.')
add('CL-4-T13','Stage 3 top-up count and cost',src+':13; repo/ledger/spend_ledger.csv:17','Sum stage3 cells; parse ledger runtime/cost components',dict(variants=stages['s3'],nodes=16,node_hours='11.68',billed='46.9',verification_only_rate=46.73/stages['s3']*1e6),'453,015;16 nodes;11.68 node-hours;46.9;103 GPU-hours/million','Exact counts;0.1 GPU-hours;0.5 GPU-hours/million integer-display','PASS')
add('CL-4-T14','Gate5 total',src+':14; repo/ledger/spend_ledger.csv:14-17','Sum cells and Decimal ledger amounts',dict(variants=sum(stages.values()),billed=str(costs['P1 gate 5'])),'12,923,568 variants;379.0 GPU-hours','Exact count;0.1 GPU-hours','PASS','Billed subtotal differs by exactly 0.1, within specified tolerance.')
a1={k:cells(('s1',),'A',k) for k in levels}
add('CL-4-T24','ArmA shares and per-edit survival',src+':24; bundle/tables/gate5_cells.csv','Compute stage1 A pass shares, kth roots and constant-survival projection',dict(passing={k:rate(a1[k]) for k in levels},survival={k:rate(a1[k])**(1/int(k)) for k in levels if k!='full'},constant_projection=.996**24),'A shares0.992,0.958,0.845,0.710,0.578,0.366,0.356;survival0.996,0.989,0.979,0.972,0.966,0.959;projection0.908','0.001 absolute shares','PASS')
# Mean interface-position single-edit success, as stated in gate4b source.
mean_ps=[]
for r in P:
 for t in r['per_position_alts_slash_pass'].split():
  a,p=map(int,t.split('/'))
  if a>=5 and 0<p<a:mean_ps.append(p/a)
mp=sum(mean_ps)/len(mean_ps)
add('CL-4-T25','Positions-only and no-map shares; single-edit approximation',src+':25; bundle/tables/gate5_cells.csv; bundle/tables/position_classes.csv.gz','Stage1 rates; mean per-interface-position p/a then powers',dict(B={k:rate(cells(('s1',),'B',k)) for k in levels},C={k:rate(cells(('s1',),'C',k)) for k in levels},interface_mean=mp,powers=[mp**i for i in [2,3,4]]),'B0.076,0.021,0.007,0.001,0.000;C0.073,0.030,0.014,0.004,0.002,0.000;mean0.266;powers0.071,0.019,0.005','0.001 absolute shares','PASS')
addinfo={k:cells(('s1',),'B',k) for k in ['2','3','4','6']}
add('CL-4-T26','Additivity conditional on all edits passing alone',src+':26; bundle/tables/gate5_cells.csv','Recompute all-edits-passed-alone conditional rates for stage1 B',dict(all_passed_alone={k:dict(n=c['all_edits_passed_alone'],passing=c['all_edits_passed_alone_and_pass'],rate=c['all_edits_passed_alone_and_pass']/c['all_edits_passed_alone']) for k,c in addinfo.items()}),'0.994 at2 (4570);0.979 at3;0.964 at4;0.941 at6;rescue0.003 with one failing edit and <=0.012','Exact counts;0.001 shares','PARTIAL','The table retains only all-edits-passed-alone tallies. Counts split by exact number of failing-alone edits (needed for 0.003 and <=0.012) are missing; the full per-variant verdict files are on ALPS. The all-alone shares match.')
add('CL-4-T27','Essential-position armD pass shares',src+':27; bundle/tables/gate5_cells.csv','Recompute stage1 armD rates',{k:rate(cells(('s1',),'D',k)) for k in levels},'0.001,0.003,0.006,0.008,0.009,0.007,0.006 at2,4,8,12,16,24,full','0.001 absolute shares','PASS')
add('CL-4-T28','ArmA basin shares and totals',src+':28; bundle/tables/gate5_cells.csv','Compute exact stage1 A basin numerators divided by passing counts; sum exact numerators',dict(basin={k:{thr:a1[k]['pass_jaccard_below_'+thr]/a1[k]['passing'] for thr in ['0.8','0.5']} for k in levels},total_passing=sum(c['passing'] for c in a1.values()),total_below08=sum(c['pass_jaccard_below_0.8'] for c in a1.values()),at12_all_variants_below08=a1['12']['pass_jaccard_below_0.8']/a1['12']['variants']),'Stage1 passing6,743,761;below0.8=3,725,772;listed basin shares;54% of all variants at12','Exact counts;0.001 shares;0.005 for whole-percent display54%','FAIL','Stage1 exact totals are 6,744,693 and 3,726,566, discrepancies +932 and +794. The listed rates match within .001. The report says the counts were obtained by multiplying shares; multiplying rounded shares is not an exact count.')
st1minor={k:min(cells(('s1',),level=k)['passing'],cells(('s1',),level=k)['variants']-cells(('s1',),level=k)['passing'])/cells(('s1',),level=k)['variants'] for k in levels}
add('CL-4-T29','Stage1 minority balance',src+':29; bundle/tables/gate5_cells.csv','Pool stage1 arms and compute min(p,n-p)/n',st1minor,'0.227,0.245,0.262,0.302,0.349,0.453,0.446,0.282,0.274','0.001 shares','PASS')
# Each adjudication table row is unavailable for the required runtime verification; arithmetic available separately.
fullad={}
for ln,l in enumerate((ROOT/'repo/results/gate5/adjudication.md').read_text().splitlines(),1):
 z=[x.strip() for x in l.split('|')[1:-1]]
 if len(z)==6 and z[0] in levels+['D','control']:
  fullad[z[0]]=dict(sampled=int(z[1]),adjudicated=int(z[2]),ne=int(z[3]),share=int(z[3])/int(z[2]),no_input=int(z[5]),report_line=ln)
for lineno,k in zip(range(45,56),levels+['D','control']):
 q=fullad[k]
 add('CL-4-T'+str(lineno),'Adjudication numerical row '+k,src+':'+str(lineno)+'; repo/results/gate5/adjudication.md:'+str(q['report_line'])+'; bundle/reexec/adjudication_pairs.jsonl','Parse full-report integers and recompute their ratio only; Leg0 not run',dict(parsed_report=q,arithmetic_only=True),'Full adjudication counts/share/95% Wilson interval as printed','No runtime tolerance applied','NOT AVAILABLE','Leg 0 deferred to a Linux container. Full adjudication pair-level records are absent; sample records alone cannot reconstruct full counts. Ratios parsed from a report are not independent verification.')
# Numerical prose checks.
add('CL-4-P16','Prelaunch estimate and cost ratio',src+':16; repo/docs/packages/P1_binding_table/P1_PACKAGE.md:68; repo/ledger/spend_ledger.csv:14','Recompute explicit prelaunch arithmetic; compare measured verification bill',dict(estimate=12013632*10.5/1e6,ratio=307.9/(12013632*10.5/1e6),max_regular_ladder_edits=24),'126 GPU-hours;10.5 per million;2.4 times;24 edits','0.5 GPU-hours for integer display;0.1 ratio;exact ladder','PASS','The prelaunch projected variant count is recorded, not independently measured. The cost rate 10.5 is rounded, so estimate is a displayed calculation.')
midminor={k:min(cells(('s1','s2'),level=k)['passing'],cells(('s1','s2'),level=k)['variants']-cells(('s1','s2'),level=k)['passing'])/cells(('s1','s2'),level=k)['variants'] for k in levels}
add('CL-4-P33','Topup counts and first-topup minority shares',src+':33; bundle/tables/gate5_cells.csv','Sum stage2/stage3 cells; pool stages1+2',dict(topups=[stages['s2'],stages['s3']],minority=midminor),'347355;453015;0.297,0.304,0.301,0.287,0.282','Exact counts;0.001 shares','PASS')
add('CL-4-P35','Final counts, minority shares and armA shares',src+':35; bundle/tables/gate5_cells.csv; bundle/tables/gate5_by_parent.csv.gz','Pool stages1-3 and recount parents',dict(variants=sum(stages.values()),parents=len(allp),minority=minority,A=armrates['A']),'12,923,568;30,248;minority0.300,0.304,0.301,0.302,0.349,0.453,0.446,0.300,0.299;A0.992,0.710,0.366,0.355','Exact counts;0.001 shares','PASS','Full-interface minority fraction is below the nominal .30 target by '+str(.3-minority['full'])+', but matches the displayed .299 claim and SA8 criterion.')
add('CL-4-P37','Topup cost ratios and first estimate',src+':37; repo/ledger/spend_ledger.csv:14-17; repo/docs/packages/P1_binding_table/P1_PACKAGE.md:86','Compute verification-only per-variant rates and ratios',dict(ratios=[(23.25/stages['s2'])/(307.9/stages['s1']),(46.73/stages['s3'])/(307.9/stages['s1'])],estimate_recorded='8.8',actual='24.0'),'2.6 to4 times;estimate8.8;actual24.0','0.1 for ratios/amounts','PASS','The8.8 estimate is only a recorded prelaunch value in package cost table; no estimate log is supplied. Ratios use verification-only numerators noted in ledger.')
add('CL-4-P41','Adjudication design:3000 variants/level and20 fresh inputs',src+':41; repo/scripts/gate5/gate5_adjudicate.py:15-18,31-52,74-79','Read script constants and sampling procedure without execution; inspect sample fresh-input lengths',dict(max_A_samples=3000,max_fresh_inputs=20),'up to3000 passing variants/level;up to20 fresh inputs;stages1+2','Exact static constants','PASS','Actual re-execution deferred; committed report seen counts agree with stages1+2, rather than finalstage3.')
add('CL-4-P57','Clonotype/test-source adjudication shares',src+':57; repo/results/gate5/adjudication.md:18-26','Parse reported full-adjudication numerator/denominator; runtime independent verification unavailable','Only report aggregates and reduced sample supplied','0.168 vs0.098;source0.110,0.112,0.125,0.186,0.417;780/2004','Leg0 not run','NOT AVAILABLE','Leg 0 deferred to a Linux container. Full adjudication pair records are missing; arithmetic on report aggregates is not independent verification.')
seen={k:cells(('s1','s2'),'A',k)['passing'] for k in levels}
expected={k:seen[k]*(1-fullad[k]['share']) for k in levels}
add('CL-4-P59','Adjudication-weighted estimated parent-equivalent passing counts',src+':59; bundle/tables/gate5_cells.csv; repo/results/gate5/adjudication.md:7-15','Multiply independently counted stages1+2 passing cells by1 minus report-adjudication ratio; arithmetic-only estimate',dict(nonfull_expected=sum(v for k,v in expected.items() if k!='full'),nonfull_passing=sum(v for k,v in seen.items() if k!='full'),all_expected=sum(expected.values()),all_passing=sum(seen.values()),no_fresh_fraction={k:fullad[k]['no_input']/fullad[k]['sampled'] for k in levels}),'5.77 of6.69million;5.86of6.80million;9%to18% no fresh input','5000 variants for counts displayed to .01million;0.005 fraction for whole-percent display','PARTIAL','Arithmetic reproduces estimates, but the adjudication rates are reported inputs not independently re-executed. Thus this checks calculation only, not behavioural equivalence.')
fullids={b['pid'] for b in B if b['arm']=='A' and b['edit_distance']=='full'}
fullsizes=[int(pidmap[pid]['n_interface']) for pid in fullids]
add('CL-4-P67','Whole-interface size range',src+':67; bundle/tables/gate5_by_parent.csv.gz; bundle/tables/position_classes.csv.gz','Join full-level parent IDs to interface counts',dict(min=min(fullsizes),max=max(fullsizes),parents=len(fullids),example_min=next(p for p in sorted(fullids) if int(pidmap[p]['n_interface'])==min(fullsizes))),'25 to310 positions','Exact integers','FAIL','The lower endpoint is5, not25. Full-level includes non-ladder interface sizes below25.')
add('CL-4-P68','ArmD rescue below1%',src+':68; bundle/tables/gate5_cells.csv; repo/scripts/gate5/gate5_build_verify.py:101-103','Compute all-stage D rates; read one-essential-edit construction',dict(D=armrates['D'],essential_edits_per_variant=1),'less than1%;one essential edit','Exact inequality and static edit count','PASS')
add('CL-4-P69','Nominal balance target and armA proportion at2 edits',src+':69; bundle/tables/gate5_cells.csv; repo/docs/SPECIFICATION.md:172','Compute final armA count divided by pooled2-edit count; parse specified target',dict(A_share_at2=cells(arm='A',level='2')['variants']/cells(level='2')['variants'],balance_target=.30),'armA69%;balance threshold0.30','0.005 absolute fraction for whole-percent display;exact target','PASS','Pre-result timing of threshold adoption cannot be established beyond the frozen specification text without earlier historical investigation; no later commits used.')
# Read-only recorded-sample consistency, not Leg0 runtime verification.
sample_counts=collections.defaultdict(collections.Counter)
for ln,line in enumerate((ROOT/'bundle/reexec/adjudication_pairs.jsonl').open(),1):
 r=json.loads(line);b=r['bin'];sample_counts[b]['records']+=1
 use=[i for i,v in enumerate(r['parent_verdicts']) if v in ('pass','wrong_answer')]
 if not use:sample_counts[b]['unusable']+=1;continue
 ne=any(r['variant_verdicts'][i] in ('runtime_error','timeout') or r['variant_output_hashes'][i]!=r['parent_output_hashes'][i] for i in use)
 sample_counts[b]['adjudicated']+=1;sample_counts[b]['not_equivalent']+=ne
samplejson=json.load((ROOT/'bundle/reexec/adjudication_sample.json').open())
sample_rows={r['stratum']:r for r in samplejson['rows']}
recorded_sample=[]
for k in levels+['D','control']:
 c=sample_counts[k];m=sample_rows[k];lo,hi=m['ci'];fullrate=fullad[k]['share']
 recorded_sample.append(dict(level=k,records=c['records'],adjudicated=c['adjudicated'],not_equivalent=c['not_equivalent'],share=c['not_equivalent']/c['adjudicated'],recorded_ci=m['ci'],sample_summary_matches=c['adjudicated']==m['adjudicated'] and c['not_equivalent']==m['not_equivalent'],full_report_share=fullrate,full_share_inside_sample_CI=lo<=fullrate<=hi))
notes=[dict(kind='discrepancy',source=src+':28',text='Stage1 armA exact passing/below0.8 counts differ from narrative; seeCL-4-T28.'),dict(kind='discrepancy',source=src+':67',text='Full-interface level lower endpoint5 versus stated25; seeCL-4-P67.'),dict(kind='recorded_sample',source='bundle/reexec/adjudication_pairs.jsonl; bundle/reexec/adjudication_sample.json; repo/results/gate5/adjudication.md:14',text='Recounted922 recorded pairs.24-edit sample has33/86 not-equivalent, whereas full report has709/2744. The full rate falls below the recorded sample95% interval. No program was executed, so SA9 and all Leg0 rows remainNOT AVAILABLE.'),dict(kind='limitation',source=src+':65',text='Stage3 variants not included in adjudication; text states limitation.'),dict(kind='unfavourable',source=src+':24-29,33,35',text='Interaction lowers armA pass share with distance; armB below armC at3/4 edits; stage1 balance misses0.30 at2/3/4/24/full; finalfull minority remains0.2992957389468732. Described quantitatively in same table style as favourable results.'),dict(kind='unfavourable',source=src+':16,37',text='Verification cost2.4times prelaunch estimate and topup cost2.6to4times stage1; stated explicitly beside measured cost.'),dict(kind='unfavourable',source=src+':27,28,59,65-66',text='Unknown essential-rescue mechanism; distinct clonotypes among far variants unmeasured; fresh-input disagreement rises with distance; parent correctness on fresh inputs unverified; high-distance positives less certain; stage3 not sampled. Stated explicitly, though disagreement is labelled false-pass despite uncertainty over which program is wrong.'),dict(kind='unfavourable',source=src+':59',text='Whole-interface disagreement below24-edit level with reason unknown;9to18percent unavailable fresh-input samples; quantitatively stated.')]
stage_snapshots={}
for ss,label in [(('s1',),'stage1'),(('s1','s2'),'stages1and2'),(('s1','s2','s3'),'final')]:
 stage_snapshots[label]={}
 for include_full in (False,True):
  rr=[r for r in C if r['stage'] in ss and r['arm']=='A' and (include_full or r['edit_distance']!='full')]
  stage_snapshots[label]['with_full' if include_full else 'without_full']={k:sum(int(r[k]) for r in rr) for k in ['variants','passing','pass_jaccard_below_0.8']}
sixedit={}
for aa in ('A','BCD','ABCD'):
 rr=[r for r in C if r['arm'] in aa and r['edit_distance']=='6'];n=sum(int(r['all_edits_passed_alone']) for r in rr);p=sum(int(r['all_edits_passed_alone_and_pass']) for r in rr)
 sixedit[aa]=dict(all_alone=n,passing=p,share=p/n)
notes.append(dict(kind='discrepancy',source='repo/docs/OUTLINE.md:94; bundle/tables/gate5_cells.csv',text='The outline combines final library size with 6.8million armA passing and3.7million below0.8. No single stage snapshot (including or excluding full) jointly rounds to6.8and3.7 million at one-decimal precision. Stage1+2 including full, the adjudication snapshot, has6797459 passing and3778230 below0.8; final including full has6960153 and3937530. CL-4-P59 arithmetic uses stages1+2, explicitly consistent with gate5_report.md:41and65; it is not the finalstage3 library.'))
notes.append(dict(kind='discrepancy',source='repo/docs/OUTLINE.md:94; repo/docs/packages/P1_binding_table/gate5_report.md:26; bundle/tables/gate5_cells.csv',text='Outline unqualified all-edits-passed-alone >=94percent up to6edits is false if armA is included. ArmA at6=1060742/1169456; allarms=1061306/1170024. Package quantity row26 explicitly says additivity armsB,C,D; this restricted quantity is consistent, with pooled564/568 and armB64/68. The scope qualifier is lost in the outline.'))
output=dict(rows=rows,notes=notes,recorded_sample=recorded_sample,computed=dict(stages=stages,stage_snapshots=stage_snapshots,sixedit_all_pass_alone=sixedit,costs={k:str(v) for k,v in costs.items()},total=str(total),arm_rates=armrates,minority=minority,static_refs=static_refs),command=CMD)
Path('/tmp/a1_gate5.json').write_text(json.dumps(output,indent=2))
print(json.dumps({'rows':len(rows),'verdicts':dict(collections.Counter(r['verdict'] for r in rows)),'recorded_sample':recorded_sample,'output':'/tmp/a1_gate5.json'},indent=2))

```

Command: `python3 /tmp/a1_figures_audit.py`

```python
from pathlib import Path
import collections,csv,gzip,json,re,math
import numpy as np
import pandas as pd

ROOT=Path.cwd();B=ROOT/'bundle';R=ROOT/'repo';OUT=Path('/tmp/a1_figures_mirror.json')
rows=[];notes=[]
def add(id,claim,src,found,claimed,verdict='PASS',notes='',method='Independent table aggregation; python3 /tmp/a1_figures_audit.py',tol='absolute 0.001 for numeric values; exact keys and dimensions'):
 rows.append(dict(id=id,type='Claim-level',claim=claim,source_artifact=src,method_used=method,value_found=found,value_claimed=claimed,tolerance=tol,verdict=verdict,notes=notes))

def compare(name,expected,keys,detail='',verdict=None):
 p=R/'source_data/P1'/name;actual=pd.read_csv(p,dtype={'edit_distance':str})
 if keys:
  actual=actual.sort_values(keys).reset_index(drop=True); expected=expected.sort_values(keys).reset_index(drop=True)
 diffs=[];maxd=0.;nc=0
 if list(actual.columns)!=list(expected.columns):
  if set(actual.columns)==set(expected.columns):expected=expected[actual.columns]
  else:diffs.append({'column_names':{'found':list(expected.columns),'claimed':list(actual.columns)}})
 if len(actual)!=len(expected):diffs.append({'n_rows':{'found':len(expected),'claimed':len(actual)}})
 if not diffs:
  for c in actual:
   aa=actual[c];ee=expected[c]
   if pd.api.types.is_numeric_dtype(aa) and pd.api.types.is_numeric_dtype(ee):
    a=aa.to_numpy(dtype=float);e=ee.to_numpy(dtype=float);d=np.abs(a-e)
    ok=(d<=.001)|(np.isnan(a)&np.isnan(e));maxd=max(maxd,float(np.nanmax(d)) if len(d) and not np.isnan(d).all() else 0);nc+=len(a)
   else:
    a=aa.fillna('<MISSING>').astype(str).to_numpy();e=ee.fillna('<MISSING>').astype(str).to_numpy();ok=a==e
   for i in np.flatnonzero(~ok)[:20]:diffs.append({'row_csv':int(i)+2,'column':c,'found':str(ee.iloc[i]),'claimed':str(aa.iloc[i])})
 found={'rows_recomputed':len(expected),'numeric_cells_compared':nc,'max_absolute_difference':maxd,'mismatches':diffs}
 add('CL-8-'+name[:-4],name,'repo/source_data/P1/'+name+'; '+detail,found,{'rows':len(actual),'all_cells':str(p.relative_to(ROOT))},verdict or ('PASS' if not diffs else 'FAIL'),detail)

prob=pd.read_csv(B/'tables/problems.csv');prog=pd.read_csv(B/'tables/programs.csv.gz',dtype={'verdict':str});prog['passing']=prog.verdict.map(lambda v:bool(v) and set(v)=={'p'})
a=prob.groupby(['source','certified']).size().rename('problems').reset_index();compare('fig2a_problems_by_source.csv',a,['source','certified'],'bundle/tables/problems.csv')
a=prog.groupby(['lineage','temperature']).agg(programs=('passing','size'),passing=('passing','sum')).reset_index();a['pass_share']=a.passing/a.programs;compare('fig2a_programs_by_lineage_temperature.csv',a,['lineage','temperature'],'bundle/tables/programs.csv.gz')
cl=[];lv=[]
for l in (B/'tables/clonotype_levels.jsonl').open():
 r=json.loads(l);t=r['levels']['token']['0.80'];cl.append([r['uid'],t['all'],t['pass'],t['fail']])
 for level,d in r['levels'].items():
  for th,c in d.items():lv.append({'level':level,'threshold':float(th),'all':c['all'],'passing':c['pass'],'failing':c['fail']})
a=pd.DataFrame(cl,columns=['uid','clonotypes_all','clonotypes_passing','clonotypes_failing']).merge(prob[['uid','n_passing_programs','n_programs']],on='uid');a['has_pass']=a.n_passing_programs>0;a['has_fail']=a.n_passing_programs<a.n_programs;a['has_both']=a.has_pass&a.has_fail
compare('fig2b_clonotypes_per_problem.csv',a,['uid'],'bundle/tables/clonotype_levels.jsonl; bundle/tables/problems.csv. Clonotype counts parsed from committed bundle summary, not independently reconstructed from all code (failing code unavailable).')
a=pd.DataFrame(lv).groupby(['level','threshold']).mean().reset_index();compare('figS2_clonotypes_by_threshold.csv',a,['level','threshold'],'bundle/tables/clonotype_levels.jsonl; means recomputed, per-problem clonotype counts parsed.')
fp=prog[~prog.passing].copy();fp['frac']=fp.verdict.map(lambda v:v.count('p')/len(v));fp=fp.merge(prob[['uid','stratum']],on='uid');edges=np.linspace(0,1,11);fp['bin']=np.searchsorted(edges[1:-1],fp.frac,side='right')
a=fp.groupby(['stratum','bin']).size().rename('failing_programs').reset_index();a['bin_lo']=edges[a.bin];a['bin_hi']=edges[a.bin+1]
compare('fig2c_failing_fraction_of_tests_passed.csv',a,['stratum','bin'],'bundle/tables/programs.csv.gz; bundle/tables/problems.csv. Boundary comparisons before rounding.')
a=prob.groupby('n_tests_kept').size().rename('problems').reset_index();compare('fig2c_tests_per_problem.csv',a,['n_tests_kept'],'bundle/tables/problems.csv')
letters=collections.defaultdict(collections.Counter)
for l,v in zip(fp.lineage,fp.verdict):letters[l].update(v)
a=pd.DataFrame([{'lineage':l,'letter':c,'runs':n} for l,ct in letters.items() for c,n in ct.items() if c!='p']);compare('fig2d_failing_runs_by_letter.csv',a,['lineage','letter'],'bundle/tables/programs.csv.gz; individual verdict letters recounted.')
pc=pd.read_csv(B/'tables/position_classes.csv.gz');totals=collections.Counter();ni=[]
for s in pc.per_position_alts_slash_pass:
 ct=collections.Counter()
 for pair in s.split():
  n,p=map(int,pair.split('/'));ct['n_unclassified' if n<5 else 'n_essential' if p==0 else 'n_neutral' if p==n else 'n_interface']+=1
 totals.update(ct);ni.append(ct['n_interface'])
# The bundle does not retain per-alternative verdict letters, so the two essential
# subclasses can only be parsed, though their sum is checked against per-position counts.
sub=pc[['n_essential_every_test_fails','n_essential_some_tests_pass']].sum()
assert int(sub.sum())==totals['n_essential']
a=pd.DataFrame([{'class':k,'positions':int(sub[k])} for k in sub.index]+[{'class':k,'positions':totals[k]} for k in ['n_neutral','n_interface','n_unclassified']])
compare('fig2e_position_classes.csv',a,['class'],'bundle/tables/position_classes.csv.gz; neutral/interface/unclassified independently recomputed from each n/p pair; essential subclass counts parsed and sum checked. Per-alternative test verdict patterns are absent.',verdict='PARTIAL')
a=pd.Series(ni).value_counts().sort_index().rename_axis('n_interface').reset_index(name='parents');compare('fig2e_interface_positions_per_parent.csv',a,['n_interface'],'bundle/tables/position_classes.csv.gz; each interface count recomputed with at least five alternatives and 0<passing<alternatives.')
bp=pd.read_csv(B/'tables/gate5_by_parent.csv.gz',dtype={'edit_distance':str});rng=np.random.default_rng(0);res=[]
for (arm,k),g in bp.groupby(['arm','edit_distance']):
 g=g.groupby('pid')[['variants','passing']].sum().reset_index();v=g.variants.to_numpy();p=g.passing.to_numpy();n=len(g);bs=[]
 for _ in range(300):
  ix=rng.integers(0,n,n);bs.append(p[ix].sum()/v[ix].sum())
 res.append({'arm':arm,'edit_distance':k,'parents':n,'variants':v.sum(),'passing':p.sum(),'pass_share':p.sum()/v.sum(),'lo':np.percentile(bs,2.5),'hi':np.percentile(bs,97.5)})
a=pd.DataFrame(res);compare('fig2f_passing_share_by_arm_and_edit_distance.csv',a,['arm','edit_distance'],'bundle/tables/gate5_by_parent.csv.gz; parent bootstrap independently implemented with seed 0, 300 draws in lexicographic group order and percentile interpolation matching stated source-data recipe.')
a=pd.read_csv(B/'tables/gate5_cells.csv',dtype={'edit_distance':str}).groupby(['arm','edit_distance']).sum(numeric_only=True).reset_index()
for th in ['0.8','0.7','0.5']:a['basin_share_below_'+th]=a['pass_jaccard_below_'+th]/a.passing.replace(0,np.nan)
compare('fig2f_basin_change.csv',a,['arm','edit_distance'],'bundle/tables/gate5_cells.csv; counts and ratios recomputed.')
bins=collections.defaultdict(lambda:[0,0])
with gzip.open(B/'tables/gate7_runs.csv.gz','rt') as f:
 for r in csv.DictReader(f):
  p=set(r['verdict'])=={'p'};rank=int(r['rank']);c=float(r['cos']);j=float(r['jaccard']) if r['jaccard'] else None
  bs=[('rank','random' if r['role']=='rand' else 'rank 1' if rank==1 else 'rank 2 to 5' if rank<=5 else 'rank 6 to 10' if rank<=10 else 'rank 11 to 20'),('cos',('near, ' if r['role']=='near' else 'random, ')+('cosine 0.9 or more' if c>=.9 else 'cosine 0.8 to 0.9' if c>=.8 else 'cosine 0.7 to 0.8' if c>=.7 else 'cosine 0.6 to 0.7' if c>=.6 else 'cosine below 0.6'))]
  if j is not None:bs.append(('jac','Jaccard 0.3 or more' if j>=.3 else 'Jaccard 0.1 to 0.3' if j>=.1 else 'Jaccard below 0.1'))
  for b in bs:bins[b][0]+=1;bins[b][1]+=p
# gate7_bins deliberately supplies rank bins and near-problem cosine/Jaccard bins,
# with random represented in the rank panel. Check all of those source rows.
bc=pd.read_csv(B/'tables/gate7_bins.csv');a=[]
for r in bc.to_dict('records'):
 n,p=bins[r['kind'],r['bin']];a.append({'kind':r['kind'],'bin':r['bin'],'runs':n,'runs_passing_all_tests':p,'share_passing_all':p/n})
compare('figS7_neighbour_panel.csv',pd.DataFrame(a),['kind','bin'],'bundle/tables/gate7_runs.csv.gz; every verdict and run bin recounted; all counts also match bundle/tables/gate7_bins.csv exactly.')
led=pd.read_csv(R/'ledger/spend_ledger.csv');led=led[(led.kind=='GPU billed')&led.package.str.startswith('P1')];a=led.groupby('package').amount.sum().reset_index().rename(columns={'amount':'gpu_hours_billed'});compare('figS6_cost_by_gate.csv',a,['package'],'repo/ledger/spend_ledger.csv; P1 rows of kind GPU billed summed.')
tally=(R/'results/gate1/inclusion_tally.md').read_text();match=re.search(r'\| all \| (\d+) \| (?:\d+ \| ){6}(\d+) \|',tally);allrow=[x.strip() for x in next(l for l in tally.splitlines() if l.startswith('| all |')).split('|')[1:-1]]
dedup=json.loads((R/'results/gate1/dedup_summary.json').read_text());nremoved=sum(1 for l in (R/'results/gate1/dedup_record.jsonl').open());assert dedup['before']-nremoved==dedup['after'];ngen=len(prob);nbase=int((~prob.recovered).sum())
a=pd.DataFrame([('records',int(allrow[1])),('after the inclusion rules',int(allrow[8])),('after deduplication',dedup['before']-nremoved),('after the controls',nbase),('for generation (with recovered problems)',ngen)],columns=['stage','problems']);compare('figS4_inclusion_funnel.csv',a,['stage'],'repo/results/gate1/inclusion_tally.md; repo/results/gate1/dedup_record.jsonl; bundle/tables/problems.csv. Raw inclusion rules unavailable; parsed source tallies, independently counted dedup rows and problem records. Source-data producer hard-codes this funnel (make_source_data.py final section).')
for name,missing in [('figS1_verifier_error_strata.csv','Full gate 4 adjudication sample and per-variant gate 4 verdicts are absent; bundle gate 5 sample is a different experiment.'),('figS5_scan_summary.csv','Gate 4 per-position scan verdict/proposal records are absent. Summary.json is the producer input, not raw evidence from which its reported counts can be independently verified.')]:
 p=R/'source_data/P1'/name;a=pd.read_csv(p);committed='repo/results/gate4/'+('verifier_error_strata.json' if 'S1' in name else 'summary.json')
 add('CL-8-'+name[:-4],name,str(p.relative_to(ROOT))+'; '+committed,'NOT AVAILABLE; '+missing,{'rows':len(a),'claimed_table':str(p.relative_to(ROOT))},'NOT AVAILABLE',missing,method='Read producer and source table; no independent raw table exists in bundle.')

def mol(id,claim,src,found,claimed,verdict,notes):
 add(id,claim,src,found,claimed,verdict,notes,method='pdftotext -layout bundled PDF to /tmp/a1_dtsfm.txt or /tmp/a1_vibe.txt; locate quoted quantitative statement by PDF page. No outside lookup.',tol='exact published-paper attribution')
mol('CL-9-R2-Taft','Taft 2022 exclusion of variants below fitness threshold','repo/docs/OUTLINE.md:87; bundle/refs/','NOT AVAILABLE','Taft 2022','NOT AVAILABLE','No Taft paper is present among the three bundled refs. Citation year is parsed, not independently verified.')
mol('CL-9-R2-Mason','Mason et al. mutated 9 of 10 CDRH3 residues and still found binders','repo/docs/OUTLINE.md:91; bundle/refs/','NOT AVAILABLE','9 of 10','NOT AVAILABLE','The Mason paper is absent from bundle/refs/.')
mol('CL-9-R3-dtSFM','dtSFM whole-cluster holdout at 80% protein-sequence identity','repo/docs/OUTLINE.md:101; bundle/refs/Reddy_dtSFM_bioRxiv_2026.pdf:PDF page 24, Data splitting and leakage taxonomy','80% identity threshold; whole clusters assigned to one partition','80%','PASS','Paper page 24 states --min-seq-id 0.8 and --cov-mode 0 -c 0.8. This verifies the attribution to the paper, not the paper\'s own leakage measurements.')
mol('CL-9-R3-sixSFM','Six-SFM paper measures leakage at every evaluated split and excludes thresholds above 10%','repo/docs/OUTLINE.md:101; bundle/refs/Reddy_Vibe Coding SFM_2026.pdf:PDF page 11, leakage verification','all six SFMs at all evaluated thresholds; below 10% retained, exceeding dropped','six; above 10%','PASS','Paper page 11 states the six-model direct measurements and threshold exclusion explicitly. Exact boundary at 10% is expressed as below 10% retained in paper; no equality example is asserted in outline.')
notes.append({'scope':'Molecular mirror','note':'No ::: mol blocks exist in the six package gate reports. OUTLINE R2/R3 blocks are lines 86-92 and 100-106. Their published quantitative attributions are listed separately above; the laboratory reading at line 105 makes a factual zero-random-binding analogy that conflicts with the measured nonzero random panel (root gate7 check).'})
if Path('/tmp/a1_leakage.npz').exists():
 z=np.load('/tmp/a1_leakage.npz');a=pd.DataFrame({'uid':z['uids'][z['held_v2']],'nearest_train_cosine_tlm':z['max_tlm_dot_v2'],'nearest_train_cosine_bge':z['max_bge_dot_v2']})
 compare('fig2g_nearest_training_problem.csv',a,['uid'],'bundle/embeddings/*.npy; bundle/embeddings/uids.json; bundle/split/split_v2.json. Independent root computation in /tmp/a1_leakage.npz reproduces producer\'s float32 dot product of saved fp16 embeddings; root separately reports explicitly normalized cosines.')
 a=pd.DataFrame([{'encoder':en,'threshold':th,'share_heldout_above':float((z['max_'+en+'_dot_v2']>=th).mean())} for en,ths in [('bge',[.95,.92,.90,.88,.86,.85]),('tlm',[.70,.65,.60])] for th in ths])
 compare('figS3_leakage_by_threshold_v2.csv',a,['encoder','threshold'],'bundle/embeddings/*.npy; bundle/split/split_v2.json; /tmp/a1_leakage.npz root independent recomputation. Thresholds applied without rounding to saved-vector float32 dot products, as producer does.')
OUT.write_text(json.dumps({'rows':rows,'notes':notes},indent=2,default=lambda x:x.item() if hasattr(x,'item') else str(x)))
print(json.dumps({'rows':len(rows),'verdicts':dict(collections.Counter(r['verdict'] for r in rows)),'output':str(OUT)},indent=2))

```

Command: `python3 /tmp/a1_root.py`

```python
import os
os.environ['OPENBLAS_NUM_THREADS']='4'
os.environ['OMP_NUM_THREADS']='4'
from pathlib import Path
import json,csv,gzip,hashlib,subprocess,collections,random,re,zlib,time
import numpy as np
import scipy.sparse as sp
from scipy.sparse.csgraph import connected_components
BASE=Path.cwd(); R=BASE/'repo'; B=BASE/'bundle'; T=B/'tables'
res={}; rows=[]
def hfile(p, gz=False):
 h=hashlib.sha256()
 with (gzip.open(p,'rb') if gz else open(p,'rb')) as f:
  for v in iter(lambda:f.read(1<<20),b''): h.update(v)
 return h.hexdigest()
def log(*args): print(*args,flush=True)
# Snapshot only tracked files at frozen commit, and bundle, pruning forbidden names.
paths=subprocess.check_output(['git','-C',str(R),'ls-tree','-r','--name-only','-z','f059ed72701d3d4ede9df2d82f183a720c2f53c4']).split(b'\0')
snap={}
for p in paths:
 if not p: continue
 p=Path(os.fsdecode(p))
 if any(x in ('pilot','withheld') for x in p.parts): continue
 snap[str(Path('repo')/p)]=hfile(R/p)
for root,ds,fs in os.walk(B):
 ds[:]=[d for d in ds if d not in ('pilot','withheld')]
 for f in fs:
  p=Path(root)/f;snap[str(p.relative_to(BASE))]=hfile(p)
json.dump(snap,open('/tmp/a1_initial_hashes.json','w'))
# Hash manifest: original files retained as byte-identical copies, plus parent decompression.
hashes={}
for ln in (B/'HASHES.txt').read_text().splitlines():
 digest, p=ln.split(None,1); hashes[p]=digest
mapping={'gate6/out/split.json':B/'split/split_v1.json','gate6/out_v2/split_v2.json':B/'split/split_v2.json','gate6/out/uids.json':B/'embeddings/uids.json','gate6/out/embeddings_standardised_fp16.npy':B/'embeddings/embeddings_standardised_fp16.npy','gate6/out/embeddings_bge_fp16.npy':B/'embeddings/embeddings_bge_fp16.npy','gate6/out/neighbours.jsonl':T/'neighbours.jsonl','gate6/out_v2/moved.json':B/'split/moved.json'}
res['custody']=[dict(original=o,artifact=str(p.relative_to(BASE)),expected=hashes[o],found=hfile(p)) for o,p in mapping.items()]
res['custody'].append(dict(original='gate3/out/parents.jsonl',artifact='gzip -dc bundle/tables/parents.jsonl.gz (uncompressed bytes)',expected=hashes['gate3/out/parents.jsonl'],found=hfile(T/'parents.jsonl.gz',True)))
log('custody',res['custody'])
assert all(x['expected']==x['found'] for x in res['custody']), 'Custody mismatch stop'
U=json.load(open(B/'embeddings/uids.json')); ix={u:i for i,u in enumerate(U)}; N=len(U)
S={v:json.load(open(B/f'split/split_v{v}.json')) for v in (1,2)}
P=list(csv.DictReader(open(T/'problems.csv'))); pm={r['uid']:r for r in P}
held={v:np.array([S[v][u]['role']=='heldout' for u in U]) for v in (1,2)}
res['split']={}
for v in (1,2):
 cs=collections.defaultdict(list)
 for u in U:cs[S[v][u]['cluster']].append(u)
 res['split'][v]={'held':int(held[v].sum()),'train':int((~held[v]).sum()),'clusters':len(cs),'held_clusters':len({S[v][u]['cluster'] for u in U if S[v][u]['role']=='heldout'}),'mixed_clusters':sum(len({S[v][u]['role'] for u in us})!=1 for us in cs.values()),'held_with_parent':sum(int(pm[u]['n_passing_programs'])>0 for u in U if S[v][u]['role']=='heldout'),'train_with_parent':sum(int(pm[u]['n_passing_programs'])>0 for u in U if S[v][u]['role']=='train')}
res['split']['changed']=[u for u in U if S[1][u]!=S[2][u]]
res['split']['table_mismatches']=sum(any(str(S[v][r['uid']]['cluster'])!=r['cluster'] or S[v][r['uid']]['role']!=r[f'role_v{v}'] for v in (1,2)) for r in P)
res['split']['by_source']={s:dict(all=sum(r['source']==s for r in P),held_v1=sum(r['source']==s and r['role_v1']=='heldout' for r in P)) for s in sorted({r['source'] for r in P})}
res['split']['by_testsource']={s:dict(all=sum(r['test_source']==s for r in P),held_v1=sum(r['test_source']==s and r['role_v1']=='heldout' for r in P)) for s in sorted({r['test_source'] for r in P})}
# Reproduce seed selection from committed cluster labels, no model execution.
cs=collections.defaultdict(list)
for i,u in enumerate(U):cs[S[1][u]['cluster']].append(i)
cl=sorted(cs.values(),key=min);random.Random(20261125).shuffle(cl);chosen=[]
for c in cl:
 if len(chosen)+len(c)<=.2*N*1.02:chosen+=c
 if len(chosen)>=.2*N:break
res['split']['seed_mismatches']=len(set(chosen)^set(np.flatnonzero(held[1])))
# Lexical representation independent implementation of stated crc32 word 3gram, plus exact grams.
st={r['uid']:r['statement'] for r in map(json.loads,open(B/'statements/statements.jsonl'))}
res['statements_uid_match']=set(st)==set(U)
rr=[];cc=[];sizes=[];exactsets=[]
for i,u in enumerate(U):
 w=re.findall(r'\w+',st[u].lower()); gs={' '.join(w[j:j+3]) for j in range(max(1,len(w)-2))};exactsets.append(gs)
 hs={zlib.crc32(g.encode())%(1<<18) for g in gs};rr.extend([i]*len(hs));cc.extend(hs);sizes.append(len(hs))
M=sp.csr_matrix((np.ones(len(rr),dtype=np.float32),(rr,cc)),shape=(N,1<<18));sizes=np.array(sizes); del rr,cc
J=np.zeros((N,N),dtype=np.float16)
for a in range(0,N,128):
 inter=(M[a:a+128]@M.T).toarray();den=sizes[a:a+128,None]+sizes[None,:]-inter
 J[a:a+128]=(inter/np.maximum(den,1)).astype('float16')
np.fill_diagonal(J,-1); jedges=np.argwhere(np.triu(J>=.3,1));log('jaccard done',len(jedges))
np.save('/tmp/a1_jacc.npy',J)
# Actual cosine divides by norms; raw dot also retained for producer-method comparisons.
Q=np.load(B/'embeddings/embeddings_standardised_fp16.npy').astype('float32');qn=np.linalg.norm(Q,axis=1)
C=Q@Q.T;np.fill_diagonal(C,-1);res['tlm_norm_range']=[float(qn.min()),float(qn.max())]
assert np.isfinite(C).all();np.save('/tmp/a1_tlm_dot.npy',C)
res['sweep']=[];lock=json.load(open(R/'results/gate6/lock.json'))
for tau in [.95,.90,.85,.80,.75,.70,.65,.60]:
 ce=np.argwhere(np.triu(C>=tau,1));edges=np.concatenate([ce,jedges]);A=sp.coo_matrix((np.ones(len(edges)),(edges[:,0],edges[:,1])),shape=(N,N))
 nc,labels=connected_components(A,directed=False); counts=np.bincount(labels);top=sorted(map(int,counts),reverse=True)
 norm_bad=int(sum((C[a,b]/qn[a]/qn[b]>=tau)!=(C[a,b]>=tau) for a,b in ce))
 z=dict(tau=tau,clusters=int(nc),largest=top[0],largest_share=top[0]/N,singletons_share=int((counts==1).sum())/N,top5=top[:5]);res['sweep'].append(z)
 if tau==.7:
  groups=collections.defaultdict(list)
  for i,l in enumerate(labels):groups[int(l)].append(i)
  pred={i:j for j,g in enumerate(sorted(groups.values(),key=min)) for i in g}
  res['cluster_label_mismatches']=sum(pred[i]!=S[1][u]['cluster'] for i,u in enumerate(U))
 log('sweep',z)
# Neighbour order/content vs fp16 reconstructed dot; difference margins reported.
NN={r['uid']:r['nn'] for r in map(json.loads,open(T/'neighbours.jsonl'))}; exactrows=setrows=0;omitted_margins=[];cmax=0;jmax=0
for i,u in enumerate(U):
 inds=np.argpartition(C[i],-20)[-20:]; inds=inds[np.argsort(-C[i,inds])];stored=[ix[x[0]] for x in NN[u]]
 exactrows+=list(inds)!=stored;setrows+=set(inds)!=set(stored)
 if set(inds)!=set(stored):omitted_margins.append(float(min(C[i,inds])-min(C[i,stored])))
 for v,c,j in NN[u]:
  k=ix[v];cmax=max(cmax,abs(float(C[i,k])-c));jmax=max(jmax,abs(float(J[i,k])-j))
res['neighbours']={'rows':len(NN),'size_mismatches':sum(len(v)!=20 for v in NN.values()),'own_included':sum(u in [x[0] for x in nn] for u,nn in NN.items()),'order_mismatch_rows':int(exactrows),'set_mismatch_rows':int(setrows),'max_boundary_gap':max(omitted_margins,default=0),'max_dot_vs_stored':cmax,'max_jacc_vs_stored':jmax}
TH=[.95,.92,.90,.88,.86,.85,.80,.75,.70,.65,.60];leak={};arrays={'uids':np.array(U)}
for v in (1,2):
 h=held[v]; tr=~h; a=np.flatnonzero(h); b=np.flatnonzero(tr)
 dot=C[np.ix_(a,b)]; mx=dot.max(1); mt=(dot/qn[a,None]/qn[b][None,:]).max(1);mj=J[np.ix_(a,b)].max(1).astype('float32')
 arrays[f'max_tlm_dot_v{v}']=mx;arrays[f'max_tlm_v{v}']=mt;arrays[f'max_jacc_v{v}']=mj;arrays[f'held_v{v}']=h
 leak[f'tlm_v{v}']={str(t):dict(n=int((mt>=t).sum()),fraction=float((mt>=t).mean()),producer_dot_n=int((mx>=t).sum())) for t in TH}
 leak[f'jacc_v{v}']={str(t):dict(n=int((mj>=t).sum()),fraction=float((mj>=t).mean())) for t in [.3,.5,.7]}
# BGE saved vectors only; no model/tokenizer assets in inputs.
E=np.load(B/'embeddings/embeddings_bge_fp16.npy').astype('float32');en=np.linalg.norm(E,axis=1);BC=E@E.T;np.fill_diagonal(BC,-1);res['bge_norm_range']=[float(en.min()),float(en.max())]
assert np.isfinite(BC).all()
for v in (1,2):
 a=np.flatnonzero(held[v]);b=np.flatnonzero(~held[v]); dot=BC[np.ix_(a,b)];mx=dot.max(1);mt=(dot/en[a,None]/en[b][None,:]).max(1)
 arrays[f'max_bge_dot_v{v}']=mx;arrays[f'max_bge_v{v}']=mt
 leak[f'bge_v{v}']={str(t):dict(n=int((mt>=t).sum()),fraction=float((mt>=t).mean()),producer_dot_n=int((mx>=t).sum())) for t in TH}
res['bge_clusters']=[]
for t in [.95,.92,.90,.88,.86,.85,.80,.75,.70]:
 edges=np.argwhere(np.triu(BC/en[:,None]/en[None,:]>=t,1));a=sp.coo_matrix((np.ones(len(edges)),(edges[:,0],edges[:,1])),shape=(N,N)); nc,lab=connected_components(a,directed=False);counts=np.bincount(lab)
 res['bge_clusters'].append(dict(tau=t,clusters=int(nc),largest=int(counts.max())))
res['leakage']=leak
from scipy.stats import spearmanr
res['spearman_v1']=float(spearmanr(arrays['max_bge_v1'],arrays['max_tlm_v1']).statistic)
li=np.where(np.triu(C>=.7,1));res['bge_link_calibration']={'pairs':len(li[0]),'percentiles':{str(p):float(np.percentile(BC[li],p)) for p in [5,10,25,50]}}
np.savez('/tmp/a1_leakage.npz',**arrays)
json.dump(res,open('/tmp/a1_root_partial.json','w'),indent=2);log('nn',res['neighbours'])
# Gate7 table recount: no execution of programs.
bins=collections.defaultdict(lambda: [0,0,0,0]);letters=collections.defaultdict(collections.Counter);perparent=collections.defaultdict(lambda:collections.defaultdict(lambda:[0,0,0,0]));pairs=collections.Counter();pruns=collections.defaultdict(lambda:{'near':[],'rand':[]});cross=collections.defaultdict(list);paircos={};randpass=[];lengthmis=0;lengthunknown=0;near_mis=0
with gzip.open(T/'gate7_runs.csv.gz','rt') as f:
 for r in csv.DictReader(f):
  pid=r['pid'];own=pid.split('|')[0];target=r['target'];rank=int(r['rank']);c=float(r['cos']);v=r['verdict'];ok=set(v)=={'p'};some=not ok and 'p' in v
  rb='random' if r['role']=='rand' else 'rank 1' if rank==1 else 'rank 2 to 5' if rank<=5 else 'rank 6 to 10' if rank<=10 else 'rank 11 to 20'
  cb=('near, ' if r['role']=='near' else 'random, ')+('cosine 0.9 or more' if c>=.9 else 'cosine 0.8 to 0.9' if c>=.8 else 'cosine 0.7 to 0.8' if c>=.7 else 'cosine 0.6 to 0.7' if c>=.6 else 'cosine below 0.6')
  jb=None if r['jaccard']=='' else 'Jaccard 0.3 or more' if float(r['jaccard'])>=.3 else 'Jaccard 0.1 to 0.3' if float(r['jaccard'])>=.1 else 'Jaccard below 0.1'
  for kind,k in [('rank',rb),('cos',cb),('jac',jb)]:
   if k is None:continue
   x=bins[(kind,k)];x[0]+=1;x[1]+=ok;x[2]+=some;x[3]+=not ok and not some
   x=perparent[(kind,k)][pid];x[0]+=1;x[1]+=ok;x[2]+=some;x[3]+=not ok and not some
  letters[rb].update(v);pruns[pid][r['role']].append((target,rank))
  if pm[target]['n_tests_original'] and pm[target]['n_tests_new']:lengthmis+=len(v)!=int(pm[target]['n_tests_original'])+int(pm[target]['n_tests_new'])
  else:lengthunknown+=1
  if r['role']=='near':
   exp=NN[own][rank-1];near_mis+=target!=exp[0] or c!=exp[1] or float(r['jaccard'])!=exp[2]
  if ok and target!=own:
   pairs[(own,target)]+=1;paircos[(own,target)]=c
   for sv in (1,2):
    if S[sv][own]['role']!=S[sv][target]['role']:cross[sv].append(dict(pid=pid,program_problem=own,problem_passed=target,cos=c))
   if r['role']=='rand':randpass.append(dict(pid=pid,target=target,tests=len(v),v=v))
H=lambda s,d=4:int.from_bytes(hashlib.blake2b(s.encode(),digest_size=d).digest(),'big')
randm=0;exclude=0;size_mis=0
for pid,z in pruns.items():
 own=pid.split('|')[0];ex={own}|{x[0] for x in NN[own]};exclude+=sum(t in ex for t,k in z['rand']);size_mis+=len(z['near'])!=20 or len(z['rand'])!=20
 rng=random.Random(H(pid+'|g7',8));got=[]
 while len(got)<20:
  u=U[rng.randrange(N)]
  if u not in ex and u not in got:got.append(u)
 randm+=set(got)!={t for t,k in z['rand']}
provided={(r['program_problem'],r['problem_passed']):int(r['n_passing_programs']) for r in csv.DictReader(open(T/'gate7_pairs.csv'))}
res['g7']={'runs':sum(x[0] for (kind,k),x in bins.items() if kind=='rank'),'parents':len(pruns),'verdict_length_mismatches':lengthmis,'verdict_length_unavailable':lengthunknown,'near_record_mismatches':near_mis,'random_seed_set_mismatches':randm,'random_exclusion_violations':exclude,'perparent_count_mismatches':size_mis,'pairs_table_matches':dict(pairs)==provided,'ordered_pairs':len(pairs),'passing_program_target_pairs':sum(pairs.values()),'bins':[dict(kind=k,bin=b,runs=x[0],passing=x[1],some=x[2],none=x[3],parents=len(perparent[(k,b)])) for (k,b),x in sorted(bins.items())],'letters':{k:dict(v) for k,v in letters.items()},'random_passes':randpass,'cross_program_pairs':{sv:len(cross[sv]) for sv in (1,2)},'cross_ordered_pairs':{sv:len({(x['program_problem'],x['problem_passed']) for x in cross[sv]}) for sv in (1,2)},'cross_pairs':{sv:[dict(a=a,b=b,n=pairs[(a,b)],cos=paircos[(a,b)]) for a,b in sorted(pairs) if S[sv][a]['role']!=S[sv][b]['role']] for sv in (1,2)}}
res['g7']['functional_held']={sv:sorted({u for a,b in pairs if S[sv][a]['role']!=S[sv][b]['role'] for u in [a,b] if S[sv][u]['role']=='heldout'}) for sv in (1,2)}
res['g7']['direction_v1']=dict(collections.Counter((S[1][a]['role']+'->'+S[1][b]['role']) for (a,b),n in pairs.items() for _ in range(n)))
# Bootstrap deterministic same sample ordering as table; no original program run.
for z in res['g7']['bins']:
 ps=list(perparent[(z['kind'],z['bin'])].values());rng=random.Random(0);bs=[]
 for _ in range(300):
  ss=[ps[rng.randrange(len(ps))] for _ in ps];bs.append(sum(x[1] for x in ss)/max(1,sum(x[0] for x in ss)))
 bs.sort();z['ci']=[bs[int(.025*300)],bs[int(.975*300)]]
# removal rule recomputed from unique pairs.
roles={u:S[1][u]['role'] for u in U};moved=[];rounds=[]
while True:
 cr=[(a,b) for a,b in pairs if roles[a]!=roles[b]];rounds.append(len(cr))
 if not cr:break
 flagged={u for a,b in cr for u in [a,b] if roles[u]=='heldout'};cs={S[1][u]['cluster'] for u in flagged}
 for u in U:
  if roles[u]=='heldout' and S[1][u]['cluster'] in cs:roles[u]='train';moved.append(u)
res['split']['recomputed_rounds']=rounds;res['split']['recomputed_moved_matches']=set(moved)==set(res['split']['changed']);res['split']['recomputed_v2_matches']=all(roles[u]==S[2][u]['role'] for u in U)
json.dump(res,open('/tmp/a1_root_results.json','w'),indent=2)
log('gate7 summary',{k:v for k,v in res['g7'].items() if k not in ('bins','cross_pairs','functional_held','random_passes')})
log('DONE')

```

Command: `python3 /tmp/a1_coscheck.py`

```python
import numpy as np,json,scipy.sparse as sp
from scipy.sparse.csgraph import connected_components
U=json.load(open('bundle/embeddings/uids.json'));N=len(U);Q=np.load('bundle/embeddings/embeddings_standardised_fp16.npy').astype('float32');norm=np.linalg.norm(Q,axis=1);C=np.load('/tmp/a1_tlm_dot.npy');J=np.load('/tmp/a1_jacc.npy');out=[]
for t in [.95,.9,.85,.8,.75,.7,.65,.6]:
 raw=C>=t;actual=C/norm[:,None]/norm[None,:]>=t
 edges=np.argwhere(np.triu(actual|(J>=.3),1));A=sp.coo_matrix((np.ones(len(edges)),(edges[:,0],edges[:,1])),shape=(N,N));nc,l=connected_components(A,directed=False);counts=np.bincount(l)
 out.append(dict(threshold=t,clusters=int(nc),largest=int(counts.max()),edge_difference=int(np.triu(raw!=actual,1).sum())))
json.dump(out,open('/tmp/a1_coscheck.json','w'));print(out)

```

Command: `python3 /tmp/a1_extra.py`

```python
import csv,json,gzip,collections,re
from pathlib import Path
P={r['uid']:r for r in csv.DictReader(open('bundle/tables/problems.csv'))};out={};lens=collections.Counter();missing=0;bad=[];cross=[];S=json.load(open('bundle/split/split_v1.json'))
for r in csv.DictReader(gzip.open('bundle/tables/gate7_runs.csv.gz','rt')):
 p=P[r['target']]
 if p['n_tests_original'] and p['n_tests_new']:
  n=int(p['n_tests_original'])+int(p['n_tests_new'])
  if len(r['verdict'])!=n:bad.append([r['pid'],r['target'],len(r['verdict']),n])
 else:missing+=1
 own=r['pid'].split('|')[0]
 if S[own]['role']!=S[r['target']]['role'] and set(r['verdict'])=={'p'}:cross.append({'pid':r['pid'],'target':r['target'],'program_role':S[own]['role'],'target_role':S[r['target']]['role'],'cos':r['cos'],'verdict':r['verdict']})
out['g7_suite_length']={'mismatch_count':len(bad),'missing_metadata':missing,'examples':bad[:5]};out['v1_cross_program_records']=cross
x=collections.Counter();unknown=[]
for r in P.values():
 if r['n_tests_kept']:x[int(r['n_tests_kept'])]+=1
 else:unknown.append(r['uid'])
out['kept_test_metadata']={'missing':len(unknown),'recovered_missing':sum(P[u]['recovered']=='True' for u in unknown),'reported_hist_total':sum(x.values())}
out['reading_sample_headings']=len(re.findall(r'^## Pair',Path('repo/results/gate6/reading_sample.md').read_text(),re.M))
json.dump(out,open('/tmp/a1_extra_results.json','w'),indent=2);print({k:v for k,v in out.items() if k!='v1_cross_program_records'})

```

Command: `python3 /tmp/a1_tests_histogram_check.py`

```python
from pathlib import Path
import pandas as pd,json
p=pd.read_csv('bundle/tables/problems.csv');full=p.n_tests_original+p.n_tests_new
q=p[p.n_tests_kept.notna()]
stats={'n_problems':len(p),'n_missing_kept':int(p.n_tests_kept.isna().sum()),'missing_kept_recovered':int(p.loc[p.n_tests_kept.isna(),'recovered'].sum()),'n_recovered':int(p.recovered.sum()),'n_strengthened':int((p.n_tests_new>0).sum()),'n_kept_differs_from_full':int((p.n_tests_kept.notna()&(p.n_tests_kept!=full)).sum()),'n_kept_differs_from_original':int((q.n_tests_kept!=q.n_tests_original).sum()),'n_full_missing':int(full.isna().sum()),'source_hist_problems':int(pd.read_csv('repo/source_data/P1/fig2c_tests_per_problem.csv').problems.sum()),'n_kept_tests_total':int(p.n_tests_kept.sum()),'n_original_tests_total':int(p.n_tests_original.sum()),'n_full_tests_total':int(full.sum()),'n_new_tests_total':int(p.n_tests_new.sum()),'recovered_new_tests':int(p.loc[p.recovered,'n_tests_new'].sum()),'full_mean':float(full.mean()),'kept_mean':float(p.n_tests_kept.mean()),'full_hist':{int(k):int(v) for k,v in full.value_counts().sort_index().items()},'kept_hist':{int(k):int(v) for k,v in p.n_tests_kept.value_counts().sort_index().items()},'test_count_csv_used_by_rendering_script':'fig2c_tests_per_problem.csv' in Path('repo/figures/P1/make_figures.py').read_text()}
Path('/tmp/a1_figure_tests_issue.json').write_text(json.dumps(stats,indent=2));print(json.dumps(stats,indent=2))

```

Command: `python3 /tmp/a1_reading_criterion_check.py`

```python
import json,numpy as np,random,re
from pathlib import Path
u=json.loads(Path('bundle/embeddings/uids.json').read_text());s=json.loads(Path('bundle/split/split_v1.json').read_text());print('split sample',str(s)[:300])
E=np.load('bundle/embeddings/embeddings_bge_fp16.npy').astype(np.float32);Q=np.load('bundle/embeddings/embeddings_standardised_fp16.npy').astype(np.float32)
h=np.array([s[x]['role']=='heldout' for x in u]);hi=np.flatnonzero(h);ti=np.flatnonzero(~h)
mv=[];tj=[]
for start in range(0,len(hi),128):
 c=E[hi[start:start+128]]@E[ti].T;j=c.argmax(axis=1);mv.extend(c[np.arange(len(j)),j]);tj.extend(ti[j])
mv=np.array(mv);tj=np.array(tj);qc=np.einsum('ij,ij->i',Q[hi],Q[tj]);sel=(mv>=.88)&(qc<.65)
out={'criterion':'For each heldout, nearest BGE training neighbour >=.88 and TLM cosine of that SAME pair <.65','candidate_count':int(sel.sum()),'nearest_bge_ge_088':int((mv>=.88).sum()),'reported_count':int(re.search(r': (\d+) of',Path('repo/results/gate6/reading_sample.md').read_text()).group(1)),'source':'repo/scripts/gate6/gate6c_sample_pairs.py:24-27; bundle/embeddings/embeddings_bge_fp16.npy; embeddings_standardised_fp16.npy; uids.json; bundle/split/split_v1.json'}
Path('/tmp/a1_reading_criterion_check.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))

```

Command: `python3 /tmp/a1_gate7_profile_check.py`

```python
import collections,csv,gzip,json
from pathlib import Path
allc=collections.defaultdict(collections.Counter);failc=collections.defaultdict(collections.Counter);pairs=collections.defaultdict(collections.Counter)
with gzip.open('bundle/tables/gate7_runs.csv.gz','rt') as f:
 for r in csv.DictReader(f):
  rank=int(r['rank']);b='random' if r['role']=='rand' else 'rank1' if rank==1 else 'rank11to20' if rank>=11 else None
  if b is None:continue
  v=r['verdict'];p=bool(v) and set(v)=={'p'};pairs[b]['all']+=1;pairs[b]['successful' if p else 'failed']+=1;allc[b].update(v)
  if not p:failc[b].update(v)
claimed={'rank1':[.3437,.2633,.3875,.0055],'rank11to20':[.0172,.3483,.6285,.0060],'random':[.0064,.2593,.7302,.0041]}
out={}
for b in claimed:
 a=allc[b];f=failc[b];ta=sum(a.values());tf=sum(f.values());letters=['p','w','r','t']
 out[b]={'pairs':dict(pairs[b]),'all_pair_test_counts':dict(a),'all_pair_total_test_runs':ta,'failed_pair_test_counts':dict(f),'failed_pair_total_test_runs':tf,'all_pair_profile':{c:a[c]/ta for c in letters},'failed_pair_profile':{c:f[c]/tf for c in letters},'claimed_profile':dict(zip(letters,claimed[b])),'all_pair_difference_from_claim':{c:a[c]/ta-claimed[b][i] for i,c in enumerate(letters)},'failed_pair_difference_from_claim':{c:f[c]/tf-claimed[b][i] for i,c in enumerate(letters)}}
result={'method':'python3 /tmp/a1_gate7_profile_check.py; independently recount every verdict letter in bundle/tables/gate7_runs.csv.gz. All-pair profile vs excluding successful pairs (set(verdict)=={p}).','source':'repo/docs/packages/P1_binding_table/gate7_report.md:18; repo/scripts/gate7/gate7_analyse.py:19-23 and35-37.','finding':'Reported profiles reproduce for all pair test runs, not failed pairs alone. Label says failed test run although passing letters are present and successful all-pass pairs also contribute. No numeric mismatch for all-run denominator; denominator label is misleading.','results':out}
Path('/tmp/a1_gate7_profile_issue.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))

```

Additional numeric precision check: `OPENBLAS_NUM_THREADS=4 python3 /tmp/a1_precision.py` recalculated every heldout maximum in float64 via SciPy BLAS. Results: `{"tlm_v1":{"finite":true,"max_abs_difference":2.521385563780676e-06,"threshold_count_difference":{"0.95":0,"0.92":0,"0.9":0,"0.88":0,"0.86":0,"0.85":0,"0.8":0,"0.75":0,"0.7":0,"0.65":0,"0.6":0}},"tlm_v2":{"finite":true,"max_abs_difference":1.5994878674874258e-06,"threshold_count_difference":{"0.95":0,"0.92":0,"0.9":0,"0.88":0,"0.86":0,"0.85":0,"0.8":0,"0.75":0,"0.7":0,"0.65":0,"0.6":0}},"bge_v1":{"finite":true,"max_abs_difference":1.1410419562540852e-06,"threshold_count_difference":{"0.95":0,"0.92":0,"0.9":0,"0.88":0,"0.86":0,"0.85":0,"0.8":0,"0.75":0,"0.7":0,"0.65":0,"0.6":0}},"bge_v2":{"finite":true,"max_abs_difference":1.196757398069792e-06,"threshold_count_difference":{"0.95":0,"0.92":0,"0.9":0,"0.88":0,"0.86":0,"0.85":0,"0.8":0,"0.75":0,"0.7":0,"0.65":0,"0.6":0}}}`. No reported threshold count changes. This resolved floating-point exception flags emitted by the platform float32 BLAS despite finite matrices. A preliminary PyTorch precision-check process stopped at conflicting installed OpenMP runtime initialization before producing results; it did not execute study code or alter input files.

Command: `OPENBLAS_NUM_THREADS=4 python3 /tmp/a1_precision.py`

```python
import numpy as np,json
from scipy.linalg.blas import dgemm
from pathlib import Path
a=np.load('/tmp/a1_leakage.npz');out={}
for enc,file in [('tlm','embeddings_standardised_fp16.npy'),('bge','embeddings_bge_fp16.npy')]:
 e=np.load(Path('bundle/embeddings')/file).astype('float64');e=e/np.linalg.norm(e,axis=1,keepdims=True)
 for v in (1,2):
  h=a[f'held_v{v}'];q=e[h];tr=e[~h];m=[]
  for b in range(0,len(q),128):m.extend(dgemm(1.0,q[b:b+128],tr,trans_b=True).max(1).tolist())
  m=np.array(m);z=a[f'max_{enc}_v{v}'];out[f'{enc}_v{v}']={'finite':bool(np.isfinite(m).all()),'max_abs_difference':float(np.max(np.abs(z-m))),'threshold_count_difference':{str(t):int((m>=t).sum()-(z>=t).sum()) for t in [.95,.92,.9,.88,.86,.85,.8,.75,.7,.65,.6]}}
json.dump(out,open('/tmp/a1_precision_results.json','w'));print(out)

```

The CSV and report are delivered as final audit artifacts. They will not be edited after handoff. Description is kept separate from opinion; this report contains no opinion on the work's interpretation or importance.
