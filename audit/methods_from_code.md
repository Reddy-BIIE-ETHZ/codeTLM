# Methods and mathematics of codeTLM, read from the code (assembled 3 December 2026)

Purpose: a specification that an independent reader (human or model) can verify line by line. Every claim carries a pointer `[script_path:line]`, `[lock/recipe.json]`, `[docs/...]` or `[results/...]` relative to the repository root (`codeTLM/`). The text was extracted from the scripts and configuration of gates 1 to 31 and audits A1 to A5 by four independent read-only passes (§1 to §3, §4 and §5, §6 and §8, §7), and the assembly checked that every pointer resolves to an existing file and line. Where the code differs from an expectation or from a document, the entry is marked `DISCREPANCY:`; where the code does not hold the information, `NOT FOUND IN CODE:`. Equations are LaTeX. Terminology: `problem` and `unrelated problem`, `Qwen-7B (1-body)`, `codeTLM decoder`; the word `statement` appears only inside code identifiers.

## Reading guide: the discrepancies that matter for drafting

1. **Verifier error, generated stratum:** 425 not equivalent (11.6%) in the audited A1 bundle against 422 (11.5%) in the raw gate 4 file; the manuscript uses 425 (ST1).
2. **"Non-binder" is defined two ways in code** (fails at least one test, `lock/recipe.json`; passes none, `dms_alt_split.py`, `scan_analyse.py`). The paper must state which definition each figure uses (§1).
3. **The problem split was built on layer 14** of Qwen2.5-Coder-7B (cosine 0.70, word 3-gram Jaccard 0.3), whereas the heads read layer 18; the layer is `hidden_states[18]` of 28 blocks, 1-based (§1, §4).
4. **Two withholding rules:** the ranker withholds 10% of programs (`holdprog`), the decoder withholds 5% of clusters for validation (`p7val`); 6,222 is after the 512-token filter, which could not be re-run (§1, §7). The P2 heads standardise over 5,878 problems and the P3 heads over 5,808 (§5).
5. **Generation used Hugging Face `transformers` `generate`, not vLLM;** the library version, `top_k` and `repetition_penalty` in effect are not recorded (§2).
6. **Loss:** the lock's description of the InfoNCE loss omits the variant positives and negatives of the P3 `full` model; the Fig. 3 heads have none. The `+1` of 6,294,016 + 1 is the learned temperature (6,294,017); the per-test head has 6,294,018 (`log_t` and `bias`) (§5).
7. **Tie rule:** gate 10 mixes `>` and `>=`; gate 13 is strict (§5).
8. **Target prior 0.750** is the panel restricted to neighbour problems with cosine below 0.8 (3,273 parents); over all parents it is 0.701. **Level 3** is defined for 1,135 of the 1,150 held-out problems. The codeTLM screening numbers of Figure 6 are seed 0 (the three-seed mean is listed separately), and the intervals of Figure 3 are the seed-0 interval drawn around a three-seed mean (§6, §8).
9. **Haiku 5.5 was never a judge (RESOLVED, confirmed by the author, 2 December 2026);** it is a generator in the gate 30 calibration only (Fig. S8d). The three judges were Sonnet 5.5, Opus 5.5 and Fable 5.2 (Fig. 7, Fig. S7c-d). Gate 24 is an inventory, not a judge cascade. Gate 23 records no sampling parameters of the judges (§6).
10. **Intervals:** the library curves of Figure 2c are a 300-resample bootstrap over parents although the figure script's docstring says Wilson; leave-one-rung-out intervals use 200 resamples; the Wilson intervals of Figure S7d and the per-doubling conversions of Figure S5b are derived, not audited (§8).
11. **Top-5% likelihood ratio** is 4.88 in gate 21 and 4.90 in gate 22 (different numbers of programs kept) (§6).
12. **Timing:** 0.0186 is billed GPU-hours per program (6.4 h x 3,600 s / 1,239,280), not an in-script timer; the decoder cost is 0.00437 GPU-s per sample in round 0 and 0.0045 in P7; the gate 30 and gate 31 Claude prompts differ; no text-level deduplication or per-problem cap exists for positive programs; the Qwen 5.5 trillion token count is external (§7).



Repo root: `TLM-paper-codeTLM/codeTLM` (all pointers below are relative to it; `data/` means `../data/`). Conventions: pointers are `[file:LINE]`. "A1 bundle v3" is `../data/A1_bundle_v3/bundle_v3/`. Numbers quoted in the request are the author's expectations; every one is marked CONFIRMED, DISCREPANCY or NOT FOUND IN CODE below. Terminology: problem, unrelated problem, binder (passes every test), partial binder, non-binder, Qwen-7B (1-body). Verdict letters used everywhere: `p` pass, `w` wrong answer, `r` runtime error, `t` timeout, `f` worker failed [scripts/gate2/verify_gate2.py:14].

Two vocabulary notes that the Methods must keep apart (see the list of DISCREPANCY items at the end):
- A binder is a program with verdict string $v$ satisfying $\mathrm{set}(v)=\{\mathtt p\}$ [scripts/gate3/gate3.py:44]. `lock/recipe.json:73` defines "a non-binder fails at least one test". `scripts/gate4/dms_alt_split.py:17` splits the failing programs further: partial binder = fails at least one test and passes at least one (`"p" in v`), non-binder (strict) = passes none (`"p" not in v`). The same split is `n_partial` in `gate3.py:55-56`.
- The repository says "statement" for the text of a problem; this document says problem.

---

## §1 Corpus, test strengthening and data splits

### 1.1 Source datasets and the funnel 50,053 -> 25,130 -> 12,208 -> 10,516 -> +549 = 11,065

Pipeline order (gate 1): `download.py` -> `normalise.py` -> `dedup.py` -> `controls.py` + `controls_report.py` -> `strengthen.py` + `strengthen_report.py` -> `recover.py` + `recover_apply.py` (+ controls and strengthening re-run on the recovered set, `scripts/gate1/recover.sbatch:16-20`) -> `strata.py` merges both into `problems_gate1_all.jsonl`, the file all later gates read [scripts/gate1/strata.py:7].

**Step 0. Download (50,053 rows).** Hub repositories and files kept [scripts/gate1/download.py:14-18]:
- `deepmind/code_contests`: files `data/*.parquet`;
- `BAAI/TACO`: files `ALL/*.parquet`;
- `codeparrot/apps`: `train.jsonl`, `test.jsonl`.
Each repository is pinned to the hub revision seen at the start (`info.sha`), every file size is asserted equal to the hub metadata [download.py:53], each file is read (parquet footer and first row group, or first 20 json lines) before it is hashed [download.py:29-43, 55]. Result: 53 files, 11.44 GB, 50,053 rows; revisions CodeContests `802411c3`, TACO `d593ed0a`, APPS `21e74ddf`; licences CC-BY-4.0, Apache-2.0, MIT [docs/packages/P1_binding_table/gate1_report.md:9]; manifest `results/gate1/data_manifest.json`. Records per source: APPS 10,000; CodeContests 13,610; TACO 26,443 [results/gate1/inclusion_tally.md:3-6].

**Step 1. Inclusion rules (25,130 kept).** `normalise.py` drops nothing; each record carries a list `exclude` of reasons and a record is included iff the list is empty [normalise.py:1-13, 66]. Exact rules:
- `not_stdio`: CodeContests: `input_file` or `output_file` non-empty [normalise.py:70]; APPS/TACO: `fn_name` in the `input_output` json or non-empty `starter_code` [normalise.py:86-87].
- usable tests: all `(input, output)` pairs, public tests first, then others in source order (CodeContests order `public_tests`, `private_tests`, `generated_tests` [normalise.py:72-74]); a pair is dropped if not both strings or if the input is longer than `MAX_IN = 200,000` characters; at most `MAX_TESTS = 40` tests and `MAX_TEST_BYTES = 2,000,000` characters of test text are kept [normalise.py:20, 30-39].
- `too_few_tests`: fewer than 3 usable tests [normalise.py:58-59].
- `interactive`: regex `INTERACTIVE` matches the problem text: `\binteractive (problem|task|judge)|\bthis is an interactive\b|\binteraction\b|\bflush (the )?(output|stdout)|\bfflush\b|\bstdout\.flush\b` (case-insensitive) [normalise.py:26, 60-61].
- `special_judge_hint`: regex `SPECIAL` (alternation of 26 phrases such as `print any`, `any valid`, `in any order`, `absolute (or relative )?error`, `precision`, `checker`, `special judge`; full list [normalise.py:21-25]) matches the problem text [normalise.py:62-63].
- `float_output`: some whitespace token of some expected output matches `^[+-]?\d+\.\d+([eE][+-]?\d+)?$` [normalise.py:27, 64-65].
- `no_statement`: empty problem text [normalise.py:56-57].
- Per test time limit: $t_\ell=\min(\max(t,1),4)$ seconds, 4.0 s if absent or zero [normalise.py:46-52]. In the final table 3,706 problems have 4.0 s, 4,042 have 2.0 s, 2,691 have 1.0 s, 602 have 3.0 s (computed from `problems_gate1_all.jsonl`, A1 bundle `originals/gate1/problems_gate1_all.jsonl.gz`).
- Reference programs: up to `MAX_REFS = 5` Python 3 programs of at most `MAX_REF = 20,000` characters; CodeContests language code 3 = Python 3 [normalise.py:28, 76]; APPS/TACO: strings of the `solutions` json [normalise.py:91-94].
Counts per source and per reason (a problem can carry several reasons) [results/gate1/inclusion_tally.md:3-6, gate1_report.md:16-25]:

| source | records | not_stdio | <3 tests | interactive | special_judge_hint | float_output | included |
|---|---|---|---|---|---|---|---|
| APPS | 10,000 | 3,401 | 3,596 | 10 | 1,499 | 436 | 3,400 |
| CodeContests | 13,610 | 22 | 583 | 156 | 2,627 | 742 | 10,123 |
| TACO | 26,443 | 5,980 | 9,575 | 165 | 3,942 | 1,166 | 11,607 |
| all | 50,053 | 9,403 | 13,754 | 331 | 8,068 | 2,344 | 25,130 |

`no_statement` is 0 in every source. 25,130 problems have no reason; 17,466 of them have a Python 3 reference.

**Step 2. Deduplication (12,208 kept; 12,922 removed).** Only the 25,130 problems with empty `exclude` enter [dedup.py:31-35]. Problem text is lower-cased, `$`, `\command`, `{ } ^ _` replaced by spaces, then `re.findall(r"[a-z0-9]+")` [dedup.py:18-20]. Shingle set $S$ = set of 8-byte blake2b hashes of word 5-grams (a text with fewer than 5 words gets the hash of the whole text) [dedup.py:15, 22-25]. Duplicate iff
$$J(S_a,S_b)=\frac{|S_a\cap S_b|}{|S_a\cup S_b|}\ \ge\ 0.8$$
[dedup.py:15, 65-66]. Candidate pairs by MinHash with 128 permutations in 16 bands of 8 rows (signature entry $\min_{x\in S}(A_i x+B_i)$ in uint64 arithmetic, `RandomState(0)` [dedup.py:37-45]); two problems become candidates if any band signature is identical; buckets with more than 200 members are skipped [dedup.py:46-55]; each candidate pair is verified exactly [dedup.py:63-68]. Duplicates form connected components (union-find) [dedup.py:57-68]. One member per component is kept, the minimum of the key (has a Python 3 reference first, then more tests, then source order CodeContests < TACO < APPS, then uid) [dedup.py:16, 72-74]. Result: 25,130 -> 12,208; 9,526 groups with duplicates, largest group 18; removals by (removed->kept): TACO->CodeContests 7,668, APPS->CodeContests 1,776, APPS->TACO 1,623, CodeContests->TACO 965, CodeContests->CodeContests 785, TACO->TACO 105; kept CodeContests 8,373, TACO 3,834, APPS 1; 8,653 kept problems have a Python 3 reference [results/gate1/dedup_summary.json].

**Step 3. Controls (12,208 -> 10,516).** `controls.py` runs, in the sandbox of §1.2, on every deduplicated problem that has references (8,653 problems) [controls.py:65-77]:
- positive control: every reference on every test, with the hash of each output;
- determinism: first reference run a second time; verdicts and hashes must agree (`det_same_hashes`) [controls.py:71, 94];
- negative control A: first reference with its NAME/OP/NUMBER/STRING tokens shuffled (python `tokenize`, `random.Random(seed)`), joined by spaces; the harness must report failure [controls.py:21-28, 72-75];
- negative control B: up to 4 mutants of the first reference (kind cycles over delete a non-comment line, change an integer constant by $\pm1$, flip `<`<->`<=` or `>`<->`>=`), seed = blake2b-4 of `uid+"mutant"` [controls.py:30-56, 76-77].
`controls_report.py` adds exclusion reasons [controls_report.py:34-45]: `reference_fails` (no reference passes every test), `nondeterministic` (first reference's second run differs), `multiple_answers` (on some test at least two references fail with at least two distinct non-empty output hashes, so the expected output is not unique). Counts: 1,542, 10 and 435 (the reasons overlap) [results/gate1/controls_report.md]. A problem is kept iff `exclude` stays empty [controls_report.py:63]. Problems without any reference are kept and marked uncertified (`certified = False`); the certified flag is: has references, no exclusion, and at least one reference passes every test [controls_report.py:61]. Result: 10,516 = 6,961 certified (CodeContests 5,138, TACO 1,822, APPS 1) + 3,555 with no reference program (CodeContests 2,545, TACO 1,010) [results/gate1/controls_report.md; gate1_report.md:43-49]. Note that 12,208 - 8,653 = 3,555, so the arithmetic is 8,653 - 1,692 excluded = 6,961 certified. "After the controls" therefore includes the 3,555 problems on which the controls cannot act.

**Step 4. Recovery of 549 problems (10,516 -> 11,065).** `recover.py`: candidates are normalised records whose reasons are a non-empty subset of {`special_judge_hint`, `float_output`} and that have at least 2 Python 3 references [recover.py:17, 22]; those that duplicate a problem already in the 10,516 or an earlier candidate (same word 5-gram Jaccard $\ge0.8$, same MinHash) are removed [recover.py:25-54]; 2,000 candidates remain (special-judge reason only 1,600, decimal only 115, both 285) [gate1_report.md:58]. `recover_apply.py` accepts a candidate iff every reference passes every test, the first reference is deterministic, and no test has two references failing with different outputs [recover_apply.py:18-27]; accepted problems get `certified = True`. Result: 549 accepted (530 + 17 + 2) [results/gate1/recover/recover_report.md]; they then go through `strengthen.py` (8,739 new tests, 455 of 549 problems received at least one, none rest on a single reference [results/gate1/recover/strengthen_report.md]). Total problems for generation: 10,516 + 549 = 11,065, of which 7,510 certified (6,961 + 549) and 3,555 uncertified; mean 46.27 tests per problem; file sha256 `74c335832b21e226642790fa9e63947ed982309e6aa10a992ede5abdb4ffced8` [gate1_report.md:64]. I re-hashed the decompressed file in the A1 bundle: identical, 11,065 rows, mean 46.2736 tests, 122,148 new tests in all (113,409 + 8,739).
Rule asymmetry to state in the Methods: the main set is certified when at least one reference passes every test (`controls_report.py:61`); the recovered set requires every reference to pass (`recover_apply.py:20`).

The 3,555 uncertified problems are certified later when a generated program passes every test: 1,351 of 3,555 (0.380) [results/gate3/report.md:5; gate3.py:118-119].

Test-source label (the seven strata used throughout) [scripts/gate1/strata.py:19-25]: `generated` if any test has `src == "generated_tests"`; else `public+private` if any `private_tests`; else `public` if any `public_tests`; else `unlabelled` (TACO and APPS tests have `src == "tests"`); suffix `+strengthened` if any test `src` starts with `strengthened`. Counts: generated 2,985; generated+strengthened 3,714; public 49; public+private 377; public+private+strengthened 623; unlabelled 1,382; unlabelled+strengthened 1,935 (sum 11,065; recomputed from A1 bundle `tables/problems.csv`). `mutant_survival` label (none, 0, low $\le0.25$, mid $\le0.5$, high $>0.5$) is the share of mutants passing the final suite [strata.py:26-30].

### 1.2 Execution sandbox and verdict classification

Invocation. Every program run goes through `sandbox_pool.pool(n)` (a `multiprocessing.Pool`, `n` = 280 workers on a 288-CPU node for gates 1, 2, 4, 5; 250 for the adjudications) [scripts/sandbox/sandbox_pool.py:79-80; scripts/gate1/controls.sbatch:8,15; scripts/gate2/verify_node.sbatch:8,15]. Each pool process owns one `bwrap` worker [sandbox_pool.py:18-31]:
- namespaces: `--unshare-user --unshare-pid --unshare-net --unshare-ipc --unshare-uts --die-with-parent --new-session` [sandbox_pool.py:19];
- file system: host `/usr /lib /lib64 /bin /sbin /etc /path/to/uenv` read-only; no home, scratch or project directory [sandbox_pool.py:20-21, `docs/packages/P1_binding_table/gate1_report.md:94`];
- writable areas: tmpfs `/tmp` of `TMP_BYTES = 256 << 20` and tmpfs `/sbx/work` of `WORK_BYTES = 64 << 20` [sandbox_pool.py:15-16, 22]; both purged before every test [scripts/sandbox/sandbox_worker.py:11-21, `verify_fast.py:51-52`];
- environment cleared; `PATH=/usr/bin:/bin`, `HOME=/tmp`, `PYTHONDONTWRITEBYTECODE=1`; interpreter `/path/to/uenv/env/default/bin/python3 -I` [sandbox_pool.py:14, 24-25];
- the parent talks to the worker with one JSON line each way [sandbox_pool.py:34-49, 51-66].
Python version: NOT FOUND IN CODE (the path is `/path/to/uenv/env/default/bin/python3` of the uenv `pytorch/v2.9.1:v2`, `controls.sbatch:10`). The documents state Python 3.12.12 as "the interpreter that runs the tests" [docs/packages/P6_offtarget/DEFINITIONS_LEVEL2A.md:37] and the audit replay container used Python 3.12 [audit/A1/CLOSURE_NOTES.md:122]. `environment.yml:4` says `python=3.11` but that file is a placeholder (`environment.yml:1`) and does not describe the sandbox: DISCREPANCY (3.11 placeholder against 3.12.12 used).

Resource limits. There is no cgroup, memory or CPU cap in the code beyond the per-test rlimits set in the forked child [scripts/sandbox/verify_fast.py:19-23]:
- `RLIMIT_NPROC` 64; `RLIMIT_AS` $2\ \mathrm{GiB}$ ($2\ll30$ bytes); `RLIMIT_CPU` $\lfloor t_\ell\rfloor+1$ seconds; `RLIMIT_FSIZE` $10^7$ bytes;
- `sys.setrecursionlimit(1000)`; stdin is the test input as a file, stdout a file, stderr `/dev/null`; every descriptor 3..4095 closed (`os.closerange`) [verify_fast.py:24-31].
RAM of the node and the number of CPUs are not constrained per worker; the sbatch requests `--cpus-per-task=288` and no memory option (e.g. `scripts/gate1/controls.sbatch:3-10`). The reference to the hostile-program test (20 programs, canary file intact, `kill_pid1` returns a normal verdict because the PID namespace ignores signals from inside) is `scripts/sandbox/sandbox_tests.py:14-35`, `gate1_report.md:12, 81`. The fork runner agrees with a subprocess runner on 1,431 of 1,431 test verdicts [gate1_report.md:84].

Time limits.
- per test: wall-clock $t_\ell$ (the problem's `time_limit`, between 1 and 4 s) enforced with `pidfd_open` and `select([pfd],[],[],tl)`; on expiry the process group gets `SIGKILL` [verify_fast.py:58-68];
- per suite (one program): the parent waits $t_\ell\cdot n_{\rm tests}+20$ s for the verdict line, otherwise kills and restarts the worker and records `f` for every test [sandbox_pool.py:34-35, 47-49];
- per group of programs sharing one suite: $t_\ell\cdot n_{\rm tests}\cdot n_{\rm programs}+20$ s [sandbox_pool.py:53, 64-66]. Group sizes: 8 programs (gate 2 [scripts/gate2/verify_gate2.py:30]), 10 (gate 4 scan [scripts/gate4/scan_verify.py:37], gate 5 [scripts/gate5/gate5_build_verify.py:128]), one position's alternatives (gate 4b [scripts/gate4/dms_verify.py:40]), 20 typed variants [dms_verify.py:42].
There is no global timeout on a whole job other than the sbatch `--time`.

Test verdict (one test) [verify_fast.py:43-83]:
1. `compile(code,"p.py","exec")` raises -> `r` for every test of the suite [verify_fast.py:45-47];
2. else, per test: child killed at wall-clock $t_\ell$ -> `t`; child exit status $\ne0$ (uncaught exception, `sys.exit` with a non-zero code, `RLIMIT_CPU`, `RLIMIT_AS` failure, signal) -> `r` [verify_fast.py:34-41, 71-73]; `SystemExit` with code `None` or 0 counts as exit 0 [verify_fast.py:34-35];
3. else the output tokens are compared: $\text{verdict}=\mathtt p$ iff `out.read().split() == expected.split()` (whitespace-token equality; output read with `errors="replace"`), otherwise `w` [verify_fast.py:74-76].
`f` (`worker_failed`) is produced only by `sandbox_pool.py` when the worker dies or does not answer [sandbox_pool.py:47-49, 64-66]. There is no other class in the code. Every program runs every test (no short circuit); the verdict vector is stored as a string, one letter per test, in test order [verify_gate2.py:7, 38]. Output hash for controls/strengthening: blake2b with `digest_size=6` of the space-joined output tokens, or `text` mode = the joined tokens truncated to 200,000 characters [verify_fast.py:77-80].

Program-level classification (boolean definitions on the verdict string $v\in\{\mathtt{p,w,r,t,f}\}^{n}$):
- binder: $\mathrm{set}(v)=\{\mathtt p\}$ [gate3.py:44; gate4/dms_analyse.py:29; gate5/gate5_analyse.py:21];
- non-binder in the sense of the lock: $v$ contains a letter other than `p` [recipe.json:73]; "failing" in `gate3.py:46`;
- partial binder: not a binder and `"p" in v` [gate3.py:55-56; gate4/scan_analyse.py:46-52; gate5/gate5_analyse.py:21 (`some`)];
- strict non-binder (passes no test): `"p" not in v` [gate4/dms_alt_split.py:17; gate4/scan_analyse.py:46 `nop`];
- failure type of a failing program: the most frequent non-`p` letter, ties to the letter seen first in the string (`Counter.most_common`) [gate3.py:37-39].
Failing test runs are `w` wrong answer, `r` runtime error (including syntax error and resource kills), `t` timeout; counts by lineage in `source_data/P1/fig2d_failing_runs_by_letter.csv`. In `lock/metric_definitions.md:11` "wrong-answer failure" for the matched level-3 test is a failing program whose letters are only `p` and `w`, no `r`, no `t`.

### 1.3 Test strengthening (gate 1, step 6)

Applied to certified problems only (`r["certified"]`) [scripts/gate1/strengthen.py:70-71]; run on the main set (`strengthen.sbatch`) and on the 549 recovered problems (`recover.sbatch:19`).
- Candidate inputs (`candidates`, `strengthen.py:22-60`): pool = the problem's own test inputs of length in $(0,20000]$; `CAND = 60` candidates are targeted with at most $3\cdot60$ draws; each draw picks a random input text with at least 2 integer tokens (`INT = (?<![\d.])-?\d{1,18}(?![\d.])` [strengthen.py:20]) and applies one of three operators chosen uniformly: (0) one integer token other than the first moved by a step drawn from $\{-3,-2,-1,1,2,3\}$; (1) two integers within one line swapped; (2) one integer token other than the first set to the largest integer (excluding the first token) of that input. Candidates already in the suite or already drawn are skipped. Seed: blake2b-4 of `uid+"strengthen"` [strengthen.py:76].
- Expected output: each candidate is run by every reference that passes the original suite (`good[uid]`, at most 5) with `hashes="text"` [strengthen.py:75-79]. It becomes a new test iff every such reference exits normally within the time limit (verdict `pass` or `wrong_answer` against the empty expected string), all give the same output text, and the output is non-empty [strengthen.py:92]; the agreed text is the expected output [strengthen.py:93]. At most `NEW = 20` new tests per problem, first accepted in candidate order [strengthen.py:19, 94-95]. `src = "strengthened"` if at least 2 references agree, `strengthened_ref1` if only one reference passes the original suite [strengthen.py:93].
- Merge: `tests` = original tests then new tests, `n_tests_original`, `n_tests_new` [scripts/gate1/strengthen_report.py:25-29].
- Gain measure: the mutants of the first passing reference that passed the original suite (same mutants as `controls.py`) are rerun on the new tests only; one that fails a new test no longer survives [strengthen.py:97-113].
Results [results/gate1/strengthen_report.md]: 6,961 certified; 5,817 (0.836) received at least one new test; 113,409 new tests of which 9,469 rest on a single reference; 5,478 problems reached the cap of 20; mutants passing every test: 3,884 of 27,430 (0.142) before, 3,745 (0.137) after (by number of original tests: 3-5: 0.155 -> 0.138; 6-11: 0.104 -> 0.094; 12-23: 0.092 -> 0.084; 24-40: 0.142 -> 0.138). The mutant rate is an upper bound on the false-pass rate because equivalent mutants are counted [gate1_report.md:90]. Limit stated in the repository: new inputs are integer perturbations and are not guaranteed to stay within the stated constraints [gate1_report.md:93].

### 1.4 Verifier-error adjudication and the seven strata (gate 4, audit A1)

Fresh inputs ("fresh input"): `candidates(tests, Random(blake2b-4(pid + "adj")))[:20]` where `tests` are all tests of the final suite (original plus strengthened) and `candidates` is the function of §1.3 [scripts/gate4/verifier_error_strata.py:56; scripts/gate4/scan_analyse.py:85]. They are inputs not in the suite, with expected output `""`. Both programs are run on them in the sandbox in `text` mode [verifier_error_strata.py:58-59].
Decision for one variant $x$ of parent $\pi$ that was declared `break` by its operator and passes every test [verifier_error_strata.py:45-48, 68-72]:
- no job exists (the candidate list is empty, which happens when no test input of at most 20,000 characters has two integers, `strengthen.py:24-33`) -> "no fresh input" [verifier_error_strata.py:68];
- the usable inputs are those on which the parent's verdict is `pass` or `wrong_answer`, i.e. the parent exits normally within the limit (against the empty expected string `pass` means empty output); none usable -> "no usable fresh input" [verifier_error_strata.py:70-71];
- otherwise $x$ is not equivalent (a suite error) iff on some usable input $i$: the variant's verdict is `runtime_error` or `timeout`, or its output text differs from the parent's: $\exists i\in U:\ v^x_i\in\{\mathtt r,\mathtt t\}\ \lor\ h^x_i\ne h^\pi_i$ [verifier_error_strata.py:72]; else equivalent on fresh inputs.
Equivalence is therefore tested on at most 20 integer-perturbed inputs; a variant is "equivalent" only in that sense. The report merges "no fresh input" and "no usable fresh input" into `no_fresh_input = sampled - adjudicated` [verifier_error_strata.py:77].
Estimates per stratum $s$ (the seven test-source strata of §1.1) [verifier_error_strata.py:73-78]:
$$\hat e_s=\underbrace{\frac{\#\{x\in s\ \text{passing every test}\}}{\#\{x\in s\ \text{declared break}\}}}_{\text{share pass}}\times\underbrace{\frac{n_{\rm ne}}{n_{\rm ne}+n_{\rm eq}}}_{\text{error among adjudicated}},$$
with the Wilson 95% interval ($z=1.96$) on the second factor [verifier_error_strata.py:22-25]. Sample: passing declared-break variants shuffled with `random.Random(0)` (one stream over all strata in dict order) and the first `N = 6000` per stratum kept [verifier_error_strata.py:15, 49-51]. Declared-break variants are those of the gate 4 scan (operators `const_inc`, `const_dec`, `cmp_flip`, `arith_swap`, `bool_swap`, `delete_line`; `rename_local` is declared `preserve`) [scripts/gate4/scan_propose.py:40-83].
The earlier overall adjudication (20,000 sampled variants, all strata, `random.Random(0).shuffle`) is `scan_analyse.py:75-100`: equivalent 14,777, not equivalent 1,772, no fresh input 3,411, no usable fresh input 40 [results/gate4/summary.json]; per-variant records were not kept.
Audit re-run with every pair recorded: `scripts/audit/build_bundle_A1_adjud_gate4.py` (same seed, same N; pairs in A1 bundle v3 `adjudication/adjudication_pairs_gate4.jsonl`, 23,277 lines) and `scripts/audit/build_bundle_A1_adjud.py` (gate 5, same reservoir seed; `adjudication_pairs.jsonl`, 25,916 pairs) [audit/A1/BUNDLE_MANIFEST.md:57; audit/A1/CLOSURE_NOTES.md:45].

Audited result, A1 bundle v3 `adjudication/verifier_error_strata.json` (CONFIRMED, read from the file):

| stratum (test source) | declared-break variants | pass every test | share | sampled | adjudicated | not equivalent | no fresh input | error among adjudicated (95%) | estimated suite error |
|---|---|---|---|---|---|---|---|---|---|
| generated | 126,254 | 14,037 | 0.111 | 6,000 | 3,658 | **425** | 2,342 | 0.116 (0.106-0.127) | 0.0129 |
| generated+strengthened | 244,144 | 22,538 | 0.092 | 6,000 | 5,995 | 482 | 5 | 0.080 (0.074-0.088) | 0.0074 |
| public | 2,846 | 658 | 0.231 | 658 | 538 | 164 | 120 | 0.305 (0.267-0.345) | 0.0705 |
| public+private | 15,093 | 1,558 | 0.103 | 1,558 | 260 | 39 | 1,298 | 0.150 (0.112-0.198) | 0.0155 |
| public+private+strengthened | 43,644 | 3,871 | 0.089 | 3,871 | 3,868 | 307 | 3 | 0.079 (0.071-0.088) | 0.0070 |
| unlabelled | 49,543 | 6,879 | 0.139 | 6,000 | 2,898 | 812 | 3,102 | 0.280 (0.264-0.297) | 0.0389 |
| unlabelled+strengthened | 128,126 | 11,926 | 0.093 | 6,000 | 5,993 | 601 | 7 | 0.100 (0.093-0.108) | 0.0093 |

Note on `sampled`: it is $\min(N=6000,\text{pass every test})$ per stratum and equals `adjudicated + no_fresh_input` in every row (3,658+2,342; 5,995+5; 538+120; 260+1,298; 3,868+3; 2,898+3,102; 5,993+7), all values read from the file. DISCREPANCY on the original raw run: `results/gate4/verifier_error_strata.json/.md` (the run of 24 November) has `not_equivalent = 422` (0.115, 0.105-0.126, estimated 0.0128) in the `generated` stratum and is identical to the audited file in the other six strata; the audited re-run in the A1 container gives 425 because a few verdicts near the time limit fall differently [audit/A1/BUNDLE_MANIFEST.md:57; docs/tables/st1_verifier_error.md:20]. Use 425 (audited).
The overall figure quoted in the package report: 16,549 checkable variants of the 20,000, 0.107 suite errors; of 609,650 declared-break variants 61,467 (0.101) pass every test, so about 1.1% [docs/packages/P1_binding_table/gates234_report.md:27].
Gate 5 adjudication of passing variants of arm A by edit-distance level (same procedure, up to 3,000 draws per level by reservoir sampling, `random.Random(0)`, 20 fresh inputs, control = parent against itself with `NC = 2,000` parents) [scripts/gate5/gate5_adjudicate.py:16-18, 31-53, 77, 94-100]: share not equivalent 0.045 (2 edits), 0.061, 0.075, 0.109, 0.133 (0.134 in the audit re-run), 0.173, 0.198, 0.258 (24 edits), 0.152 (whole interface), 0.172 (arm D), control 0.000 [results/gate5/adjudication.md; docs/packages/P1_binding_table/gate5_report.md:43-55]. Stage 3 adjudicated afterwards: 713/2,745 at 24 edits, 400/2,527 whole interface, control 1/419 [gate5_report.md:57].

### 1.5 Data splits: v2 (ranker packages) and v3 (decoder package)

**Problem embedding for the split (gate 6).** Encoder `Qwen/Qwen2.5-Coder-7B` (frozen, `AutoModel`, bf16, sdpa), hidden states `hidden_states[14]` (layer 14 of 28), mean over the tokens of the problem text without the first token, text tokenised with truncation to `MAXTOK = 1024` tokens (no prompt, no chat template, batches of 16 sorted by length) [scripts/gate6/gate6_embed_split.py:19, 33-50]. With mask $m_t$, $m_0=0$:
$$e_i=\frac{\sum_t m_t h^{(14)}_{i,t}}{\max(\sum_t m_t,1)}\in\mathbb R^{3584},\qquad \tilde e_{i,d}=\frac{e_{i,d}-\mu_d}{\sigma_d+10^{-6}},\qquad \hat e_i=\frac{\tilde e_i}{\lVert\tilde e_i\rVert+10^{-9}},$$
with $\mu_d,\sigma_d$ over all 11,065 problems (population standard deviation) [gate6_embed_split.py:48, 52-53]; $\cos(i,j)=\hat e_i\cdot\hat e_j$; the diagonal is set to $-1$. Embeddings are saved as float16 `(11065, 3584)` [gate6_embed_split.py:54]; clustering and thresholds use the float32 matrix. The encoder of the heads in the lock is layer 18 (`lock/recipe.json:11`); the split used layer 14, locked on 25 November before the layer re-test of the training step [gate6_report.md:46]. This is not a contradiction but must be stated: the split encoder and the head-input encoder differ in layer.
**Lexical link.** Word set: `re.findall(r"\w+", s.lower())`; 3-grams hashed with `zlib.crc32` into $2^{18}$ buckets; exact Jaccard up to hash collisions, computed from a dense 0/1 matrix on the GPU, stored float16 [gate6_embed_split.py:61-77]. Link rule: $\cos(i,j)\ge\tau$ **or** $J_{3}(i,j)\ge 0.3$ [gate6_embed_split.py:21, 78, 87-88].
**Clusters.** Connected components of the link graph by union-find over all linked pairs [gate6_embed_split.py:81-93]. $\tau$ is swept over $\{0.95,0.90,0.85,0.80,0.75,0.70,0.65,0.60\}$ and the locked value is the smallest $\tau$ whose largest cluster holds at most 5% of the problems (`MAXSHARE = 0.05`) [gate6_embed_split.py:20-21, 96-103]. Sweep (largest cluster, share): 0.95: 6; 0.90: 6; 0.85: 24; 0.80: 36; 0.75: 63 (0.0057); **0.70: 310 (0.028), 8,602 clusters**; 0.65: 1,868 (0.169); 0.60: 3,810 (0.344) [results/gate6/lock.json; gate6_report.md:19]. Locked $\tau=0.70$, Jaccard 0.3 (CONFIRMED) [lock/recipe.json:41; recipe.json "word_3gram_jaccard_link": 0.3].
**Assignment of whole clusters.** Clusters sorted by their smallest member index (position in `problems_gate1_all.jsonl`), shuffled with `random.Random(20261125)`, then added in that order if $|\text{held}|+|c|\le 1.02\cdot 0.2N$, stopping when $|\text{held}|\ge0.2N$ ($0.2N=2{,}213$) [gate6_embed_split.py:21, 107-113]. v1 result: 2,213 held out in 1,616 clusters, 8,852 training [gate6_report.md:14]. Split file = `{uid: {"cluster": id, "role": "heldout"|"train"}}` serialised with `json.dumps(sort_keys=True)`; sha256 of v1 `66dd18b7a9a92258bd657fc114a6537a5fbed2ec03b16c9052ab6242a5702048` [gate6_embed_split.py:117-121] (I re-hashed A1 bundle `split/split_v1.json`: identical).
**Leakage measured directly (not used to build the split).** For each held-out problem the largest cosine to any training problem; fractions reported at thresholds 0.60-0.95 [gate6_embed_split.py:125-128]: TLM encoder 0.0000 at $\ge0.70$ (zero by construction), 0.1948 at 0.65, 0.4266 at 0.60 (v1); Jaccard 0.0000 at 0.3, 0.5, 0.7. Independent check: `BAAI/bge-base-en-v1.5`, fp16, CLS token of `last_hidden_state`, L2-normalised, `max_length = 512`, batches of 64 [scripts/gate6/gate6b_independent_leakage.py:11, 18-24]; fraction of held-out problems with a training neighbour at cosine $\ge t$: 0.95: 0.0005; 0.92: 0.0050 (11 problems); 0.90: 0.0194 (43); 0.88: 0.0696; 0.86: 0.1695; 0.85: 0.2463 (v1) [gate6_report.md:31]. The 2,000,000 random pair calibration (random median 0.618, 99th percentile 0.758) and the Spearman correlation 0.373 are in `gate6b:34-44, 52`; `gate6c_sample_pairs.py` writes 16 pairs with bge cosine $\ge0.88$ and TLM cosine $<0.65$, word Jaccard $<0.35$ for human reading [gate6c:27-34]. Rule: keep a claim only where the leakage fraction is below 10% [gate6_embed_split.py:156, 161; docs/SPECIFICATION.md:rule 2].
**Split v2 (functional leakage removed).** Gate 7 ran every parent against the tests of its 20 nearest and 20 random other problems [scripts/gate7/gate7_run.py:1-3]. A pair (program of problem $a$, problem $b\ne a$) with verdict $\mathrm{set}(v)=\{\mathtt p\}$ is a passing cross-problem pair; there are 2,089 ordered pairs [scripts/gate6/gate6d_split_v2.py:22-27; results/gate6/split_v2/report_v2.md]. 51 of them crossed the v1 split (25 held-out problems). Rule: any held-out problem in a crossing pair moves to training **with its whole cluster**; repeat until no pair crosses [gate6d_split_v2.py:35-49]. Result: 352 problems in 21 clusters moved (one cluster of 310), rounds 51 then 0 crossing pairs, held out 1,861 (0.1682) of 11,065, 9,204 training; clusters, $\tau$, seed and embeddings are those of v1 so TLM-encoder and word-Jaccard leakage remain zero by construction [gate6d_split_v2.py:1-6; report_v2.md]. sha256 of `split_v2.json` `2f15ecc7409e39d2fbf80a0f0c5380fadaaefbe3eb5799ad0b9ada0c91acee96` (CONFIRMED: re-hashed A1 bundle `split/split_v2.json`; also `lock/recipe.json:39`). bge leakage v2: 0.0161 at 0.90, 0.0054 at 0.92, 0.0602 at 0.88.
Counts in v2 (recomputed from A1 bundle `tables/problems.csv`, `n_passing_programs`): held-out 1,861, of which 1,150 have at least one binder (CONFIRMED) and 711 none; training 9,204, of which 5,878 have at least one binder.
**Withholding of 10% of programs and trainable problems (ranker packages).** A program with key `uid|lineage|draw` is withheld from training iff $H_4(\texttt{"holdprog|"}+\text{key}) \bmod 10 = 0$, with $H_4$ = integer value of blake2b `digest_size=4` [scripts/gate9/gate9_heads.py:24, 79; scripts/gate15/gate15_subsets.py:26]. Withheld programs (passing and failing, of training problems) are the in-distribution evaluation set; held-out problems are the out-of-distribution set [gate9_heads.py:337-339; lock/metric_definitions.md:33]. Trainable problems = training problems of v2 with at least one binder outside the withheld 10% [gate15_subsets.py:5, 26-30]. CONFIRMED by recomputation from the bundle: 5,878 training problems with a binder; 5,808 with a binder outside the withheld 10% (70 lose every binder); 14,720 withheld binders. `docs/packages/P4_scaling/P4_PACKAGE.md:124` gives the same explanation.
**Seed-independence rule.** The split seed (`SEED = 20261125`) is a constant of `gate6_embed_split.py:21` and is used only to order the clusters; the training seeds 0, 1, 2 are used for initialisation and batching only (`gate9_heads.py:113`) and "the seed never changes the split" [lock/metric_definitions.md:35 (decision 7); docs/SPECIFICATION.md rule 1]. The training scripts load `split_v2.json` from disk (`gate9_heads.py:29`); `gate6d_split_v2.py:18` asserts that `split.json` matches its recorded hash. NOT FOUND IN CODE: an explicit assertion "training problems intersect evaluation problems is empty" in `gate9_heads.py`; disjointness there follows from the role masks `trm` (train and not withheld) and `ood_mask` (held-out) [gate9_heads.py:337-339]. The only explicit disjointness assertions are `gate30_split.py:28` (E subset of v2 held-out; no cluster of E in training) and the split-hash assert in `gate6d`.
**Batches.** 128 problems from 128 different clusters per batch [lock/recipe.json:21; metric_definitions.md:31]. Hidden-positive mask: the 2,089 gate-7 pairs in both directions [gate9_heads.py:39-45].

**Split v3 and the evaluation set E (decoder package P8).** Why v2 and v3 differ: v2 is the split of the ranker packages P2 to P7 (5,808 trainable problems, the ranker scaling of Figure 5, gates 15 to 18); v3 is built in P8 from v2 to give the decoder a frozen, stratified evaluation set E and all remaining problems as training data; its training role holds 10,605 problems including held-out clusters of v2 outside E, so the decoder arms train on 6,222 problems that have binders and are not in validation clusters. The two numbers must never be interchanged [docs/03_EXTERNAL_REFS_AND_GUARDRAILS.md:27-30 (guardrail G4); docs/packages/P8_recursive_sdml/DEFINITIONS_P8.md:11; docs/packages/P8_recursive_sdml/gate30_report.md:5]. P7's decoder (gate 29) still read v2 [scripts/gate29/gate29_prep.py:11].
Algorithm [scripts/gate30/gate30_split.py:4-6, 14-31]:
- stratum by the number $k$ of binders among a problem's 112 programs: $\text{stratum}=\mathrm{easy}$ if $k>40$; medium if $14\le k\le40$; hard if $1\le k\le13$; unsolved if $k=0$ [gate30_split.py:14] ($k$ counts verdict strings with $\mathrm{set}(v)=\{\mathtt p\}$, `gate30_split.py:13`; the 112 programs are the table of §2, the open-LLM pool: 7 generators x 16 draws);
- candidate clusters = clusters of v2 whose role is `heldout`; processed in the order of $H_4(\texttt{"p8E|"}+\text{cluster})$ [gate30_split.py:16-18];
- a cluster is added to E iff for every stratum present in it, current count + cluster count $\le120$; the loop stops as soon as every one of the four strata has at least 100 problems [gate30_split.py:19-22];
- v3: role `eval` for every problem of E, role `train` for all other problems; assertion that every E problem is held out in v2 and that no cluster of E has a training problem [gate30_split.py:24-28].
Result (CONFIRMED, `results/gate30/summary.json`, `E.json`, `split_v3.json`; recomputed): 383 clusters, 460 problems = 100 easy, 120 medium, 120 hard, 120 unsolved; training 10,605 (1,371 easy, 2,030 medium, 3,287 hard, 3,917 unsolved); sha256 `split_v3.json` `505aa77accdf72b700be5ad89d354f4119d09b92bb4db7240a6f28f25dcd3737`, `E.json` `03282579b8b626a1ad98ebb656223e93f155930219782a142e0a9d43ddcf6cfb` (re-hashed: identical, `results/gate30/HASHES.txt`). The 100 in the easy stratum is the stopping rule (the loop ends when every stratum has at least 100), not a shortfall; 120 is the cap.
Population weights of the four strata: share of each stratum among the 1,861 held-out problems of split v2 (not E, not the full corpus): `share = {s: held.count(s)/len(held)}` with `assert len(held)==1861` [scripts/gate31/p8_fig9_numbers.py:15-16; also `p8_frontier_compare.py:11`, `p8_llm_compare.py:14`]. Recomputed from the bundle: easy 206/1,861 = 0.1107, medium 367/1,861 = 0.1972, hard 577/1,861 = 0.3100, unsolved 711/1,861 = 0.3821 (CONFIRMED; `results/gate31/scaling/fig9_numbers.json:2-6`). The equal weighting (0.25 each) is the primary measure of the scaling audit [p8_fig9_numbers.py:24].
Decoder training set (not 10,605): the passing programs of v3 training problems; validation = 5% of the training clusters by $H_4(\texttt{"p7val|"}+\text{cluster}) \bmod 20=0$; programs of at most 512 tokens (BPE 16,000) [scripts/gate31/p8_prep.py:3-4, 58-59, 71-73]. Nested subsets for scaling: clusters with $H_4(\texttt{"p8scale|"}+\text{cluster})<f\cdot2^{32}$, $f\in\{1/16,1/8,1/4,1/2,1\}$ [p8_prep.py:60-65]. `results/gate31/scaling/partB_training_counts.json`: 378, 1,163, 1,930, 3,387, 6,222 problems; 7,993, 33,010, 51,034, 85,999, 153,551 programs; 1.28, 4.23, 6.86, 11.88, 21.75 million tokens; 7,164 validation programs. Cross-check by recomputation from `split_v3.json`: 6,688 training problems have a binder, 6,385 of them lie outside the validation clusters (234 of 5,086 clusters), with 155,254 binders; the published 6,222 / 153,551 is after the 512-token filter (`p8_prep.py:72`), which I could not re-run (programs are on the cluster file system): treat 6,222 as taken from the counts file, consistent with the 6,385 upper bound.

### 1.6 Verified numbers, §1

| Quantity | Value | Status | Pointer |
|---|---|---|---|
| Downloaded rows | 50,053 (APPS 10,000; CodeContests 13,610; TACO 26,443) | CONFIRMED | `results/gate1/inclusion_tally.md:3-6`; `data_manifest.json` |
| After inclusion rules | 25,130 | CONFIRMED | `inclusion_tally.md:6` |
| After deduplication | 12,208 (12,922 removed) | CONFIRMED | `dedup_summary.json` |
| After controls | 10,516 = 6,961 certified + 3,555 no reference | CONFIRMED | `controls_report.md`, `gate1_report.md:43-49` |
| Recovered and certified | 549 (530 + 17 + 2); total 11,065 | CONFIRMED | `recover_report.md`; `problems.csv` (549 rows recovered=True) |
| Certified for generation | 7,510 | CONFIRMED | `problems.csv`: certified True 7,510 |
| New tests | 113,409 + 8,739 = 122,148 | CONFIRMED | `strengthen_report.md`; recomputed from `problems_gate1_all.jsonl` |
| Sandbox python version | 3.12.12 (docs) | NOT FOUND IN CODE (docs only) | `DEFINITIONS_LEVEL2A.md:37` |
| Sandbox CPU/RAM limits | per-test RLIMIT_AS 2 GiB, CPU $\lfloor t_\ell\rfloor+1$ s, NPROC 64, FSIZE $10^7$ B; no node-level cap | CONFIRMED | `verify_fast.py:19-23` |
| Locked tau, Jaccard link | 0.70, 0.3 | CONFIRMED | `recipe.json:41`; `gate6_embed_split.py:21` |
| Split encoder | Qwen2.5-Coder-7B layer 14, mean without first token, 1,024 tokens; independent check bge-base-en-v1.5 CLS 512 tokens | CONFIRMED | `gate6_embed_split.py:19`; `gate6b:11` |
| Held out v1 / v2 | 2,213 (1,616 clusters) / 1,861 | CONFIRMED | `gate6_report.md:14, 63` |
| v2 held-out with a binder | 1,150 | CONFIRMED | `problems.csv` recompute |
| v2 sha256 | `2f15ecc7...ee96` | CONFIRMED | re-hashed |
| Trainable v2 problems | 5,808 (5,878 before the withheld 10%) | CONFIRMED | recompute from `programs.csv.gz` |
| v3 training problems for the decoder | 6,222 | CONFIRMED in counts file; derivation partly re-computed | `partB_training_counts.json` |
| E | 460 = 100/120/120/120, 383 clusters | CONFIRMED | `summary.json`; `E.json` |
| Stratum cut points | easy >40, medium 14-40, hard 1-13, unsolved 0 binders of 112 | CONFIRMED | `gate30_split.py:14` |
| Population weights | 0.1107, 0.1972, 0.3100, 0.3821 (shares among the 1,861 held-out of v2) | CONFIRMED | `p8_fig9_numbers.py:16`; recompute |
| Verifier error, generated stratum | 425 not equivalent (audited); 422 raw gate 4 | CONFIRMED / DISCREPANCY (both recorded) | A1 bundle `verifier_error_strata.json` |
| Qwen2.5-Coder statement truncation | gate 6: 1,024 tokens; generation: 1,500 tokens | CONFIRMED (two different truncations) | `gate6_embed_split.py:19`; `gen_worker.py:14` |

---

## §2 Candidate repertoire and clonotype clustering (gates 2 and 3)

### 2.1 Generators, prompts, sampling

Table `scripts/gate2/lineages.json` (lineage key -> HF model id, kind, problems per batch `ppb`, `rate` = samples per GPU-hour used only to size tasks and estimate time):

| lineage | HF model id | kind | ppb | rate |
|---|---|---|---|---|
| qwen15b | `Qwen/Qwen2.5-Coder-1.5B` | base | 16 | 6104 |
| qwen7b | `Qwen/Qwen2.5-Coder-7B` | base | 8 | 2833 |
| qwen32b | `Qwen/Qwen2.5-Coder-32B` | base | 2 | 724 |
| deepseek67b | `deepseek-ai/deepseek-coder-6.7b-instruct` | chat | 4 | 2992 |
| granite8b | `ibm-granite/granite-8b-code-instruct-4k` | chat | 4 | 2253 |
| phi4 | `microsoft/phi-4` | chat | 4 | 1918 |
| yicoder9b | `01-ai/Yi-Coder-9B-Chat` | chat | 4 | 2145 |

CONFIRMED: seven lineages as expected, model ids as listed. The three Qwen2.5-Coder models are base models, the other four are chat/instruct models. The "Qwen-7B (1-body)" scorer of the paper is the same `Qwen/Qwen2.5-Coder-7B` used as a likelihood scorer in later gates and is not part of this table.
- Precision and engine: `AutoModelForCausalLM.from_pretrained(model, dtype=torch.bfloat16, attn_implementation="sdpa").to("cuda").eval()`, one model per GPU, left-padded batches [scripts/gate2/gen_worker.py:45-49]; generation with `model.generate(...)` of Hugging Face `transformers` under `torch.inference_mode()` [gen_worker.py:75-76]. DISCREPANCY with the expectation "vLLM?": no vLLM anywhere in the repository (searched `vllm`, case-insensitive, scripts and docs); the engine is HF `transformers` `generate`. Version of `transformers`: NOT FOUND IN CODE (the uenv is `pytorch/v2.9.1:v2`, `gen_node.sbatch:11`; the `dtype=` keyword implies a recent release).
- Sampling: `do_sample=True, temperature=t["temperature"], top_p=0.95, max_new_tokens=1024` [gen_worker.py:14, 76]. `TOP_P, MAX_NEW, MAX_STMT = 0.95, 1024, 1500` [gen_worker.py:14]. Temperatures 0.6 and 1.0 (`make_tasks.py:21`). `top_k` and `repetition_penalty` are not passed: they take the values of the model's `generation_config` and the `transformers` default (NOT FOUND IN CODE; the effective values were not logged).
- Problem text truncated to the first `MAX_STMT = 1500` tokens of the lineage's own tokenizer (record field `statement_cut`) [gen_worker.py:64-68].
- Prompt, base models (exact text, `\n` literal newlines) [gen_worker.py:56]:
```
# Problem
{problem text, stripped}

# Solution in Python 3 (reads standard input, writes standard output)
```python
```
(the generation prompt ends after the line "```python" and a newline). The completion is cut at the first "```" and kept as the program [gen_worker.py:62].
- Prompt, chat models: one user message `{problem text}\n\nWrite a Python 3 program that reads from standard input and writes to standard output. Reply with the code in a single ```python block.`, rendered with `tok.apply_chat_template([{"role":"user","content":msg}], tokenize=False, add_generation_prompt=True)`; no system message is supplied by the code, so the default template of each tokenizer applies [gen_worker.py:53-55]. Program = first fenced block: `re.search(r"```(?:python|py)?\n(.*?)(?:```|$)", text, re.S)`, else the whole reply [gen_worker.py:58-61].
- Stop: base models: `stop_strings=["```"]` with `tokenizer=tok` passed to `generate`, plus the model's EOS and the 1,024-token cap; chat models: EOS and the cap only [gen_worker.py:94]. `hit_budget = new_tokens >= 1024` is recorded [gen_worker.py:105]; 43,400 of 1,239,280 programs hit the budget (computed from A1 bundle `programs.csv.gz`).
- Seeds: one seed per task, $\text{seed}=\text{int}(\text{blake2b}_4(\text{task id}))$, `torch.manual_seed(seed)` before the task [gen_worker.py:92-93]. There is no per-draw seed; batches are re-split on out-of-memory (`run_chunk` recursion, `gen_worker.py:78-84`), so bitwise reproducibility is not claimed.
- Tasks: one task = lineage x temperature x slice of the problems in file order; `shard = max(16, min(400, int(rate/8)))`; 8 draws per problem and task; tasks ordered with the slowest lineage first [scripts/gate2/make_tasks.py:20-23]. 684 tasks (qwen32b 246, phi4 94, yicoder9b 84, granite8b 80, qwen7b 64, deepseek67b 60, qwen15b 56; recomputed from `rate`) and "684 of 684 tasks, no failed task" [gates234_report.md:9]. A worker claims a task by creating the directory `claims/<task id>` atomically; stops claiming when the estimated task time exceeds the deadline; `requeue.py` releases claims without a done record; `check_complete.py` asserts every task has $(\text{end}-\text{start})\cdot k$ records [gen_worker.py:24-37, 115-120; requeue.py; check_complete.py:11].
- Draw index: `draw = temp_index*8 + j%8`, so draws 0-7 are at temperature 0.6 and 8-15 at 1.0 [gen_worker.py:104]. Program key `uid|lineage|draw`.
- Totals (CONFIRMED by recomputation from A1 bundle `tables/programs.csv.gz`): $11{,}065\times7\times16=1{,}239{,}280$ programs; 177,040 per lineage; 88,520 per lineage and temperature; 385,742,899 new tokens (mean 311.26 per program). Per-lineage mean new tokens: deepseek67b 400.0, granite8b 218.1, phi4 406.6, qwen15b 250.4, qwen32b 260.5, qwen7b 254.5, yicoder9b 388.7.
- Verification of the table: every program on its full suite, no short circuit; node $k$ of $K=16$ takes the problems whose blake2b-4 of the uid modulo $K$ equals $k$; programs in groups of 8 [scripts/gate2/verify_gate2.py:15, 30-38; verify_node.sbatch:15]. Output `verdicts_NN.jsonl` lines `{uid, lineage, draw, v}`.
- Resources: generation `--gpus-per-node=4 --cpus-per-task=64 --time=12:00:00`, four workers (one per GPU) per node [gen_node.sbatch:5-9, 20]; reported 618.8 billed GPU-hours, about 6.5 h wall-clock on 24 nodes; verification 39.5 billed GPU-hours on 16 nodes [gates234_report.md:9-10].
- Pass rates by lineage and temperature (0.6 / 1.0): Phi-4 0.337 / 0.321; Qwen 32B 0.168 / 0.123; Yi-Coder 0.167 / 0.158; Qwen 7B 0.112 / 0.071; DeepSeek 0.109 / 0.103; Granite 0.109 / 0.085; Qwen 1.5B 0.055 / 0.032 [results/gate3/report.md:20-33].

### 2.2 Clonotypes and counter-selection pools

Three abstraction levels (`clonotype_levels.py`), all with 3-gram shingles and Jaccard thresholds $\{0.5,0.7,0.8\}$ [gate3.py:14; clonotype_levels.py:13]:
- token level (gate 3): tokens `re.findall(r"[A-Za-z_]\w*|\d+|\S", code)` [gate3.py:18] (identifiers, digit runs, any single non-space character; comments and strings are tokenised by the same regex, no normalisation);
- normalised identifiers: every identifier that is not a Python keyword or a name in `dir(builtins)` replaced by the single symbol `N` [clonotype_levels.py:15-18];
- abstract syntax tree: preorder node type sequence $[\mathrm{type}(n)\ \text{for}\ n\ \text{in}\ \texttt{ast.walk}(\texttt{ast.parse}(code))]$ (note: `ast.walk` is breadth-first, not preorder as the docstring says) [clonotype_levels.py:21-25]; programs that do not parse fall back to the normalised-identifier level [clonotype_levels.py:31]. 39,035 of 1,239,280 programs did not parse (parsed with the Python of the analysis node) [results/gate3/clonotype_levels.md:3]. Also "exact structural clonotypes" = number of distinct AST type sequences [clonotype_levels.py:37].
Shingle set of a program: $S(p)=\{(t_i,t_{i+1},t_{i+2})\}$ over its token list; if fewer than 3 tokens, the set holds the single tuple of all tokens [gate3.py:17-19]. Jaccard
$$J(S_a,S_b)=\frac{|S_a\cap S_b|}{|S_a\cup S_b|},\quad J=1\ \text{if}\ |S_a\cup S_b|=0\ [\text{gate3.py:21-23}].$$
Algorithm: greedy leader clustering, not connected components. Programs of one problem are visited in the order in which they appear after concatenating the task output files in sorted file-name order (lineage name, temperature index, slice); each program joins the first existing leader $r$ with $J(S,S_r)\ge t$, otherwise becomes a new leader; the number of clonotypes is the number of leaders [gate3.py:25-35, 84-90]. Counts are made over all programs, binders only and failing programs only of a problem, at each threshold [gate3.py:48-50]. The same function counts clonotypes of selected programs in `gate15_subsets.py` and of variants in later gates.
Results (11,065 problems x 112 programs; mean per problem, 95% bootstrap interval over problems, 1,000 resamples) [results/gate3/report.md:8-14; clonotype_levels.md:9-18]:

| level | 0.50 all / binders | 0.70 all / binders | 0.80 all / binders |
|---|---|---|---|
| token | 94.75 / 9.26 | 105.26 / 12.23 | 107.73 / 13.19 |
| normalised identifiers | 71.23 / 5.05 | 96.21 / 8.94 | 102.40 / 10.74 |
| syntax tree | 82.72 / 5.97 | 98.04 / 8.86 | 101.82 / 10.01 |

(exact AST sequence: 101.82 all, 11.30 binders, 90.60 failing). Failing-program clonotypes at token 0.80: 94.64.
Parents (the 30,294 "reference binders" of §3): leaders of the clonotypes among binders at 0.80, sorted by clonotype size descending (stable, ties keep the leader found first), first `MAX_PARENTS = 5` per problem [gate3.py:15, 59-60, 67]. 7,028 problems have at least one parent (0.635 of 11,065), 30,294 parents, mean 20.77 binder clonotypes at 0.80 for problems with a parent [results/gate3/report.md:5, 4, 47-49]; `parents.jsonl` rows `{lineage, draw, code, clonotype_size, uid}` (A1 bundle `originals/gate3/parents.jsonl.gz` has 30,294 lines). Parent id `uid|lineage|draw`.
Counter-selection pools (gate 3): per problem, failing programs are typed by the dominant failure letter (`w`, `r`, `t`) and by whether they pass some tests (partial) [gate3.py:37-39, 51-58]; the pool composition stored per problem is `fail_types`, `n_partial`, `fail_pass_fraction_mean` $=\frac1{|F|}\sum_{p\in F}\frac{\#\{\mathtt p\ \text{in}\ v_p\}}{n_{\rm tests}}$ [gate3.py:58]. Totals: 1,066,661 failing programs: wrong answer 730,151 (0.685), runtime error 287,021 (0.269), timeout 49,489 (0.046); partial 530,594 (0.497); mean fraction of tests passed by a failing program between 0.123 (unlabelled) and 0.267 (public+private+strengthened) [results/gate3/report.md:34, 40-48]. NOT FOUND IN CODE: a separate pool file in gate 3 (only `problems.jsonl` and `parents.jsonl` are written, `gate3.py:101-107`); the pools of the retrieval experiments (512 programs of other problems, 5 repeats, 20 nearest problems, decoys never from the cluster of the query or of a hidden-positive problem) are defined in `lock/recipe.json:77-83`.
Problems with at least one binder and one failing program: 0.635 (0.626-0.644); every problem with a binder also has a failing program; 36.5% have no binder among 112 draws [results/gate3/report.md:5-6; gates234_report.md:21].

### 2.3 Verified numbers, §2

| Quantity | Value | Status | Pointer |
|---|---|---|---|
| Generators | 7 lineages (3 Qwen2.5-Coder base, DeepSeek-Coder-6.7B-Instruct, Granite-8B-Code-Instruct-4k, Phi-4, Yi-Coder-9B-Chat) | CONFIRMED | `lineages.json` |
| Draws | 16 per problem and lineage (8 at 0.6, 8 at 1.0), 112 per problem | CONFIRMED | `make_tasks.py:21-23`; bundle recompute |
| top_p, max_new_tokens | 0.95; 1,024 | CONFIRMED | `gen_worker.py:14, 76` |
| Total programs | 1,239,280 | CONFIRMED | bundle `programs.csv.gz` |
| Inference engine | HF `transformers` `generate`, bf16, sdpa | DISCREPANCY with "vLLM?" | `gen_worker.py:10, 48, 76` |
| `transformers` version, top_k, repetition_penalty | not in code | NOT FOUND IN CODE | repo search |
| Clonotype thresholds / shingle | 0.5, 0.7, 0.8 / token 3-grams | CONFIRMED | `gate3.py:14, 17` |
| Algorithm | greedy leader (first leader with $J\ge t$) | CONFIRMED | `gate3.py:25-35` |
| Parents | 30,294 for 7,028 problems, at most 5 | CONFIRMED | `gate3/report.md`; `parents.jsonl.gz` |
| Failing programs | 1,066,661; partial 530,594 (0.497) | CONFIRMED | `gate3/report.md:34` |

---

## §3 Deep mutational scanning and combinatorial library (gates 4, 4b, 5)

### 3.1 Reference binders and the single-token scan

Reference binders = the 30,294 parents of §2.2 (binder programs of the generators: leaders of binder clonotypes at 0.80, at most 5 per problem) [gate3.py:59-60; results/gate3/report.md:49]. They are not human reference solutions.
Two scans were run on them:
- Gate 4 (part one, a sampled scan): 12 positions per parent (one per equal slice of the eligible tokens, random with seed blake2b-4 of the parent id), the 10 most likely compilable alternatives per position, up to 40 typed variants, at most 160 variants per parent; 3,698,849 variants [scripts/gate4/scan_propose.py:16, 100-126; gates234_report.md:12]. It carries the typed operators and the adjudication of §1.4.
- Gate 4b (the full scan = the "DMS" of the paper): every position, 20 alternatives.
Gate 4b proposal [scripts/gate4/dms_propose.py:14-126]:
- model: frozen `Qwen/Qwen2.5-Coder-7B` (`AutoModelForCausalLM`, bf16, sdpa), one forward pass per parent over `prefix + program` where the prefix is the generation prompt of the base models, `"# Problem\n"+problem(stripped, first 1,500 tokens)+"\n\n# Solution in Python 3 (reads standard input, writes standard output)\n```python\n"` [dms_propose.py:22-25, 91-97]; `max_length=4096`, parents with 4,096 or more tokens are skipped (written as `skipped: too long`), none were lost (30,294 parents verified) [dms_propose.py:92-94];
- position = a token of the Qwen tokenizer inside the program (offset start $\ge$ prefix length, token index $>0$, text not whitespace); not a Python token [dms_propose.py:99-106]. 4,969,097 positions, mean 164.0 per parent [results/gate4b/report.md:3];
- alternatives at position $i$: top `TOP = 80` token ids by logit of the distribution at position $i-1$ (`torch.topk(logits[i-1], 80)`, logits float32), in decreasing order; skip the original token id, skip an alternative whose text is whitespace or equals the original text stripped; replacement text `lead + alt.lstrip()` where `lead` is the leading whitespace of the original token; keep it iff the whole program with this single replacement passes `compile(code,"v.py","exec")` (syntactic compilability only, no execution); stop at `LM_PER_POS = 20` kept alternatives [dms_propose.py:107-120]. A position can therefore have fewer than 20 alternatives (and none);
- typed operators: up to 40 variants, 6 sites per operator kind drawn after shuffling, kept if the edited program compiles, at most `TYPED_MAX = 40` [dms_propose.py:38-81, 121]; they are verified but not counted in the position classes [dms_analyse.py:37-38].
Verification [scripts/gate4/dms_verify.py:35-58]: each position is one group (its alternatives against the full suite of the problem, original plus strengthened tests, `time_limit` of the problem), typed variants in groups of 20; the verdict letters are stored per alternative; node $k$ of 64 takes the parents with $H_4(\text{pid}) \bmod K = k$ (the sbatch default `KNODES=48` was overridden: 64 verdict files, `results/gate4b/alt_split.json`). 206.1 node-hours on 64 nodes, 824.5 billed GPU-hours for verification, 10.3 for proposals [results/gate4b/gate4b_note.md].
Alternative-level classes [scripts/gate4/dms_alt_split.py:17; results/gate4b/alt_split.json]: 78,184,337 alternatives; binder (passes every test) 19,495,236 (0.2494); partial binder 16,931,504 (0.2166); non-binder (passes none) 41,757,597 (0.5341).
Site (position) classes. Let a position have $n$ alternatives with verdict strings $v_1,\dots,v_n$ and let $m=\#\{j:\mathrm{set}(v_j)=\{\mathtt p\}\}$ (alternatives that pass every test alone) [dms_analyse.py:27-31]:
- not classified if $n<5$ (797,659 positions) [dms_analyse.py:27-28];
- essential: $m=0$; split by the verdict pattern of its alternatives [dms_analyse.py:30, 32-33]:
  - essential, every alternative fails every test ("every test fails", the "dead" position): $\forall j:\ \mathtt p\notin v_j$ (1,369,490; 0.555 of essential);
  - essential, none passes all tests but at least one passes at least one: $m=0\ \land\ \exists j:\ \mathtt p\in v_j$ ("some tests pass", 1,096,000; 0.445);
- neutral: $m=n$ (every alternative passes every test) (820,874; 0.197);
- mutable interface ("interface" in the code): $0<m<n$ (885,074; 0.212).
Classified 4,171,438; essential 2,465,490 (0.591) [results/gate4b/report.md:3-12]. Interface positions per parent: mean 29.22, median 23, 90th percentile 56, maximum 310; 99.4% of parents have at least 3, 96.6% at least 6, 88.4% at least 10; mean share of alternatives at an interface position that pass every test 0.266. The classes describe what the suite can see: code that no test runs is neutral [docs/SPECIFICATION.md Gate 4 part two]. The gate 4 part one tolerance map (tolerant if at least half pass, intolerant if none, mixed otherwise, at least 5 alternatives) is a different, sampled map: 297,109 classified positions, intolerant 0.632 [scripts/gate4/scan_analyse.py:56-63; results/gate4/summary.json].
By test source (essential / neutral / interface): generated 0.610 / 0.164 / 0.227; generated+strengthened 0.598 / 0.195 / 0.207; public 0.506 / 0.234 / 0.260; public+private 0.557 / 0.239 / 0.204; public+private+strengthened 0.544 / 0.263 / 0.193; unlabelled 0.571 / 0.204 / 0.225; unlabelled+strengthened 0.589 / 0.202 / 0.209 [results/gate4b/report.md:19-27].
Interface map written as `interface.jsonl` (per parent: indices of essential, neutral, interface, other positions in the order of the proposal file) [dms_analyse.py:24-39].

### 3.2 Combinatorial library (gate 5)

Definitions at the level of a parent [scripts/gate5/gate5_build_verify.py:64-83]. For parent $\pi$ with proposal positions $k$ (each with its alternatives, `positions[k]["alts"]`) and verdicts from gate 4b:
- $\text{alone}(k,j)=[\mathrm{set}(v_{kj})=\{\mathtt p\}]$ (the alternative passes every test alone) [build_verify.py:73];
- $I$ = interface positions: $n_k\ge5$ and $0<m_k<n_k$ [build_verify.py:74-78]; passing alternatives of position $k$: `pass_alts[k]`;
- $E$ = dead essential positions: $n_k\ge5$, $m_k=0$ and no alternative passes any test [build_verify.py:79-80];
- all positions with at least one alternative: `allpos` [build_verify.py:69-71].
Edit = (position index, alternative index); edit distance $k$ = number of edits (token edits, at distinct positions) [build_verify.py:12].
Ladder: $k\in\{2,3,4,6,8,12,16,24\}$ with $k\le|I|$, plus one more level "whole interface" $k=|I|$ when $|I|\ge2$ and $|I|\notin$ ladder [build_verify.py:25, 81-83]. 46 of the 30,294 parents have fewer than 2 interface positions and no level; 30,248 parents carry variants [docs/packages/P1_binding_table/gate5_report.md:9].
Variants per (parent, arm, level): `per_level`: 10 for the extra whole-interface level; otherwise 20 for $k\le4$, 40 for $k\le8$, 80 beyond [build_verify.py:28-29, 87]. Arm A runs on every parent; arms B, C, D run on control parents, those with $H_4(\texttt{"ctrl|"}+\text{pid})\bmod10=0$ (3,040 parents) [build_verify.py:84, 88].
Arms (sampling rule per variant; `rng = random.Random(H_8("pid|arm|k"))`, $H_8$ = blake2b with `digest_size=8`) [build_verify.py:91-103]:
- A (DMS-guided): $k$ positions drawn without replacement from $I$; at each, an alternative drawn uniformly from the alternatives that passed alone;
- B (positions only): $k$ positions without replacement from $I$; at each, any of its alternatives (uniform over all of the position's ≤20 proposals, including those that failed alone);
- C (no map): $k$ positions without replacement from `allpos` (all positions with alternatives, including neutral, essential and unclassified positions), any alternative; skipped if $|\text{allpos}|<k$;
- D (DMS-guided plus one lethal substitution): $k-1$ positions from $I$ with alternatives that passed alone, plus one position $q$ drawn uniformly from $E$ with any of its alternatives (all of which fail every test alone by definition of $E$); skipped if $E=\varnothing$.
Dedup/budget rules: a variant is a sorted tuple of its edits; it must be new within (parent, arm, level) (`seen`); at most $6n$ tries for $n$ target variants, so a level can hold fewer than $n$ [build_verify.py:92-107]; duplicates are not checked across arms or by program text. For every variant the number of edits that passed alone `na` is stored [build_verify.py:107].
Verification: full suite (all tests, original plus strengthened) of the problem, groups of 10 variants of one (parent, arm, level) per message [build_verify.py:127-138]; per variant the verdict string `v` and, when it passes every test, the token 3-gram Jaccard to its parent `j` (same shingles as gate 3) [build_verify.py:34-39, 139-151]. Node $k$ of 64 takes parents with $H_4(\text{pid})\bmod64=k$ [build_verify.py:23, 44]. Output line `{pid, arm, k, full, e, na, v, j}`.
Stages (all CONFIRMED against `results/gate5/{stage1,stage2,final}_report.md`):
- Stage 1: 12,123,198 variants for 30,248 parents [`results/gate5/stage1_report.md:3`; `gate5_report.md:9`].
- Stage 2 (first top-up, `gate5_topup.py`): +347,355 variants: failing variants from arms B and C at 2, 3, 4 edits and passing variants from arm A at 24 edits and the whole interface, because the pooled minority share (smaller of passing and failing share, pooled over the arms) was below 0.30 there. Extra draws per eligible parent and cell `RATES` $=\{(B,2){:}14.57,(C,2){:}14.57,(B,3){:}11.43,(C,3){:}11.43,(B,4){:}7.40,(C,4){:}7.40,(A,24){:}7.31,(A,\text{full}){:}1.356\}$; fractional part rounded up with probability equal to the fraction by a blake2b-4 hash; fresh seed string `"s2"`; variants already in stage 1 skipped [gate5_topup.py:17, 83-103]. After it the pooled minority shares were 0.297 (2 edits), 0.304, 0.301, 0.287 (24), 0.282 (whole interface) [gate5_report.md:33].
- Stage 3 (second top-up, `gate5_topup3.py`): +453,015 variants, rates solving $(P+px)/(N+x)=0.30$ for the number of draws $x$ ($P$, $N$ = passing and total variants of the level, $p$ = passing share of the arm that supplies the missing class): $\{(B,2){:}0.69,(C,2){:}0.69,(A,24){:}21.9,(A,\text{full}){:}4.6\}$; seed string `"s3"`; skips variants of stages 1 and 2 [gate5_topup3.py:17, 35-38, 92].
- Final library: 12,923,568 variants of 30,248 parents (CONFIRMED by summing the arm tables of `final_report.md`: A 9,914,984; B 1,037,236; C 1,037,248; D 934,100) [gate5_report.md:14, 35]. Final pooled minority share 0.300 (2), 0.304, 0.301, 0.302, 0.349, 0.453, 0.446, 0.300 (24), 0.299 (whole interface) [results/gate5/final_report.md balance table].
Passing share (pass every test) of arm A by edit distance (final): 0.992 (2), 0.978 (3), 0.958 (4), 0.907 (6), 0.845 (8), 0.710 (12), 0.578 (16), 0.366 (24), 0.355 (whole interface); arm B: 0.076, 0.021, 0.006, 0.001, then 0.000 from 8; arm C: 0.072, 0.030, 0.014, 0.004, 0.002 (8), 0.000 from 12; arm D: 0.001 (2), 0.002, 0.003, 0.005, 0.006, 0.008, 0.009, 0.007 (24), 0.006 (whole interface) [results/gate5/final_report.md]. Share of passing arm A variants with token 3-gram Jaccard to the parent below 0.8: 0.063 (2), 0.143, 0.235, 0.409, 0.552, 0.765, 0.888, 0.973, 0.996; below 0.5: 0.001 ... 0.485 [gate5_analyse.py:25]. Of 6,960,153 passing arm A variants of the final library, 3,937,530 are below Jaccard 0.8 [gate5_report.md:28]. Additivity: arm B, every edit passed alone: 0.994 (2 edits), 0.981 (3), 0.958 (4), 0.941 (6); one or more edits that failed alone: at most 0.012 [final_report.md additivity table; gate5_report.md:26].
Adjudication of gate 5: §1.4 (reservoir of 3,000 passing variants per level of arm A, 1,500 of arm D, 2,000 parents as control; stage 3 adjudicated separately; shares not equivalent 0.045 at 2 edits to 0.258 at 24 edits; control 0.000) [gate5_adjudicate.py:16-18, 31-53; results/gate5/adjudication.md].

### 3.3 Verified numbers, §3

| Quantity | Value | Status | Pointer |
|---|---|---|---|
| Reference binders (parents) | 30,294 | CONFIRMED | `results/gate3/report.md:49`; `parents.jsonl.gz` (30,294 lines) |
| Positions (sites) | 4,969,097; mean 164.0 per parent | CONFIRMED | `results/gate4b/report.md:3` |
| Alternatives | 78,184,337, passing every test 19,495,236 (0.249) | CONFIRMED | `report.md:3`; `alt_split.json` |
| Alternatives per position kept | top 20 compilable out of top 80 logits | CONFIRMED | `dms_propose.py:14, 107-120` |
| Compilable test | `compile(code,"v.py","exec")` succeeds (syntax only) | CONFIRMED | `dms_propose.py:27-31` |
| Classified sites | 4,171,438 (at least 5 alternatives); 797,659 not classified | CONFIRMED | `dms_analyse.py:27`; `report.md:3` |
| Site classes | essential 59.1% (every test fails 55.5%, some tests pass 44.5% of essential), neutral 19.7%, interface 21.2%; mean 29.2 interface positions per parent | CONFIRMED | `report.md:9-15` |
| Verifier error, 7 strata | audited table (generated 425) | CONFIRMED (audited) / DISCREPANCY (raw 422) | A1 bundle `verifier_error_strata.json` |
| Library arms and ladder | A, B, C, D; $k\in\{2,3,4,6,8,12,16,24\}$ and whole interface | CONFIRMED | `gate5_build_verify.py:11-13, 25` |
| Variants per level | 20 ($k\le4$), 40 ($k\le8$), 80 beyond, 10 whole interface | CONFIRMED | `build_verify.py:28-29` |
| Library size | 12,923,568 variants, 30,248 parents | CONFIRMED | `final_report.md`; summed per arm |
| Stage sizes | 12,123,198 + 347,355 + 453,015 | CONFIRMED | `gate5_report.md:9-13`; stage reports |
| Controls arms B, C, D | on 3,040 parents ($H_4(\text{ctrl}|\text{pid})\bmod10=0$) | CONFIRMED | `build_verify.py:84`; `final_report.md` |

---

## List of DISCREPANCY and NOT FOUND items

DISCREPANCY
1. Inference engine: the request expects vLLM; the code uses HF `transformers` `generate` [scripts/gate2/gen_worker.py:10, 76].
2. Python of the sandbox: `environment.yml:4` says `python=3.11` (a placeholder); the documents give 3.12.12 as the interpreter that runs the tests [docs/packages/P6_offtarget/DEFINITIONS_LEVEL2A.md:37; audit/A1/CLOSURE_NOTES.md:122].
3. Verifier error, `generated` stratum: 425 not equivalent in the audited A1 bundle v3 against 422 in the raw gate 4 file `results/gate4/verifier_error_strata.json` (all other fields and strata identical) [audit/A1/BUNDLE_MANIFEST.md:57].
4. Meaning of "non-binder": `lock/recipe.json:73` = fails at least one test; `scripts/gate4/dms_alt_split.py:17` and `scan_analyse.py:46` = passes none; "partial binder" in `gate3.py:55-56`, `dms_alt_split.py:17` = fails and passes at least one.
5. Certification rule: main set certified when at least one reference passes every test (`controls_report.py:61`); recovered set requires every reference to pass (`recover_apply.py:20`). "After controls" (10,516) includes 3,555 problems with no reference program.
6. Split encoder layer: the split was built on layer 14 [gate6_embed_split.py:19] whereas the head-input encoder of the lock is layer 18 [lock/recipe.json:11]; both are Qwen2.5-Coder-7B. Problem truncation differs: 1,024 tokens (embedding), 1,500 tokens (generation and DMS prompt).
7. 6,222 (decoder training problems of v3) is after the 5% validation clusters and the 512-token filter; recomputation from `split_v3.json` gives 6,385 problems with a binder outside validation clusters (155,254 binders) before the 512-token filter, which could not be re-run.
8. The docstring of `clonotype_levels.py:6` says "preorder" but `ast.walk` is breadth-first [clonotype_levels.py:23].
9. Ranker 10% program withholding (`holdprog`, packages P2-P4) is not the decoder's 5% validation-cluster rule (`p7val`, mod 20) in v3; the two splits and rules must be named separately.

NOT FOUND IN CODE
1. Python version of the sandbox interpreter in any script (only docs).
2. Version of `transformers` used for generation; `top_k` and `repetition_penalty` actually in effect (not passed; inherited from model `generation_config` and library defaults).
3. A node-level CPU or RAM limit per worker (only per-test rlimits; `--cpus-per-task=288`, no `--mem`).
4. A separate counter-selection pool file in gate 3 (pools are recomputed from verdict strings; only per-problem counts are stored).
5. An explicit assertion that training and evaluation problems are disjoint in the training script `gate9_heads.py` (disjointness follows from role masks); explicit assertions exist in `gate30_split.py:28` and the hash assertion in `gate6d_split_v2.py:18`.
6. Per-variant records of the original 20,000-variant adjudication of gate 4 (not kept; stated in `gates234_report.md:27`); the audit re-run records every pair.



Repo root: `codeTLM/`. Pointers are `[path:LINE]` relative to it. All statements below were read from code, `lock/` or the cited result files; items marked `DISCREPANCY:` or `NOT FOUND IN CODE:` are the places where the request's expectation differs from, or is absent in, the repo. Numbers quoted by the request were treated as expectations and re-checked.

Terminology: `problem`, `unrelated problem`, `binder` (passes every test), `partial binder` (passes some tests, fails at least one), `non-binder` (passes none), `Qwen-7B (1-body)` (frozen-LLM likelihood of the program, no training), `program-only head (1-body)` (trained program-only arm `program_only`), `codeTLM`.

Notation used throughout. $x_i$: frozen feature vector of problem $i$ (3584-d); $y_k$: frozen feature vector of candidate program $k$ (3584-d); $\mu,\sigma$: standardisation buffers; $q_i=f_q(x_i)\in\mathbb{R}^{512}$, $a_k=f_p(y_k)\in\mathbb{R}^{512}$, both unit length; $\cos_{ik}=q_i^\top a_k$.

---

## §4 Frozen encoder and 1-body reference baselines (gates 8-12b)

### 4.1 Feature extraction (the encoder is shared by problems, programs, variants and test texts)

| Item | Value | Provenance |
|---|---|---|
| Checkpoint ID | `"Qwen/Qwen2.5-Coder-7B"` (base model, not Instruct); no `revision=` argument anywhere, so the hub snapshot is whatever sat in the offline `HF_HOME` cache of ALPS | [scripts/gate8/gate8_extract.py:20], [lock/recipe.json] `encoder.model` |
| Loaded with | `AutoModel.from_pretrained(MODEL, dtype=torch.bfloat16, attn_implementation="sdpa")`, `.eval()`, `torch.no_grad()` | [scripts/gate8/gate8_extract.py:41, 54] |
| Precision | bf16 weights and activations; the selected hidden state is cast `.float()` (fp32) before pooling; pooled vector stored as float16 in an array of shape `(n, 2, len(LAYERS), 3584)`, axis 1 = (mean, last-token) | [scripts/gate8/gate8_extract.py:44, 65-68, 72] |
| Hidden size | 3584 (`model.config.hidden_size`; `D=3584` in every head script) | [scripts/gate8/gate8_extract.py:44], [scripts/gate9/gate9_heads.py:21] |
| Total number of transformer blocks | 28 (stated in the gate 6 docstring "layer 14 (of 28)"); the HF `hidden_states` tuple therefore has 29 entries (index 0 = embeddings, 1..27 = block outputs, 28 = output after the final RMSNorm). Code never reads `config.num_hidden_layers`; 28 comes from the gate 6 docstring and from the "0.64 of the stack" depth rule (18/28=0.643) of P4 | [scripts/gate6/gate6_embed_split.py:4], [docs/packages/P4_scaling/gate17_report.md:23] |
| Layer index | `hs = model(input_ids, attention_mask, output_hidden_states=True).hidden_states; h = hs[l].float()`, with `l` from `LAYERS` (default `"10,14,18,22"`; `LAYERS=18` for variants, test texts, gate 29 re-ranking) | [scripts/gate8/gate8_extract.py:18, 61, 65], [scripts/gate27/gate27_extract.sbatch:18] |
| Reading of "layer 18" | **1-based block count, `hidden_states[18]`**: the output of the 18th of 28 decoder blocks (0-based `model.layers[17]`), taken before the final norm (the final norm only affects `hidden_states[28]`). The gate 8 docstring says "the index of transformers' hidden_states, as in gate 6 where layer 14 is hidden_states[14]"; gate 17 states "the hidden state of index LAYER is the output of the LAYER-th layer, before the final norm" | [scripts/gate8/gate8_extract.py:5-6], [scripts/gate17/gate17_extract.py:4-5, 30] |
| Max sequence length | 1,024 tokens per text, right truncation by the tokenizer: `tok(t, truncation=True, max_length=1024)["input_ids"]`; no prompt, no chat template; an empty tokenisation is replaced by two pad tokens | [scripts/gate8/gate8_extract.py:20, 42] |
| Programs/problems encoded | each program alone (without the problem); each problem statement alone (`r["statement"]`); the frozen encoder is the same for both sides | [scripts/gate8/gate8_extract.py:25-35], [lock/recipe.json] `programs_encoded_alone` |
| Padding and batching | right-padded with `pad_token_id or 0`; `attention_mask` marks real tokens; records sorted by length, batches filled until `max_len * n > TOKBUDGET` (24,000 tokens) | [scripts/gate8/gate8_extract.py:43-60] |

Mean pooling (exact rule). With `mask` $\in\{0,1\}^{n\times L}$ the attention mask, the code sets `m = mask.float(); m[:, 0] = 0` (the **first token is excluded**) and computes

$$ v=\frac{\sum_{t=1}^{L-1} m_t\,h_t}{\max\!\big(\sum_{t} m_t,\;1\big)},\qquad m_0=0,\ m_t=\text{mask}_t\ (t\ge1) $$

[scripts/gate8/gate8_extract.py:62, 66]: `mean = (h * m.unsqueeze(-1)).sum(1) / m.sum(1, keepdim=True).clamp(min=1)`. The denominator is (number of real tokens $-1$). A one-token text gives the zero vector. The code adds no special token itself; whether the Qwen tokenizer prepends a BOS-type token is a tokenizer-configuration property not visible in the repo (`NOT FOUND IN CODE:` searched `scripts/`, `docs/`, `lock/` for `bos`/`add_special_tokens` for this encoder; the only `add_special_tokens=False` is in gate 4b prompts). The rationale in the docstring is "the first token takes a large share of the attention" [scripts/gate8/gate8_extract.py:6]. The last-token vector (`lastv`) is also stored but never used by the locked heads (pool index 0 = mean is selected: `SEL=([0],...)`).

Gate 17 variant (other encoder sizes, Qwen2.5-Coder-1.5B / 32B): same recipe, one layer, mean pooling only, optional layer truncation `model.layers = model.layers[:LAYER+1]` (a speed-up that gives the identical state) [scripts/gate17/gate17_extract.py:29-31, 49-50]. Layers used: 1.5B hidden 1536 layer 18; 7B hidden 3584 layer 18 (the Lock); 32B hidden 5120 layer 41 [results/gate17/gate17_tables.md:8-10].

Standardisation (inside the head, so that a single `.pt` file carries it). Each side has its own buffers, computed from training data only, in fp32 from fp16 features:

- program side: $\mu_p=\text{mean}$ and $\sigma_p=\text{std}+10^{-6}$ over the training programs `trm` (training-split problems, 10% hash-withheld programs removed; `std` is torch's default unbiased estimator) [scripts/gate9/gate9_heads.py:116], [scripts/gate13/gate13_arms.py:101];
- problem side: $\mu_q,\sigma_q$ over the training problems' statement features, $\sigma_q=\text{std}+10^{-6}$ [scripts/gate9/gate9_heads.py:118], [scripts/gate13/gate13_arms.py:102];
- head input: $\tilde x=(x-\mu)/\sigma$ (per dimension), then the MLP, then L2 normalisation $q=\frac{g(\tilde x)}{\lVert g(\tilde x)\rVert}$ [scripts/gate9/gate9_heads.py:89-93].

`DISCREPANCY (minor, P2 vs P3 heads):` gate 10 (Fig 3 heads) computes $\mu_q,\sigma_q$ over `train_probs_all` = 5,878 training problems with a passing program [scripts/gate9/gate9_heads.py:266, 117-118], whereas gate 13 (P3 heads, the Lock's "full") uses `train_probs` = 5,808 problems that keep at least one non-withheld passing program [scripts/gate13/gate13_arms.py:85, 102]. The 5,878 vs 5,808 difference is stated in [docs/packages/P3_ablation/P3_PACKAGE.md] (decision paragraph "5,808 = 5,878 minus 70").

Other uses of gate 8 features that are not the Lock encoder (statement-neighbour retrieval only): gate 6 encodes the statements with **layer 14** (not 18), mean pooling without the first token, standardised over *all* problems and L2-normalised; these `QE` vectors define "statement cosine" for the 20 nearest problems of gate 7, gate 9 and the cosine strata of the specification test [scripts/gate6/gate6_embed_split.py:4, 19], [scripts/gate9/gate9_heads.py:165-167], [docs/packages/P6_offtarget/DEFINITIONS_LEVEL1.md] ("TLM encoder of gate 6, layer 14, standardised").

Frozen test texts (gate 27): `"input:\n%s\noutput:\n%s" % (t["i"][:6000], t["o"][:2000])`, encoded alone by `gate8_extract.py` with `LAYERS=18` [scripts/gate27/gate27_data.py:44], [scripts/gate27/gate27_extract.sbatch:18]. Variants: the whole edited program is encoded alone (layer 18, mean) [docs/packages/P3_ablation/gate11_report.md:32].

Selection of layer/pool/lr/epoch (context, P2): gate 9b rule = largest pairwise accuracy against failing programs of the same problem on an inner split, 10-epoch cosine schedule; chosen (layer 18, lr 5e-4, epoch 3) [results/gate9/retest2/gate9b_choice.json]; gate 9c with a corrected inner mask chose (18, 1e-3, epoch 4) in round 2 and layer 22 in round 1; the expert kept (18, 5e-4, 3) [docs/packages/P2_retrieval/P2_PACKAGE.md decisions 17-21], [results/gate9/retest3b/gate9b_choice.json]. The locked `selection` string repeats this [lock/recipe.json].

### 4.2 `Qwen-7B (1-body)`: likelihood, conditional likelihood, ratio, per-token form

All three are untrained, from `AutoModelForCausalLM` `Qwen/Qwen2.5-Coder-7B` (bf16, sdpa, no chat template) [scripts/gate12/gate12_score.py:12, 24]. For a candidate program $p$ of problem $A$ with statement $s_A$, token ids: $s_A$ = tokens of the statement (truncated to 1,024), $\nu$ = `tok("\n")["input_ids"]`, $c=(c_1,\dots,c_n)$ = program tokens (truncated to 1,024, `or [eot]` if empty), $e$ = `<|endoftext|>` id [scripts/gate12/gate12_score.py:25-30].

$$ \text{cond}(p\mid A)=\sum_{j=1}^{n}\log P_\theta\big(c_j\mid s_A,\nu,c_{<j}\big),\qquad \text{unc}(p)=\sum_{j=1}^{n}\log P_\theta\big(c_j\mid e,c_{<j}\big),\qquad n=\#\text{program tokens} $$

[docstring lines 3-5; implementation `run()` lines 32-48]. Each log-probability is `lg.gather(target) - logsumexp(lg)` with `lg = model.lm_head(hh[s:s+512]).float()`, where `hh = model.model(...).last_hidden_state[i, len(a)-1 : len(a)+len(b)-1]` (last hidden state, i.e. **after** the final norm; fp32 log-softmax; chunks of 512 positions) [lines 41-46]. Conditional prefix = statement tokens followed by one newline token; unconditional prefix = the single `<|endoftext|>` token (`seqs = [((pre if kind=="cond" else [eot]), prog)]`, line 34). Output record `{key, kind, cond, unc, n}` per program [line 65].

Scores used by the arms, per candidate of its own problem [scripts/gate13/gate13_arms.py:250-257]:

| Arm | Score (higher = more likely correct) | Provenance |
|---|---|---|
| `ref_ar_cond` | $\text{cond}(p\mid A)$ (summed log-likelihood; favours short programs) | [scripts/gate13/gate13_arms.py:255] `r["cond"]` |
| `ref_ar_llr` | $\text{cond}(p\mid A)-\text{unc}(p)$ (log-likelihood ratio, pointwise mutual information of problem and program) | line 255 `r["cond"] - r["unc"]` |
| `ref_ar_pertoken` | $\text{cond}(p\mid A)/n$ | line 256 `arr = arr / nt` |

All three are *query-independent once the program is fixed* (the problem is the program's own problem), so as retrieval scorers they carry no problem information: `scorer.pair(qi, ci)=a[ci]` [line 257]. Under the strict tie rule of gate 13 this gives program-to-problem R@1 = 0.000 and a very low problem-to-program R@10 (0.005 / 0.050 / 0.013) [results/gate13/gate13_tables.md "Primary epoch (3)"].

Where the 1-body appears (all untrained, one run; the epoch field is 0):

- Level 3, calls, level 4 (single-token and library), retrieval: the scorer above on held-out candidates; held-out candidate set for gate 12: every passing and every wrong-answer failing program (no crash and no timeout on any test) of the 1,861 held-out problems plus every variant of a held-out parent; 488,380 scored candidates [scripts/gate12/gate12_prep.py:3, 18-21, 39], [docs/packages/P3_ablation/gate12_report.md Cost].
- Specification test (gate 12b, 13b): conditional likelihood **given an unrelated problem B**. gate12b writes candidate rows `{key = pid>>B, uid = B, code = code of p}` so that `gate12_score.py` (run with `SKIP_UNC=1`, only `cond`) conditions on the statement of $B$ [scripts/gate12b/gate12b_prep.py:44], [scripts/gate12b/gate12b_score.sbatch]. The 1-body specification score difference is then
$$\Delta_{\text{1-body}}(p;A,B)=\text{cond}(p\mid A)-\text{cond}(p\mid B)$$
and the three arms give the same sign as shown in the code: `llr`: $\text{cond}_A-\text{unc}-(\text{cond}_B-\text{unc})$; `pertoken`: $\text{cond}_A/n-\text{cond}_B/n$; `cond`: $\text{cond}_A-\text{cond}_B$ [scripts/gate13/gate13_arms.py:271-275]. The shuffled control is not defined for these arms (returns NaN, line 267), so the table shows `n/a`. Result: 1.000 on pairs failing every test for all three [results/gate13/gate13b_tables.md].
- Variant tolerance (Fig 8): `Qwen-7B (1-body)` likelihood ratio of a variant $v$ of a parent of problem $A$: $\text{cond}(v\mid A)-\text{unc}(v)$ (the same code, key `…|vscan…` / `…|vlib…`) [scripts/gate26/gate26_onebody.py:10], [scripts/gate26/gate26_analyse.py:23] `llr = Z["cond"] - Z["unc"]`; AUC 0.508 (single-token), 0.498 (library) [results/gate26/gate26_tables.md]. Note on provenance of these columns: the first merge in `gate26_score.py:66` filtered `'"|v'` and matched nothing (columns NaN); they were repaired by `gate26_onebody.py` and `gate26_merge_onebody.py` (arrays identical to the committed npz) [scripts/gate26/gate26_score.py:4], [scripts/gate26/gate26_merge_onebody.py:1-7].
- Token-rank baseline for single-token edits, `Qwen-7B token rank`: score $=-\texttt{alt}$ where `alt` is the 0-based position of the replacement in Qwen's proposal list at that edit position. The list is built in gate 4b by one forward pass over a generation prompt `"# Problem\n"+statement+"\n\n# Solution in Python 3 (reads standard input, writes standard output)\n```python\n"` followed by the program; at each non-whitespace program token the model's top-80 next-token candidates (excluding the original token and whitespace) are filtered to those that keep the program compilable, and the first 20 are kept in probability order [scripts/gate4/dms_propose.py:14 (`LM_PER_POS=20, TOP=80`), 22-25 (`prefix_of`), 95-120], [scripts/gate26/gate26_analyse.py:64] `-Z["alt"]`; AUC 0.571 [results/gate26/gate26_tables.md]. `DISCREPANCY (of description, not of numbers):` this baseline is conditioned on the problem text through the gate 4b prompt, unlike the gate 12 prompt (statement + newline); and it is a rank of the *proposal*, not the log-probability of the replacement named in [docs/packages/P3_ablation/P3_PACKAGE.md] ("language model's own log-probability of the replacement").

### 4.3 `ref_frozen` (no-training cosine of the frozen encoder, "dual tower" without head)

$$ s_{\text{frozen}}(i,k)=\Big\langle \frac{(x_i-\mu_q)/\sigma_q}{\lVert(x_i-\mu_q)/\sigma_q\rVert},\ \frac{(y_k-\mu_p)/\sigma_p}{\lVert(y_k-\mu_p)/\sigma_p\rVert}\Big\rangle $$

with the same $\mu_q,\sigma_q,\mu_p,\sigma_p$ as the trained arms [scripts/gate13/gate13_arms.py:247-249 `frozen_scorer`]. P2's version (`IdHead`: `normalize((x-mu)/sd)`) is the same function evaluated in all pools of gate 10 [scripts/gate9/gate9_heads.py:348-356] (P2 decision 16). The frozen cosine in gate 17 for other encoder sizes uses the same code path (worker 0) [scripts/gate17/gate17_heads.py:457-462]. It is "dual tower" only in that the two sides are standardised separately; there are no learned weights (`n_params=0`).

### 4.4 `program-only head (1-body)` (arm `program_only`)

Trained pointwise classifier on the program feature alone; the problem never enters the score:

$$ z_k = g(\tilde y_k)\in\mathbb{R},\quad g:\ 3584\to768\ \text{(GELU, dropout 0.1)}\to 1,\quad \tilde y=(y-\mu_p)/\sigma_p $$
$$ \mathcal{L}=\tfrac12\Big(\tfrac{1}{|\mathcal{C}^+|}\sum_{k\in\mathcal{C}^+}\text{BCE}(z_k,1)+\tfrac{1}{|\mathcal{C}^-|}\sum_{k\in\mathcal{C}^-}\text{BCE}(z_k,0)\Big) $$

where $\mathcal{C}^+$ are all positive candidates of the batch (up to 4 passing programs + up to 4 surviving variants per problem) and $\mathcal{C}^-$ all negative candidates (up to 16 failing programs + up to 16 killed variants per problem); each candidate is labelled by its own verdict (`y = cpos`), whatever problem it belongs to, and the problem does not enter at all [scripts/gate13/gate13_arms.py:216-218]. Parameters 2,754,049 = $3584\cdot768+768+768\cdot1+1$ [line 170 `mods["f"]=mlp(D,1)`, `mlp` at line 113; counts in results/gate13/main4/p*/result_program_only_s0_e3.json]. Scorer: `lg[ci]` (query-independent): level 3, calls, level 4 are computed with the program's logit; retrieval ≈ 0; the specification test is 0.500 exactly because $\text{score}(A,p)-\text{score}(B,p)=0$ and ties count one half [lines 245-246; 320]. The problem-feature standardisation and the LR schedule are the same as for all arms.

### 4.5 Verified numbers (§4)

| Value | Result | Pointer |
|---|---|---|
| Encoder ID, dtype, layer, max tokens, pooling | `Qwen/Qwen2.5-Coder-7B`, bf16, hidden_states[18] of 28 blocks, 1,024, mean without first token | [lock/recipe.json] `encoder`; [scripts/gate8/gate8_extract.py:20, 41, 62-66] |
| Hidden size | 3,584 | [scripts/gate9/gate9_heads.py:21] |
| `Qwen-7B (1-body)` scored candidates (gate 12) | 488,380, all finite | [docs/packages/P3_ablation/gate12_report.md]; [docs/packages/P3_ablation/AUDIT_PROMPT.md] P3-SA-10 |
| Level 3 matched, `ref_ar_cond` / `ref_ar_llr` / `ref_ar_pertoken` | 0.617 / 0.503 / 0.612 | [results/gate13/gate13_tables.md] |
| Calls to first correct (random 3.274, oracle 1.000), `ref_ar_cond` / `ref_ar_llr` / `ref_ar_pertoken` | 4.087 / 2.225 / 3.072 (solved at first call 0.246 / 0.360 / 0.279; random 0.258, oracle 0.693) | [results/gate13/gate13_tables.md] |
| Level 4 single-token as implemented: `ref_frozen`, `ref_ar_cond`, `ref_ar_llr` | 0.610, 0.691, 0.506 | [results/gate13/gate13c_tables.md] |
| Specification test (fail every test, all neighbours, epoch 3): `ref_frozen`, `ref_ar_*`, `program_only` | 0.976, 1.000, 0.500 | [results/gate13/gate13b_tables.md] |
| Variant survival AUC: Qwen-7B (1-body) likelihood ratio / Qwen-7B token rank (single-token) | 0.508 / 0.571 | [results/gate26/gate26_tables.md] |

Unverifiable from the repo: the HF commit hash of the checkpoint (no revision pin; weights not in the bundle: [docs/packages/P3_ablation/AUDIT_PROMPT_A2_followup.md:46]); `num_hidden_layers` read from a config (28 inferred from gate 6 text); whether a tokenizer special token precedes the first text token.

---

## §5 The 2-body codeTLM heads: architecture, losses, temperatures, arms, evaluation (P2-P7)

### 5.1 Global Pair Head: architecture and parameter arithmetic

One head per side (problem, program), identical form [scripts/gate9/gate9_heads.py:89-93], [scripts/gate13/gate13_arms.py:108-112]:

$$ f(x)=\frac{g(\tilde x)}{\lVert g(\tilde x)\rVert_2},\quad g(\tilde x)=W_2\,\text{GELU}(W_1\tilde x+b_1)\!\to\!\text{Dropout}_{0.1}\!\to W_2(\cdot)+b_2,\quad \tilde x=(x-\mu)/\sigma $$

`nn.Sequential(nn.Linear(3584,768), nn.GELU(), nn.Dropout(0.1), nn.Linear(768,512))`, input standardisation by buffers `mu`, `sd` (registered with `register_buffer`, hence in the `state_dict` but not in `parameters()`); no LayerNorm, no residual, no output activation. Score = cosine of the two unit vectors; the temperature enters only in the training loss, not in the stored score used for ranking (`make_scorer` returns `(eq[qi]*ea[ci]).sum(1)`, the raw cosine, with `ea` stored in half precision) [scripts/gate13/gate13_arms.py:236-237].

| Count | Arithmetic | Value |
|---|---|---|
| layer 1 | $3584\cdot768+768$ | 2,753,280 |
| layer 2 | $768\cdot512+512$ | 393,728 |
| one head | sum | **3,147,008** (= `parameters_each`) |
| two heads | $2\times3{,}147{,}008$ | **6,294,016** (= `parameters_pair`; the `n_params` logged everywhere) |
| temperature | one scalar $\theta=\log\tau$ (an `nn.Parameter`, not part of `nparams`) | +1 |
| trainable total of the global pair head | | **6,294,017** |

`DISCREPANCY (request expectation):` the request's "6,294,016 + 1 = 6,294,017" is correct as a *trainable-parameter count including the learned temperature*, but every logged `n_params` (gate 10 results, gate 13 `result_*.json`, gate 16 `cell_*.json`) equals **6,294,016**: `nparams(hq)+nparams(hp)` / `nparams(*mods.values())` exclude `logt` [scripts/gate9/gate9_heads.py:95, 366], [scripts/gate13/gate13_arms.py:114, 225], [results/gate10/final_results.json] (`n_params: 6294016`, `n_params_each: [3147008, 3147008]`). The per-test head's **6,294,018** is *also* a trainable count: two towers 6,294,016 + `log_t` + `bias` (see §5.7). The pointwise arm trains $6{,}294{,}016+2=6{,}294{,}018$ parameters as well (`extra` log-scale and `bias`) but logs 6,294,016. The fixed-temperature arm trains 6,294,016 (no `extra` in the optimiser: line 173). 

Standardisation buffers are stored in each head file (`hq.mu, hq.sd, hp.mu, hp.sd`, fp32, 3584 each). Locked checkpoints: `heads_full_s{0,1,2}_e3.pt` (the P3 full model, saved by `SAVE_HEADS=1` as `{"mods":{"hq":..,"hp":..}, "log_temperature":.., "bias":..}`), and the P2 retrieval heads `heads_seed{0,1,2}.pt` (`{"hq","hp","tau"}`) [scripts/gate13/gate13_arms.py:224], [scripts/gate9/gate9_heads.py:378], [lock/recipe.json] `locked_checkpoints` (SHA-256 recorded there).

### 5.2 Batch construction, data and positives/negatives

Common constants: `B=128` problems per batch, `M4=4` passing programs, `MV=4` surviving variants, `NEG=16` failing programs, `NV=16` killed variants, `LR=5e-4`, `WD=0.01`, `POOL_N=512`, `REPEATS=5`, `NDRAW=200`, `NCALL=8` [scripts/gate13/gate13_arms.py:28-29], [scripts/gate9/gate9_heads.py:22-23].

Training set. Training-split problems with at least one passing program that is not in the 10% withheld: `heldprog = H4("holdprog|"+key) % 10 == 0` (`H4` = first 4 bytes of blake2b as an integer), `trm = role=="train" & ~heldprog`; 5,808 training problems, 132,162 passing and 460,014 failing programs (gate 10 counts) [scripts/gate13/gate13_arms.py:81-86], [results/gate10/final_results.json] (`train_problems`, `train_passing_programs`, `train_failing_programs`).

Verdict classes (gate 13): `kind` = `"p"` if every verdict letter is `p`; `"w"` (wrong answer) if the letter string has no `r` (runtime error) and no `t` (timeout) and contains `w`; `"o"` otherwise [scripts/gate13/gate13_arms.py:42]. Training negatives are all non-passing (`w` and `o`): `neg[u]={i: trm[i] and kind!="p"}`; level 3 uses only `w` [lines 88-89, 282].

Batches (`make_batches`): shuffle problems; fill a batch greedily with at most one problem per cluster up to `B=128`; leftovers go to further batches until no progress; batches with fewer than 8 problems are dropped [scripts/gate13/gate13_arms.py:134-144], [scripts/gate9/gate9_heads.py:97-109]. In gate 13 the batch partition uses its own RNG `rng_b=Random(seed*1000+7)`, identical for every arm, and positive/negative sampling uses `rng_s=Random(seed*1000+11)` [line 165]; in gate 10 one `Random(seed)` drives both [scripts/gate9/gate9_heads.py:113]. So for the same seed the P2 and P3 batch partitions differ. Batches per epoch = **43** (`steps` 129 at epoch 3 = 3×43, 215 at epoch 5, 430 at epoch 10) [results/gate16/main/cell_endpoint_s1_steps.json: `batches_per_epoch: 43`, `total_steps: 430`], [docs/packages/P3_ablation/gate13_report.md "What was run"]. (5,808/128 = 45.4; the 2 or 3 batches lost to the cluster constraint and the `>=8` filter are not logged: `NOT FOUND IN CODE:` no per-epoch batch-size log.)

Per-step sampling per problem $u$ (`sample_problem`, full arm) [scripts/gate13/gate13_arms.py:146-161]:

- positives $P$: `rng.sample(pos[u], min(M, len))` of the problem's non-withheld passing programs, plus $PV$: `rng.sample(vpos[u], min(4, len))` surviving variants of the problem's training programs (`vpos[u]`: variants of training parents that pass every test);
- negatives $N$: `rng.sample(neg[u]−P, min(16,len))` failing programs of the same problem; plus $NV$: `rng.sample(vneg[u], min(16,len))` killed variants (variants of a training parent that fail at least one test).
- Resulting candidate set of a batch: $\mathcal{C}=\bigcup_i(P_i\cup PV_i\cup N_i\cup NV_i)$, $\le 128\times 40=5120$ candidates; per candidate its owner problem $c(k)$ and flag `cpos`.

`DISCREPANCY (lock text vs code for the P3 "full" model):` [lock/recipe.json] `heads.loss` lists "a set of up to 4 passing programs as the positives, up to 16 failing programs of the same problem and in-batch negatives" and does not mention variants. The locked P3 full model (`heads_full_s*_e3.pt`, arm `full` of gate 13b) also carries up to 4 surviving variants as positives and up to 16 killed variants as negatives [scripts/gate13/gate13_arms.py:118, `mv=MV, nv="killed"`], stated in [docs/packages/P3_ablation/gate13_report.md table] ("up to 4 surviving variants as positives ... up to 16 killed variants"). The gate 10 retrieval heads (Fig 3) have **no variants** (4 passing + 16 failing only) [scripts/gate9/gate9_heads.py:129-132]. The arm with exactly the lock text is `minus_variants` (mv=0, nv="none") [line 126].

Hidden-positive mask (gate 7). `hidden[a]` = set of problems $b\neq a$ such that some program of $a$ passes every test of $b$ (verdict letter set `=={'p'}` in a gate 7 run), stored symmetrically (`hidden[a].add(b); hidden[b].add(a)`) [scripts/gate13/gate13_arms.py:49], [scripts/gate9/gate9_heads.py:44-45]; 2,089 ordered pairs counted in gate 6 [docs/packages/P1_binding_table/gate6_report.md:59]. Per batch, `hid[i,j] = (i≠j) and (v_j ∈ hidden[u_i])`, a $B\times B$ boolean matrix [scripts/gate13/gate13_arms.py:184-187]. It masks *candidates* of problem $j$ from the denominator of query $i$ (`masked = hid[:, cprob]`), and masks the *problem columns* $j$ in the program-to-problem direction (`hid[cprob[anchors]]`). Because the relation is symmetric, "both directions" = both loss directions. The mask never turns a hidden candidate into a positive.

### 5.3 The symmetric InfoNCE loss (full model; exact)

Let $\tau=\max(e^{\theta},0.01)$, $\theta$ learned, initial $\theta_0=\ln 0.07=-2.6593$ [scripts/gate9/gate9_heads.py:120, 140], [scripts/gate13/gate13_arms.py:171, 191]. Scores $s_{ik}=\cos_{ik}/\tau$ for the $B_n\times N_c$ matrix of the batch's problems × candidates (`S = q @ a.T / tau`). Notation: $\mathcal{P}_i=\{k: c(k)=i,\ \text{cpos}_k\}$ (own positive set, the "basin"), $\mathcal{M}_i=\{k: c(k)\in\mathcal{H}_i\}$ (candidates of hidden problems), $\mathcal{A}=\{k:\text{cpos}_k\}$ (all positives of the batch, anchors of the reverse direction).

Problem-to-program (set positive, numerator over the basin, denominator over every non-masked candidate of the batch, which includes the own positives, the own failing programs and killed variants, and every candidate of every other problem in the batch, passing or failing):

$$ \mathcal{L}_{p\to a}=-\frac1{B_n}\sum_{i=1}^{B_n}\Big[\log\sum_{k\in\mathcal{P}_i}e^{s_{ik}}-\log\sum_{k\notin\mathcal{M}_i}e^{s_{ik}}\Big] $$

[scripts/gate13/gate13_arms.py:192-193]: `l_pa = -(logsumexp(S.masked_fill(~posm,-1e9),1) - logsumexp(S.masked_fill(masked,-1e9),1)).mean()` with `posm = own & cpos`. For $|\mathcal{P}_i|=1$ it is the usual single-positive cross entropy.

Program-to-problem (every positive candidate $k\in\mathcal{A}$ is an anchor, the classes are the problems of the batch; the problems hidden for the anchor's own problem are masked out):

$$ \mathcal{L}_{a\to p}=\frac1{|\mathcal{A}|}\sum_{k\in\mathcal{A}}-\log\frac{e^{s_{c(k),k}}}{\sum_{j\notin\mathcal{H}_{c(k)}}e^{s_{jk}}} $$

[lines 196-197]: `Sa = S[:, anchors].T.masked_fill(hid[cprob[anchors]], -1e9); Fn.cross_entropy(Sa, cprob[anchors])`. Total

$$ \boxed{\ \mathcal{L}=\tfrac12\big(\mathcal{L}_{p\to a}+\mathcal{L}_{a\to p}\big)\ } $$

[line 197]. The partition function of the problem-to-program term is therefore $Z_i=\sum_{k\notin\mathcal{M}_i}e^{s_{ik}}$ over: own positives (target set) + own same-problem failing programs and killed variants (hard negatives, up to 32) + in-batch candidates of 127 other problems (each up to 40 candidates; all of them negatives for $i$ unless hidden for $i$). Where the numerator is a subset of $Z_i$ (the own positives are in $Z_i$). The gate 10 loss is the same expression with candidates $\mathcal{P}_i$ = up to 4 passing, negatives = up to 16 failing [scripts/gate9/gate9_heads.py:129-151].

Temperature: parameterised as $\theta=\log\tau$, `nn.Parameter(torch.tensor(math.log(0.07)))`, included in the AdamW parameter list (so it also receives weight decay 0.01), `tau = logt.exp().clamp(min=0.01)` (clamp never active: the learned value stays 0.0667) [scripts/gate9/gate9_heads.py:120-121, 140]. Final learned values (stored as `exp(logt)`): P3 full model $\tau=0.06670700,\,0.06671204,\,0.06668750$ (seeds 0,1,2); P2 retrieval heads $0.06678917,\,0.06681503,\,0.06677141$ [lock/recipe.json `locked_checkpoints`]. The lock text says 0.0667 for both; values agree with `results/gate10/final_results.json` (`tau`) and the gate 16 endpoint cell ($\tau=0.0668287$, seed 1). The learned temperature is the same in every seed to the fourth decimal; `minus8_fixed_temperature` fixes it to 0.07 and its metrics equal the full model's (e.g. level 3 0.652 vs 0.653) [results/gate13/gate13_tables.md].

### 5.4 Optimisation, schedule, seeds, checkpoint

| Item | Value | Provenance |
|---|---|---|
| Optimiser | `torch.optim.AdamW(params, lr=LR, weight_decay=WD)`, torch defaults betas (0.9, 0.999), eps 1e-8; one param group (weight decay also on biases and $\theta$) | [scripts/gate13/gate13_arms.py:174], [scripts/gate9/gate9_heads.py:121] |
| LR peak, weight decay | $5\times10^{-4}$, 0.01 | [lock/recipe.json] `heads.optimiser` |
| Schedule | per optimiser step $t$, total $T=\text{epochs}\times43=430$: $\eta_t=\eta_0\min\!\big(1,\frac{t+1}{0.05\,T}\big)\cdot\frac12\big(1+\cos\frac{\pi t}{T}\big)$; warm-up $0.05T=21.5$ steps; set manually each step | [scripts/gate13/gate13_arms.py:219-220], [scripts/gate9/gate9_heads.py:152-153] |
| Epoch budget / primary epoch | schedule length `EP=10`; **evaluated after epoch 3 (step 129)** inside the same 10-epoch run (the LR is *not* annealed at that point: $\eta_{128}=3.98\times10^{-4}$, about 80% of the peak); epochs 5 (step 215) and 10 (step 430) are the sensitivity curve, never used to choose | [scripts/gate13/gate13_arms.py:20, 222-225], [scripts/gate9/gate9_heads.py:362], [lock/recipe.json] `primary_epoch: 3`, `optimiser_steps_at_primary_epoch: 129` |
| Batch size | up to 128 problems (up to 40 candidates per problem for the P3 full model; up to 20 for the P2 heads) | §5.2 |
| Seeds | 0, 1, 2 (`torch.manual_seed(seed)`); the seed never changes the split (`split_v2.json`, sha256 `2f15ecc7…ee96`) | [scripts/gate13/gate13_arms.py:19, 165], [lock/recipe.json] `split` |
| Precision / regularisation | fp32 arithmetic on fp16-stored features (`x.float()` in `forward`); no autocast, no gradient clipping (`NOT FOUND IN CODE:` searched `clip_grad`, `autocast`, `GradScaler` in gates 9, 13, 16, 27); dropout 0.1 on the hidden layer in training mode; `eval()` for scoring | scripts above |
| Resources | CSCS ALPS node with `#SBATCH --gpus-per-node=4` (device model not named in the repo), one process per GPU, 4 arm groups, 4 h limit; gate 13 took 18 minutes per node | [scripts/gate13/gate13.sbatch], [docs/packages/P3_ablation/gate13_report.md] |

Which epoch-3 checkpoint is stored. After the evaluation at epoch 3 the process keeps training toward epochs 5 and 10 (separate evaluations); the saved heads are the epoch-3 state dicts (`heads_{arm}_s{seed}_e3.pt`, `SAVE_HEADS=1`; P2: `heads_seed{seed}.pt` at `PRIMARY_EPOCH=3`). Level-3 etc. at epoch 3 equal the lock's reported primary results [results/gate13/gate13_tables.md "Primary epoch (3)"].

Scaling heads (P4). Gate 16 uses the recipe of `minus_variants` (no variants) with a fixed number of optimiser steps at every cell: cosine schedule of 430 steps, 5% warm-up, evaluation after step 129, across rungs of problems (targets 250/500/1000/2000/4000 realised as 251/500/1000/2000/4000 and `all` = 5,808) and caps on passing/failing programs per problem (1, 2, 4, 8, 16) [results/gate16/cells.json]; endpoint cell = all problems and programs reproduces `minus_variants` [scripts/gate16/gate16_scaling.py:5-8, 403-415]; gate 17 repeats it with other encoder sizes (`D=int(os.environ["HIDDEN"])`; `TOTAL_STEPS=430`, `EVAL_AT=129`) [scripts/gate17/gate17_heads.py:15, 20].

### 5.5 Arms: exact change relative to the full model

Every arm shares: same frozen layer-18 mean-pool features, same 5,808 training problems, same batch partition (`rng_b`), same 129/215/430 optimiser steps, same optimiser, same `Head` architecture where applicable; table spec `ARMSPEC` [scripts/gate13/gate13_arms.py:117-132]. Fields: `fam` loss family, `ps` positive source (`ver` = verified passing programs; `rnd` = random program of the problem, whatever the verdict), `M` programs per problem as positives, `mv` surviving-variant positives, `ng` same-problem negative source (`fail` = failing programs; `unc` = uncertified: random programs of the problem excluding the positives, whatever their verdict; `none`), `nv` variant negative source (`killed`; `rand` = random variants whatever their verdict; `none`).

| Arm | `ARMSPEC` | Exact difference from `full` | Trained params (logged) |
|---|---|---|---|
| `full` | infonce, ver, M=4, mv=4, ng=fail, nv=killed | reference: §5.3 | 6,294,016 (+1 θ) |
| `minus5_pointwise_pair` | pointwise, same data | Loss replaced by class-balanced BCE over all (problem, candidate) pairs of the batch (formula below); learned scale $e^{-\theta}$ ($\theta_0=\ln0.07$, no clamp) and bias $b_0=0$; not a softmax over competitors | 6,294,016 (+2) |
| `minus6_no_competitors` | infonce, ng=none, nv=none | No failing programs and no killed variants anywhere; only in-batch candidates (passing programs and surviving variants of other problems) are negatives | 6,294,016 |
| `minus7_one_direction` | infonce, `onedir=True` | $\mathcal{L}=\mathcal{L}_{p\to a}$ only | 6,294,016 |
| `minus8_fixed_temperature` | infonce, `fixtau=True` | $\tau=0.07$ fixed (`torch.tensor(0.07)`), $\theta$ not in the optimiser | 6,294,016 (+0) |
| `minus9_no_basin` | infonce, M=1, mv=0 | One passing program per problem as the positive, no surviving variants as positives (negatives unchanged incl. killed variants); so $\mathcal{P}_i$ is a singleton, the numerator is a single term | 6,294,016 |
| `minus10_no_verifier` | infonce, ps=rnd, M=4, mv=4, `shufv=True` | Positives: 4 random programs of the problem (`anyp`, any verdict) and 4 "surviving" variants drawn from verdicts **shuffled within each parent** (`vpos_s`); negatives remain the true failing programs not drawn as positives and the shuffled-verdict killed variants (`vneg_s`); the verifier label no longer defines positives | 6,294,016 |
| `minus11_uncertified_pool` | infonce, ng=unc, nv=rand | Negatives: 16 random programs of the problem excluding the positives (may be passing) and 16 random variants of the problem (may survive); positives still verified | 6,294,016 |
| `minus_variants` | infonce, mv=0, nv=none | No variants at all (no surviving positives, no killed negatives); this is the recipe text of the lock and the recipe of P4 scaling | 6,294,016 |
| `clip_like` | infonce, ps=rnd, M=1, mv=0, ng=none, nv=none | One random program of the problem as the positive, in-batch negatives only, symmetric, learned temperature, no basin, no variants | 6,294,016 |
| `clm_like` | infonce, ps=rnd, M=1, ng=unc, nv=none | `clip_like` plus up to 16 uncertified same-problem negatives | 6,294,016 |
| `ebt_like` | ebt, ps=rnd, M=1, ng=unc | One joint energy net, balanced BCE (below) | 8,259,073 |
| `jepa_like` | jepa, ps=rnd, M=1, ng=none | Predictor from problem features to standardised program features; cosine regression (below) | 5,509,376 |
| `program_only` | progonly, ps=ver, M=4, mv=4, ng=fail, nv=killed | Query-independent classifier of the program alone (§4.4) | 2,754,049 |
| `ref_frozen`, `ref_ar_cond/llr/pertoken` | not trained | §4.2-4.3 | 0 |

Parameter counts verified against logged `n_params` at epoch 3 (`result_*_s0_e3.json`, identical in `main4` and `main5`) and by arithmetic: EBT $10752\cdot768+768+768\cdot1+1=8{,}259{,}073$; JEPA $3584\cdot768+768+768\cdot3584+3584=5{,}509{,}376$; program-only $3584\cdot768+768+768+1=2{,}754{,}049$ [results/gate13/main4/p*/result_*_s0_e3.json].

Losses that differ:

Pointwise head (`minus5_pointwise_pair`) [scripts/gate13/gate13_arms.py:198-202]:
$$ z_{ik}=e^{-\theta}\,\cos_{ik}+b,\quad Y_{ik}=\mathbb{1}[c(k)=i\wedge \text{cpos}_k],\quad V=\{(i,k):k\notin\mathcal{M}_i\} $$
$$ \mathcal{L}=\tfrac12\Big(\frac{\sum_{V}Y_{ik}\,\text{BCE}(z_{ik},1)}{\sum_V Y_{ik}}+\frac{\sum_V(1-Y_{ik})\,\text{BCE}(z_{ik},0)}{\sum_V(1-Y_{ik})}\Big) $$
i.e. every (problem, candidate) pair of the batch is a binary example; positives are the own-problem positive candidates; everything else (own failing programs, other problems' candidates, including their passing programs) is a negative; hidden pairs are excluded; the two classes are averaged separately.

EBT-like [lines 168, 203-212]. Network $e(\cdot)=\text{Linear}(768\!\to\!1)\circ\text{Dropout}(0.1)\circ\text{GELU}\circ\text{Linear}(10752\!\to\!768)$ on $[\tilde x_i;\tilde y_k;\tilde x_i\odot\tilde y_k]\in\mathbb{R}^{10752}$ (standardised features), score $z=e(\cdot)$ (a logit, higher = more likely). Examples: positives = (problem, its sampled random program); negatives = (problem, each of its up to 16 uncertified same-problem programs) plus, for every problem in the batch, 8 candidates drawn uniformly with replacement (`torch.randint`) from the non-own, non-masked candidates of the batch. Loss $\tfrac12\big(\overline{\text{BCE}(z,1)}_{\text{pos}}+\overline{\text{BCE}(z,0)}_{\text{neg}}\big)$. No cosine, no temperature, no normalisation over competitors.

JEPA-like [lines 169, 213-215]. Predictor $g=\text{MLP}(3584\!\to\!768\!\to\!3584)$ (GELU, dropout 0.1): $\mathcal{L}=\frac1{|\text{pos}|}\sum_{(i,k)\in\text{pos}}\big(1-\cos(g(\tilde x_i),\tilde y_k)\big)$ over own (problem, random program) pairs; target $\tilde y_k$ is the standardised frozen feature (no stop-gradient needed, no EMA, no negatives). Score at evaluation: $\cos\big(g(\tilde x_i)/\lVert g\rVert,\ \tilde y_k/\lVert\tilde y_k\rVert\big)$ [lines 242-244]. [docs/packages/P3_ablation/gate13_report.md] states "EBT-like and JEPA-like are our implementations ... not reproductions of the published architectures".

CLM-like is *not* a language model: it is the InfoNCE head with random positives and uncertified same-problem negatives (the architecture reproduces components, not the next-token objective).

### 5.6 Evaluation levels (frozen definitions in `lock/metric_definitions.md`, as implemented)

Held-out set: `held_probs` = held-out problems of split v2 with at least one passing program (1,150); the 1,861 held-out problems minus those without a passing program [scripts/gate13/gate13_arms.py:86]. Seeds are averaged per problem (`np.nanmean` over seeds), then problems averaged, intervals = 95% percentile bootstrap over problems (1,000 resamples, `default_rng(0)`) [scripts/gate13/gate13_analyse.py:9, 15-19].

Level 3 (matched same-problem accuracy) [scripts/gate13/gate13_arms.py:282-288, 336-342]: for problem $u$ the candidate pool is its passing programs and its wrong-answer (`w`) failing programs. Groups $g$ = programs sharing `(lineage, temperature)` where `temperature = 0.6 if draw < 8 else 1.0`, and holding at least one passing and one `w` program. $\text{acc}_g=\frac1{|g^+||g^-|}\sum_{a\in g^+,b\in g^-}\big[\mathbb{1}(s_a>s_b)+\tfrac12\mathbb{1}(s_a=s_b)\big]$; mean over groups, then over problems. `l3_unmatched` pools all passing against all wrong-answer programs of the problem. Chance 0.5. With the problem replaced by another held-out problem's statement (derangement `perm[u]=held_probs[(k+1+rand) % n]`, `default_rng(1000+seed)`) = "shuffled level" [lines 327, 333].

Calls to the first correct program [lines 343-352]. For problems with $\ge8$ candidates in the pool: 200 draws per problem, each a uniform draw without replacement of $N=8$ candidates from (passing + wrong-answer) programs, seed `blake2b4("calls|"+uid)` so the draws are identical for every scorer; order by score descending with random tie-break (`np.lexsort((r.random(8), -scores))`); `calls` = 1-based rank of the first passing program (NaN if the draw has none); per-problem `calls` = `nanmean` over draws that contain a passing program; per-problem `solved1` = share of **all 200** draws whose top-ranked candidate passes (0 when the draw has no passing program). References: random order `calls_random` = $(N+1)/(k_p+1)$ with $k_p$ the number of passing programs in the draw, `solved1_random` = $k_p/N$; oracle: calls = 1, `solved1_oracle` = share of draws with a passing program. Values: random 3.274 calls / 0.258; oracle 1.000 / 0.693 [results/gate13/gate13_tables.md].

Level 4 (tolerance of edits). For held-out parents (`vmeta[role=="heldout"]`, parent's problem in `held_probs`) the score of a variant is $\cos(q_u, a_v)$ with the problem of the parent. As implemented ("level 4 as implemented") [lines 289-296, 353-363]: strata per parent = `"scan"` (all single-token variants of gate 4b together, NOT matched by token kind) and `("lib", k)` with $k$ the number of edits of the library variant (gate 5; so matched by edit count). In each stratum with at least one surviving and one killed variant: pairwise accuracy (survivor above killed, ties 1/2). Value of a parent = mean over its strata of that kind; problem = mean over its parents; statistic = mean over problems. Gate 13c adds "matched by token kind": strata `("sk", kind)` with the nine lexical classes of the replaced token (keyword, name, number, string, comparison operator, arithmetic or bitwise operator, assignment operator, punctuation, other; `token_kind` of the parent text between the position's start and end), accuracy within each stratum with both classes, mean over strata per parent, then parents, then problems [scripts/gate13/gate13c_prep.py:3-4, 13-24], [lock/metric_definitions.md decision 12]. `l4k_parents` counts parents with a matched stratum (mean 4.251 per problem). Survive = passes every test; killed = fails at least one (partial and non-binder together) [docs/packages/P6_offtarget/DEFINITIONS_LEVEL2A.md].

`DISCREPANCY (metric text vs implementation, documented):` the Level 4 row of [lock/metric_definitions.md] says "matched by token kind and edit distance"; the statistic reported as the main `l4_scan` in gate 13 / 13b is "as implemented" (single-token variants pooled per parent). The recipe's `level_4` line states "two statistics, as implemented and matched by token kind" [lock/recipe.json], the second only exists in gate 13c (identical five metrics reproduced to 0.000000 [results/gate13/gate13c_tables.md]).

Retrieval, diagnostic.

- P2 (gate 10, Fig 3) pools on held-out problems [scripts/gate9/gate9_heads.py:168-234]:
  - `p2a_easy` (problem to program): the problem's query vs 1 random passing program of it + 511 random passing programs of **other held-out problems** (decoys never from the query's cluster or a hidden problem), pool size 512, 5 repeats, $\text{R@}K=\mathbb{1}[\text{rank}\le K]$ averaged over repeats then problems (`REPEATS=5`, `POOL_N=512`);
  - `a2p` (program to problem): a passing program against its own problem + 511 other held-out problems (same exclusions);
  - `p2a_hard_*`: the problem's passing programs vs its **failing programs of the same problem** (all pairs, `p2a_hard_pair` = fraction of (pass, fail) pairs with pass strictly higher, ties count 0; `p2a_hard_r1` strict `>=` test);
  - `p2a_near_*`: the problem vs the passing programs of its 20 nearest problems (`NEAR_K=20`, ranked by the gate 6 statement cosine `QE`, excluding same cluster and hidden problems; all passing programs of those 20 as decoys; `p2a_near_pair` all pairs, ties 0; `p2a_near_r1` strict).
- P3 diagnostic (gate 13) uses the same 512 pools but only held-out problems (`allpass` of held-out, `okmask`), no nearest-problem pool, `rng2=default_rng(777+seed)` [lines 365-376].

`DISCREPANCY (tie rule differs between gate 10 and gate 13):` the request expects "a hit needs a score strictly above every decoy". Gate 13 follows this: `rank = 1 + int((s_[1:] >= s_[0]).sum())`, so any tied decoy makes the hit fail [scripts/gate13/gate13_arms.py:374-375]; likewise gate 10 `p2a_hard_r1`/`p2a_near_r1` (`(sd2 >= s_).sum()==0`) [scripts/gate9/gate9_heads.py:225, 230]. But gate 10's `p2a_easy_r*` and `a2p_r*` use `rank = 1 + int((sd_ > sp).sum())` (and `1 + (sc[:-1] > true).sum()`), under which a tie with a decoy still counts as rank 1 [scripts/gate9/gate9_heads.py:199, 210]. For float32 cosines of trained heads exact ties are essentially absent, so the Fig 3 numbers are not affected in practice; ties are decisive only for query-independent scorers (program-only, 1-body arms), which are evaluated only in gate 13 under the strict rule (their a2p R@1 = 0.000). Also gate 10 pair accuracy counts ties as 0 whereas level 3 / level 4 / spec count ties as 1/2. `NOT FOUND IN CODE:` no document states the tie rule for gate 10; searched `docs/packages/P2_retrieval/*.md`, `lock/metric_definitions.md` for "tie"/"strictly".

Specification test (wrong-specification discrimination) [scripts/gate12b/gate12b_prep.py:13-33], [scripts/gate13/gate13_arms.py:298-322], [scripts/gate13/gate13b_analyse.py:20-25]:

- Pairs: every gate 7 run in which a program $p$ of a held-out problem $A$ that passes every test of $A$ was run against the tests of another problem $B\neq A$ (gate 7: for each program, its 20 nearest problems by gate 6 statement cosine (rank 1..20, `role="near"`) and 20 random problems `role="rand"`, excluding own and the near ones [scripts/gate7/gate7_run.py:2-3]), with $B\notin\text{hidden}[A]$ and $p$ not passing every test of $B$. Kind 0: $p$ fails every test of $B$ (`"p" not in v`); kind 1: passes some, fails at least one. 194,939 pairs: 177,976 kind 0, 16,963 kind 1 (the feasibility count of the package text was 195,039 failing runs before the final exclusions; 194,939 is the final count stated in the package) [results/gate13/gate13b_tables.md].
- Score difference per pair: $\Delta(p;A,B)=\text{score}(A,p)-\text{score}(B,p)$ with score $=\cos(q_X,a_p)$ (trained arms), the frozen cosine, the program logit (program-only) or the 1-body quantities of §4.2. Shuffled control: the statement of $A$ replaced by another held-out problem's (`default_rng(2000+seed)`, `perm` as for level 3).
- Statistic: $o=\mathbb{1}(\Delta>0)+\tfrac12\mathbb{1}(\Delta=0)$; mean over the pairs of a program, then over the programs of a problem $A$, then over problems; primary = kind 0; kind 1 reported separately; strata: near with cosine <0.6, 0.6-0.7, 0.7-0.8, ≥0.8 (not read as a result), `rand`, B held out, B in training; 95% bootstrap over problems, seeds averaged per problem. `meta["A"] >= 0` restricts to held-out $A$ present in `held_probs`.

### 5.7 Fig 8 readouts: mutational tolerance, cross-reactivity, per-test head

Scoring equation (variant survival, gate 26) [scripts/gate26/gate26_score.py:51-62]. For each seed $\in\{0,1,2\}$, load `heads_full_s{seed}_e3.pt` (the P3 full model; `Head()` initialises `mu=0, sd=1` buffers which `load_state_dict` overwrites). For a variant $v$ of a held-out parent of problem $u$: $\text{TLM}(v;u)=\cos\big(f_q(x_u),\,f_p(y_v)\big)$ with $y_v$ = layer-18 mean-pooled feature of the **edited program alone** (`gate11/feats_variants`, layer index 0 pooling 0), $x_u$ = statement feature of the parent's own problem (layer 18, `SEL=([0],[2])` where `LAYERS=[10,14,18,22]`). Within one parent the order by this score equals the order by $\text{TLM}(v;u)-\text{TLM}(\text{parent};u)$ (the parent's score is stored as `parent_s{seed}`) [docs/packages/P6_offtarget/DEFINITIONS_LEVEL2A.md]. Control: same variant with the statement of another held-out problem in another cluster (smallest `blake2b4("p5wrong|u|v")`), seed 0 only [lines 37, 59]. Metric [scripts/gate26/gate26_analyse.py:31-32, 44-45, 80]: per parent and kind, AUC of survivors (pass every test) above killed (fail ≥1 test) via average ranks, $\text{AUC}=\frac{\sum_{\text{surv}}r-n_1(n_1+1)/2}{n_1(n-n_1)}$; parents with both classes only; headline = mean over parents; interval = ratio-of-sums bootstrap over problems (1,000, `default_rng(0)`). Results: single-token (98,136 variants, 4,907 parents, 1,150 problems) **0.896** (seed 0; seeds 1, 2: 0.898, 0.898; control 0.879); library (228,556 variants, 3,900 parents, 1,098 problems) **0.806** (seeds 1, 2: 0.805, 0.803; control 0.761) [results/gate26/gate26_tables.md]. Note: survivors are ≤10 / ≤30 per parent, balanced by class for the scan; the full-scan class shares are 25.6% / 74.4% [docs/packages/P6_offtarget/DEFINITIONS_LEVEL2A.md].

Practice baselines of gate 26 [scripts/gate26/gate26_analyse.py:12-26, 49-60]:

- Model class: `StandardScaler` + `LogisticRegression(max_iter=1000)`; score = `decision_function`; one model per kind, fitted on the variants of **training-side** parents of the gate 11 sample (`tr = ~role`) and applied to held-out parents ("Practice, fitted on training parents").
- Single-token features: $[\log(1+\max(\texttt{alt},0)),\ \log(1+\max(\texttt{pos},0))]$ (rank of the replacement in Qwen's proposal list and position index of the edit in the program). AUC 0.594.
- Library features: [number of edits `n_edits`, flag `full`, one-hot of the generating `arm`]; the "as pre-registered" variant adds the similarity `j` (defined only for surviving variants: label leak, AUC 1.000, kept in the table as an artifact). AUC 0.844.
- Cross-validated rows ("Practice, cross-validated on held-out parents"): `GroupKFold(5)` grouped by problem cluster over the held-out variants of that kind, features = practice features [+ one-body ratio] [+ `tlm_s0`] [+ parse flag (`compile()` succeeds, Python 3.12.12)], optionally centred on the parent's mean before the fit ("features centred within the parent") [scripts/gate26/gate26_parse.py:3, 14]. Reported: scan CV practice 0.596; with TLM pooled 0.838, centred 0.895; library CV practice 0.844 [results/gate26/gate26_tables.md]. Note: on the library the practice baseline (0.844) is *above* the TLM alone (0.806).
- Selection-rate columns: smallest fraction on a 0.05..1.00 grid at which the mean recall of killed variants reaches 0.95 (linear interpolation) [scripts/gate26/gate26_analyse.py:33-36, 43].

Neighbour cross-reactivity (gate 25) [scripts/gate25/gate25_score.py], [scripts/gate25/gate25_analyse.py]:

- Panel: for each held-out parent program, 40 targets = 20 near + 20 random problems (gate 7); share passed $s=\#\text{p}/\#\text{tests}$; binder $s=1$, partial binder $0<s<1$, non-binder $s=0$ [docs/packages/P6_offtarget/DEFINITIONS_LEVEL1.md].
- TLM score: $\cos\big(f_q(x_B),\,f_p(y_{\text{parent}})\big)$ with the Lock heads (seed 0 primary), the parent program encoded alone and the statement of the target $B$; control: the program of another held-out parent in another cluster (`p6par|parent|other`) [gate25_score.py:36-38, 50-52].
- Baselines: *statement similarity* = the stored gate 7 `cos` (gate 6 layer 14 statement cosine); *target prior* = for target $t$, share of training-side parent pairs with $s>0$ (`prior = pos_t[t][0]/pos_t[t][1]`, 0 for a target never met; includes held-out target problems) [gate25_analyse.py:11-14]; *practice* = `StandardScaler`+`LogisticRegression` of $\mathbb{1}[s>0]$ on $[\cos,\ \text{logit}(\text{prior}),\ \cos\cdot\text{logit}(\text{prior})]$ (prior clipped to $[10^{-4},1-10^{-4}]$), fitted on training-side parents [lines 15-16]; cross-validated practice and practice+TLM (5-fold grouped by cluster over held-out parents; 4th feature `tlm_s0`) [lines 25-31].
- Metrics per parent (needs ≥1 positive and ≥1 negative target): AUC of $s>0$ with average ranks, hit at 3 (random tie-breaking, 200 draws shared, `default_rng(7)`), Spearman with $s$; mean over parents, bootstrap over parents (and over problems for paired differences). Two panels: P-all (40 targets, 3,662 parents with both classes) and P-restricted (cos < 0.8, 3,273 parents) [gate25_analyse.py:33-47, 54-56].
- Verified: TLM seed 0 AUC 0.717 (P-all) / 0.666 (P-restricted); statement similarity 0.683 / 0.625; target prior **0.701 / 0.750**; practice (train-fitted) 0.745 / 0.769; practice CV 0.808 / 0.771; practice+TLM CV 0.820 / 0.786; control 0.500 / 0.499 [results/gate25/gate25_tables.md]. `DISCREPANCY (labelling):` the request's "target prior 0.750" is the P-restricted value; the P-all value is 0.701 [audit/A4/items_P6.md P6-SA-8].

Per-test head (gate 27) [scripts/gate27/gate27_train.py], definitions [docs/packages/P6_offtarget/DEFINITIONS_LEVEL2B.md]:

- Architecture: `Model` = variant tower `hv` + test tower `ht` (each a `Tower` = standardise, `Linear(3584,768)`, GELU, `Dropout(0.1)`, `Linear(768,512)`, L2-normalise; 3,147,008 each) + learned `log_t` (init 2.3, i.e. scale $e^{2.3}=9.97$) + learned `bias` (init 0): **6,294,016 + 2 = 6,294,018 trainable parameters** (the request's 6,294,018 is verified) [lines 39-49].
- Logit of a (variant $v$, test $r$) pair: $z_{vr}=e^{\texttt{log\_t}}\,\langle f_v(y_v),\,f_t(y_r)\rangle+\texttt{bias}$, the predicted event is "test $r$ fails" [line 49].
- Single-test encoding: the test text `"input:\n"+input[:6000]+"\noutput:\n"+output[:2000]` encoded alone (Qwen2.5-Coder-7B layer 18 mean pooling, 1,024 tokens); first 60 tests of the stored order per problem; padding index $N$ = zero vector [scripts/gate27/gate27_data.py:31, 44], [train.py:29-34].
- Labels: per-test verdict letters of the single-token variants (gate 4b): `p` = 0 (pass), any other letter = 1 (fail), 2 = padding; a variant is *partial* if it has both a pass and a fail among its tests [gate27_data.py:37; train.py:14].
- Training data: partial single-token variants of **training-side** parents, minus a validation set of clusters with `H4("p6val|"+cluster) % 20 == 0` (223 of 4,386 clusters, 3,200 partial variants); held-out parents scored only after the heads are frozen and hashed [train.py:15-16, 73-75]. `DISCREPANCY (documented in the definitions addendum):` text said "five percent of training clusters with the smallest hash"; code uses `% 20 == 0`; likewise "500,000 pairs by hash" vs 20,000 sampled variants / 1,003,081 pairs for the structure model, and the structure model's features are not centred [docs/packages/P6_offtarget/DEFINITIONS_LEVEL2B.md Addendum].
- Loss: BCE with logits over all non-padding (variant, test) entries of a batch of 128 variants, averaged over entries: $\mathcal{L}=\frac{\sum_{v,r}m_{vr}\,\text{BCE}(z_{vr},\mathbb{1}[\text{fail}_{vr}])}{\sum m_{vr}}$ [train.py:68-69].
- Recipe: `EPOCHS=8, BS=128, LR=3e-4, WD=0.01`, AdamW, constant LR (no schedule), seeds 0, 1, 2; standardisation $\mu_v,\sigma_v$ from the training variants and $\mu_t,\sigma_t$ from the tests of training variants (`std.clamp(min=1e-3)`); the epoch with the best mean per-variant validation AUC (fail vs pass logits; local ordinal-rank function, earlier epoch on ties) is kept; kept epochs 4, 6, 7 (validation AUC 0.7757, 0.7775, 0.7769) [train.py:10, 43-44, 56-72], [results/gate27/gate27_tables.md header]. Hash of the state dicts written before any held-out score [train.py:73-75].
- Control: same variant with the test features of another held-out problem (same test index modulo the number of its tests), labels unchanged [train.py:30-32, 77].
- Held-out evaluation: partial variants of held-out parents in the evaluation half (`H4(key+"|p6hist") % 2 == 1`); 6,539 variants of 969 problems. Metrics: AUC of failing vs passing tests within the variant, selection rate at 0.95 test recall, change recall at 1, 3, 5 tests; mean over variants, bootstrap over problems [gate27_analyse.py:45-47, 65-85].

The four baseline sub-components, computed exactly as follows:

| Component | Definition | AUC | Pointer |
|---|---|---|---|
| `Qwen-7B token rank` | score $-\texttt{alt}$ (rank of the replacement among compilable proposals of the frozen LLM; §4.2), within-parent AUC survival vs killed, single-token variants | 0.571 | [scripts/gate26/gate26_analyse.py:64]; [results/gate26/gate26_tables.md] |
| test structure | logistic regression of failure on $[i/\max(n-1,1),\ \log(1+|\text{input}|),\ \log(1+|\text{output}|),\ \mathbb{1}_{\text{src}=0},\mathbb{1}_{\text{src}=1},\mathbb{1}_{\text{src}=2}]$ (relative test position, log lengths, source tag: 0=`tests`, 1=`public_tests`, 2=every other source); fitted on 20,000 randomly drawn partial training variants (1,003,081 pairs), features **not** centred; score = `decision_function`, centred within the variant at evaluation | 0.686 | [scripts/gate27/gate27_analyse.py:12-13, 33-38]; [DEFINITIONS_LEVEL2B.md Addendum]; [gate27_data.py:39] |
| failure history | per held-out parent, variants of the sample split by parity of `H4(key+"\|p6hist")`; history half gives per test $r$ the failure rate $\frac{\text{fails}+0.5}{\text{variants}+1}$ (0.5 if the parent has none), score = logit(rate) centred within the variant; evaluation on the other half | 0.703 | [gate27_analyse.py:14-30] |
| target prior | share of training-side parent pairs with $s>0$ on the target problem (gate 25; §above); P-restricted panel (cos<0.8) | 0.750 (P-all 0.701) | [scripts/gate25/gate25_analyse.py:11-14]; [results/gate25/gate25_tables.md] |
| practice (history + structure) | logistic regression of failure on [centred history logit, centred structure score], fitted on training-side parents with the same parity split | 0.761 | [gate27_analyse.py:40-42, 53] |
| combined "practice + head" | `LogisticRegression` on [history, structure, head-logit seed 0], all centred within the variant, 5-fold grouped by cluster over the held-out evaluation variants; compared with the same cross-validation without the head | **0.797** (practice CV 0.761; head alone 0.773 / 0.774 / 0.775 for seeds 0/1/2; control 0.499) | [gate27_analyse.py:57-63]; [results/gate27/gate27_tables.md] |

`NOT FOUND IN CODE:` in `gate27_analyse.py` the "Qwen-7B token rank" is not a component of the per-test model (it belongs to the gate 26 variant-survival comparison); the four numbers 0.571 / 0.686 / 0.703 / 0.750 come from three different gates (26, 27, 27, 25) and three different tasks (variant survival, test failure within a variant, cross-reactivity), and the request's grouping of them as "four baseline sub-components" is a presentation grouping not present in the code.

### 5.8 Verified numbers (§5)

| Value | Result | Pointer |
|---|---|---|
| Head sizes | 3,147,008 each; 6,294,016 pair; +1 θ = 6,294,017 trainable; per-test head 6,294,018 | [lock/recipe.json]; [scripts/gate27/gate27_train.py:47]; [results/gate10/final_results.json] |
| Batch, positives, negatives | 128 problems/128 clusters; 4 passing (+4 surviving variants in the P3 full model); 16 failing (+16 killed variants) | [scripts/gate13/gate13_arms.py:28, 118] |
| Optimiser, schedule | AdamW 5e-4, wd 0.01, cosine over 10 epochs (430 steps), 5% warm-up (21.5 steps) | [scripts/gate13/gate13_arms.py:219] |
| Batches per epoch / steps at epoch 3 | 43 / 129 | [results/gate16/main/cell_endpoint_s1_steps.json]; [results/gate13/main4/p0/result_full_s0_e3.json] |
| Temperature init / learned | 0.07 / 0.06671, 0.06671, 0.06669 (P3 full); 0.06679, 0.06682, 0.06677 (P2) | [lock/recipe.json] |
| P2 retrieval, held-out, trained, 3-seed mean | `p2a_easy_r10` 0.946, `a2p_r1` 0.854, `p2a_hard_pair` 0.841, `p2a_near_pair` 0.952; no training: 0.956, 0.745, 0.640, 0.953; shuffled `hard_pair` 0.707 | [results/gate10/final_results.json] |
| P3 arms at epoch 3: level 3 / solved-at-first / calls / L4 single / L4 library | full 0.653 / 0.511 / 1.698 / 0.897 / 0.665; program_only 0.666 / 0.512 / 1.692 / 0.913 / 0.694; `ref_frozen` 0.568 / 0.313 / 2.725 / 0.610 / 0.537 | [results/gate13/gate13_tables.md] |
| Level 4 matched by token kind, full | 0.892 (single-token; as implemented 0.897) | [results/gate13/gate13c_tables.md] |
| Specification test, fail-every-test, epoch 3 | full 0.989, `minus5` 0.982, clip 0.986, ebt 0.959, jepa 0.963, `ref_frozen` 0.976, program-only 0.500, shuffled full 0.293 | [results/gate13/gate13b_tables.md] |
| Variant survival (TLM seed 0) | single-token 0.896, library 0.806 | [results/gate26/gate26_tables.md] |
| Cross-reactivity AUC (TLM seed 0) | 0.717 (all) / 0.666 (cos<0.8) | [results/gate25/gate25_tables.md] |
| Per-test head | seeds 0/1/2: 0.773/0.774/0.775; practice 0.761; practice+head 0.797 | [results/gate27/gate27_tables.md] |
| Four baselines | token rank 0.571; structure 0.686; history 0.703; target prior 0.750 (restricted) | §5.7 |

Unverifiable from the repo: the exact number of problems dropped per epoch by the cluster/`>=8` batching rule; the per-seed final temperature of each non-full arm (not logged except in heads files that are not in the repo, 25 MB each); HF commit of the encoder; GPU model (the sbatch files request 4 GPUs per node on CSCS ALPS without naming the device); mapping of Figures 3, 4, 8, S4 to gates (not defined in code, only in the writing pack and `figure_design.md` files that were not part of this read).

---

## Index of DISCREPANCY / NOT FOUND items recorded above

1. DISCREPANCY: lock loss text omits variant positives/negatives that the P3 full model (and the checkpoint downstream) uses; P2 Fig 3 heads have none. (§5.2)
2. DISCREPANCY: tie rule inconsistent within gate 10 (`>` for `easy`/`a2p` ranks, `>=` for hard/near R@1; ties 0 in gate 10 pair accuracy vs 1/2 in gate 13); gate 13 follows the expected strict rule. (§5.6)
3. DISCREPANCY: "6,294,016 + 1": logged `n_params` is 6,294,016 (excludes θ); trainable 6,294,017; per-test head 6,294,018 verified (log_t + bias); pointwise arm trains 6,294,018 but logs 6,294,016. (§5.1)
4. DISCREPANCY (minor): P2 vs P3 $\mu_q,\sigma_q$ computed over 5,878 vs 5,808 problems; P2 and P3 batch partitions differ for the same seed. (§4.1, §5.2)
5. DISCREPANCY: Level 4 row of `metric_definitions.md` says matched by token kind; main reported `l4_scan` is the pooled "as implemented"; matched version only in gate 13c. (§5.6)
6. DISCREPANCY: target prior 0.750 is the cos<0.8 panel; 0.701 for all targets. (§5.7)
7. DISCREPANCY (documented in addenda): per-test head validation clusters `% 20 == 0`, structure model on 20,000 variants and uncentred features. (§5.7)
8. DISCREPANCY (description): "Qwen-7B token rank" is a rank of the compilable proposal under the gate 4b generation prompt, not a log-probability. (§4.2)
9. NOT FOUND IN CODE: HF revision/commit of the checkpoint; `num_hidden_layers` read from config (28 taken from gate 6 text); tokenizer BOS behaviour; tie-rule documentation for gate 10; per-epoch dropped-problem count; gradient clipping/autocast (confirmed absent); a "four baseline sub-components" grouping in code.



Repository root: `codeTLM/`. Pointers are `[path:LINE]` relative to it. Every statement below was read in the code, the frozen config or the audited result files; items marked `DISCREPANCY:` or `NOT FOUND IN CODE:` differ from, or are absent from, what the request expected. Terminology: problem, unrelated problem, binder, Qwen-7B (1-body) = frozen Qwen2.5-Coder-7B likelihood reference (`cond - unc`, [scripts/gate12/gate12_score.py:2-6]), execution agreement = output consensus, visible examples = the first two tests (rule A), codeTLM = the two-tower heads of the Lock.

Notation used throughout. A held-out problem $u$ (1,861 in split v2; 1,150 of them have at least one correct program among their 112 programs, [docs/packages/P5_screening/DEFINITIONS.md]); a program key is the string `"%s|%s|%d" % (uid, lineage, draw)` [scripts/gate16/gate16_scaling.py:42]; `H4(s)` = `int(blake2b(s.encode(), digest_size=4).hexdigest(), 16)`, `H8` the same with `digest_size=8` [scripts/gate15/gate15_subsets.py:17-18]. A program is correct (a binder) iff its verdict string is all `p` [scripts/gate19/gate19_prep.py:23].

---

## §6 Scaling laws, virtual screening and judge cascades (gates 15-24)

### 6.0 Setting that all gates share

- Recipe (frozen, `lock/recipe.json`): encoder `Qwen/Qwen2.5-Coder-7B`, bf16, frozen, at most 1,024 tokens, layer 18, mean pooling without the first token, per-dimension standardisation from the training problems (statements) and programs, heads $3584\to768\to512$ with GELU and dropout 0.1 (3,147,008 parameters each, 6,294,016 per pair), cosine score, learned temperature (initial 0.07), symmetric InfoNCE, batch of 128 problems from 128 different clusters, AdamW (lr $5\times10^{-4}$, weight decay 0.01), cosine schedule with 5% warm-up over 10 epochs, evaluated at epoch 3 = 129 optimiser steps, seeds 0, 1, 2 [lock/recipe.json: `encoder`, `heads`]. Constants in code: `B, M4, NEG, NV, MV, LR, WD = 128, 4, 16, 16, 4, 5e-4, 0.01` [scripts/gate16/gate16_scaling.py:27].
- The arm used in every scaling cell is `minus_variants` (`fam="infonce", ps="ver", M=M4, mv=0, ng="fail", nv="none"`: up to 4 passing programs per problem per step, up to 16 failing programs per problem per step, no variants) [scripts/gate16/gate16_scaling.py:125; `SPEC_ARM` :402].
- Training objective of a cell (symmetric InfoNCE with hidden-positive mask): with $S_{ia}=\langle h_q(x_i),h_p(a)\rangle/\tau$, $\tau=\max(e^{\log\tau_{\text{learned}}},0.01)$, candidate set $\mathcal A$ of the batch, $\mathcal P_i$ the sampled passing programs of problem $i$, hidden (gate 7) pairs masked to $-10^{9}$:
  $$\mathcal L_{p\to a}=-\frac1B\sum_i\Big[\log\!\!\sum_{a\in\mathcal P_i}\!e^{S_{ia}}-\log\!\!\sum_{a\in\mathcal A,\ (i,a)\ \text{not hidden}}\!e^{S_{ia}}\Big],\quad
  \mathcal L_{a\to p}=\frac1{|\mathcal P|}\sum_{a\in\mathcal P}\mathrm{CE}\big(S_{\cdot a},\ \text{own problem of }a\big),\quad
  \mathcal L=\tfrac12(\mathcal L_{p\to a}+\mathcal L_{a\to p})$$
  [scripts/gate16/gate16_scaling.py:430-434]. Learning rate $\eta_t=5\!\times\!10^{-4}\min(1,\frac{t+1}{0.05\,T})\cdot\frac12(1+\cos\frac{\pi t}{T})$ with $T$ = total steps of the schedule [:435].
- 1-body reference: $\text{llr}=\log P(\text{program}\mid\text{problem},\text{newline})-\log P(\text{program}\mid\text{EOT})$ from Qwen2.5-Coder-7B (statement and program each at most 1,024 tokens) [scripts/gate12/gate12_score.py:2-6,12].
- The 112 programs per problem = 7 generator lineages x 16 draws; 8 draws at temperature 0.6 and 8 at 1.0 per lineage [scripts/gate2/lineages.json (qwen32b, phi4, yicoder9b, granite8b, qwen7b, deepseek67b, qwen15b); scripts/gate2/make_tasks.py:4,21 (`k: 8`, `(0.6, 1.0)`); scripts/gate16/gate16_scaling.py:42 (`0.6 if r["draw"] < 8 else 1.0`)]. Total 11,065 problems x 112 = 1,239,280 programs [ledger/spend_ledger.csv:7].

### 6.1 Gate 15: the nested subsets (what a cell is)

Source: [scripts/gate15/gate15_subsets.py] (written and hashed before any head was trained).

1. Programs per problem: only training problems of split v2 (`role == "train"`); programs whose `H4("holdprog|" + key) % 10 == 0` are withheld (10%, shared with gate 10) [:26]. Passing programs (verdict all `p`) go to `pos[u]`, all others to `neg[u]` [:27]. Each list is sorted by `H4("p4prog|" + key)` ascending [:28-29]; a cap of $K$ keeps the first $K$ (`capped(lst,K)=sorted(lst,key=capkey)[:K]`, `capkey = H4("p4prog|"+key)` [scripts/gate16/gate16_scaling.py:383-384]).
2. Trainable problems = training problems with at least one passing program outside the withheld 10%: 5,808 [:30; results/gate15/cells.json `realised.all`].
3. Order of problems: whole clusters, in ascending order of `H8("%s|%s" % (SEED, cluster))` [:34]. A rung of target $N$ is the shortest prefix of that cluster order that holds at least $N$ trainable problems (rungs nested, clusters whole) [:35-40]. `SEED` = first of `p4-0, p4-1, ...` (200 tried) for which all five realised sizes lie in $[0.8N,1.2N]$ [:41-45]; result: `p4-0`, realised sizes 251, 500, 1000, 2000, 4000 for targets 250, 500, 1000, 2000, 4000 and 5,808 for "all" [results/gate15/cells.json].
4. Cells [:72-77]: 36 in all.
   - axis AB (30 cells, ids `A{rung}_K{k}`): 6 rungs {250 (251 problems), 500, 1000, 2000, 4000, all (5,808)} x cap of passing programs $K\in\{1,2,4,8,16\}$, all failing programs of the problem outside the withheld 10%; `modes: ["steps","epochs"]`.
   - axis C (5 cells `Call_C{c}`): all 5,808 problems, all passing programs, cap $c\in\{1,2,4,8,16\}$ failing programs; mode steps only.
   - endpoint (1 cell): all problems, all programs; mode steps only.
5. Diversity measures stored per cell: problems, clusters, effective clusters $=\exp\!\big(-\sum_c p_c\ln p_c\big)$ with $p_c$ the share of the cell's problems in cluster $c$ [:65,69], realised pairs (`pairs_pos` = $V$, `pairs_neg`), clonotypes among the selected passing programs at token 3-gram Jaccard 0.5, 0.7, 0.8 (greedy leaders, `gate3.leaders`) [:50-63]. Defined here: $V$ = `pairs_pos` = total passing programs used in the cell, $N$ = `problems` of the cell. Example values: A250_K4: $N=251$, $V=847$; Aall_K16: $N=5808$, $V=61{,}514$ [results/gate15/gate15_cells.csv].

### 6.2 Gate 16: the 30-cell scaling grid, steps-matched and epochs-matched

Training script: [scripts/gate16/gate16_scaling.py]; job [scripts/gate16/gate16.sbatch] (4 GPUs, one worker each, 36 cells, 3 seeds, 198 runs = $30\cdot2\cdot3+6\cdot3$ [ledger/spend_ledger.csv:38]).

What a run does (`train_cell`, [:403-451]):
- Training set of the cell: `probs = [u for u in RUNGS[rung] if u in pos0]`; `P[u] = capped(pos0[u], kpos)`, `Nn[u] = capped(neg0[u], cneg)`; an assertion checks (problems, passing, failing) against gate 15 [:388-394]. Per step each problem contributes up to $M=4$ positives sampled from `P[u]` and up to 16 failing programs sampled from `Nn[u]` [`sample_problem` :145-160 with `SPEC_ARM`]. So a cap $K<4$ lowers the positives available per step to $K$; $K\ge4$ leaves 4 sampled per step from a larger pool.
- Feature standardisation: for a non-endpoint cell, $\mu,\sigma$ are recomputed from the cell's own problems and programs; the endpoint uses the global statistics [:406-409].
- Batches: `make_batches` shuffles problems and fills batches of at most 128 problems from distinct clusters, batches of fewer than 8 problems are dropped [:133-143]. RNG: `random.Random(seed*1000+7)` (batches), `random.Random(seed*1000+11)` (sampling), `torch.manual_seed(seed)` [:410].
- Held fixed in both modes: recipe, optimiser, lr, weight decay, batch 128, $M=4$, 16 failing programs, evaluation set (1,150 held-out problems, level 3 defined for 1,135 of them: counted in `results/gate16/main/cell_endpoint_s0_steps.npz`), evaluation code.
- **steps mode** (primary, "same optimiser steps"): `total = TOTAL_STEPS = 430`, `eval_at = EVAL_AT = 129` for every cell; epochs of the cell are repeated as often as needed to reach step 129; cosine schedule over 430 steps with 5% warm-up of 430 steps [:21,414,435,438]. Step 129 = epoch 3 of the full set (43 batches per epoch).
- **epochs mode** (sensitivity S3, "same epochs"): `total = EP * nb0 = 10 * nb0`, `eval_at = 3 * nb0`, with `nb0` = batches in one epoch of the cell [:413-414]. Realised: 251 problems -> 2 batches per epoch, 6 steps evaluated of 20 total; 1,000 problems -> 21 of 70; 4,000 -> 90 of 300; 5,808 -> 129 of 430 [results/gate16/main/cell_A250_K4_s0_epochs.json, cell_A1000_K4_s0_epochs.json, cell_A4000_K4_s0_epochs.json, cell_Aall_K4_s0_epochs.json].
  So in epochs mode the number of steps grows with the number of problems; the coefficient of $\ln N$ then measures steps and problems together [docs/packages/P4_scaling/gate16_report.md:65].
- The endpoint cell (steps mode) reproduces the arm `minus_variants` of gate 13: largest absolute difference per problem over seeds 0.000000 [results/gate16/gate16_tables.md line 3].
- Metrics saved per run: level 3 (`l3`), `solved1`, `calls`, specification-test score differences, in-distribution accuracy [:447].
- **Level 3** (matched same-problem accuracy): per held-out problem, over groups of programs sharing (lineage, temperature) with at least one passing and one wrong-answer-failing program, share of (passing, failing) pairs where the passing program scores higher (ties 1/2); mean over groups, then over problems [:335-339; lock/metric_definitions.md:11]. Chance 0.5.
- **Calls / solved at the first call (pool of 8, gate 16 definition)**: for each held-out problem with $\ge8$ candidates (passing + wrong-answer) and a passing one: 200 draws (`NDRAW=200`), each draws 8 distinct candidates, orders them by score with random tie-break (`np.lexsort((r.random(8), -score))`, generator `default_rng(H4("calls|"+uid))`, identical draws for every scorer), `calls` = position of the first passing program (draw skipped from the mean if none), `solved1` = 1 if the first-ranked is passing (0 if none passing among the 8) [:28,343-351]; per-problem mean, then mean over problems. Random reference per draw: $(8+1)/(k_p+1)$ and $k_p/8$ with $k_p$ passing among the 8 [:351]. Not the same as the pool-of-112 estimator of gates 21-23 (§6.4).

### 6.2.1 The three fitted forms (bounds exactly as in the code)

Along the number of problems $N$ of the six rungs, for each cap $K$ [scripts/gate16/gate16_analyse.py:73-75]:

| Form | Equation | Initial values | Bounds on parameters |
|---|---|---|---|
| logarithm | $f(N)=a+b\ln N$ | $a=0.5,\ b=0.05$ | none ($\pm\infty$) |
| saturating exponential | $f(N)=a-b\,e^{-N/c}$ | $a=0.66,\ b=0.1,\ c=1000$ | $a\in[0.5,1.0],\ b\in[0,1],\ c\in[10,10^{5}]$ |
| power law of the error | $f(N)=1-\big(a\,N^{-b}+c\big)$ | $a=1.0,\ b=0.3,\ c=0.3$ | $a\in[0,100],\ b\in[0,3],\ c\in[0,0.5]$ |

`scipy.optimize.curve_fit(..., p0, bounds, maxfev=20000)` [:82]. $y$ = mean over problems of the seed-averaged per-problem level 3 of the steps-mode cell `A{rung}_K{K}`, $x$ = `problems` of the cell (251, 500, 1000, 2000, 4000, 5808) [:86-92].

**Leave-one-rung-out (LORO) error** [:76-85]: for each of the six rungs $j$, fit on the other five, predict rung $j$; error $e_j=|f(x_j;\hat\theta_{-j})-y_j|$ (a failed fit gives NaN and is ignored by `nanmean`); per cap $K$: $\mathrm{LORO}_K=\overline{e_j}$ over the six folds. The reported error is the unweighted mean over the five caps, $\overline{\mathrm{LORO}}=\frac15\sum_{K\in\{1,2,4,8,16\}}\mathrm{LORO}_K$ [:94]. Interval: percentile (2.5, 97.5) over **200** problem-bootstrap resamples (`rng.integers(0,nprob,nprob)` applied to the per-problem seed-averaged level 3 of every rung and cap, recomputing the LORO error each time, then the mean over caps) [:95-103]; paired differences of forms use the same resamples [:104-105]. DISCREPANCY (resamples): this block uses 200 resamples, the other intervals of gate 16 use 1,000 (`NB = 1000` [:10]).
Result (steps): log 0.0037 (0.0027 to 0.0064), saturating 0.0049 (0.0025 to 0.0103), power 0.0032 (0.0024 to 0.0064); differences log - saturating -0.0012 (-0.0061 to 0.0016), log - power 0.0005 (-0.0020 to 0.0026), saturating - power 0.0017 (-0.0017 to 0.0054) [results/gate16/gate16_tables.md]. Fig S5a legend hard-codes 0.37/0.49/0.32 points [figures/supp/figS5.py:29] and re-fits the three forms to the six cap-4 rung means with the same bounds only to draw the curves [figures/supp/figS5.py:28,33-36] (the audited numbers are the LORO errors, not the drawn curves).

### 6.2.2 Joint regression of Fig S5b: $\text{level 3}=a+b\ln V+d\ln N$

[scripts/gate16/gate16_analyse.py:58-71]. Definitions: $V$ = `pairs_pos` of the cell (total passing programs used), $N$ = `problems` of the cell [:61]. Cells = the 30 axis-AB cells present for the mode (6 rungs x 5 caps) [:60]; each cell enters with its three seeds as three separate rows: response $y_{c,s}=\overline{\text{level 3}}_{c,s}$ (mean over problems of the seed-$s$ per-problem level 3), design row $[1,\ln V_c,\ln N_c]$ repeated per seed (90 rows) [:65-68]. Estimator: unweighted ordinary least squares `np.linalg.lstsq` [:68]. Interval: 1,000 bootstrap replicates; each replicate draws one set of problem indices `rng.choice(allp, len(allp))` over all 1,150 held-out problems (the same indices for every cell and seed), recomputes every cell-seed mean with `nanmean`, refits OLS; the interval is the (2.5, 97.5) percentile of the replicate coefficients [:69-71].
Result: steps mode $a=0.574$, $b=0.0042$ (0.0023 to 0.0060), $d=0.0046$ (0.0016 to 0.0077); epochs mode $a=0.417$, $b=-0.0022$ (-0.0036 to -0.0007), $d=0.0297$ (0.0261 to 0.0334) [results/gate16/gate16_tables.md]. Independent re-computation from the cell means of `results/gate16/gate16_cells_results.csv` reproduces the point estimates (steps 0.0042/0.0046, epochs -0.0022/0.0297).
Fig S5b conversion (DERIVED, not separately audited): points per doubling $=100\ln2\times$ slope, interval endpoints scaled by the same factor, computed from the 4-decimal rounded slopes [figures/supp/figS5.py:45-50]; e.g. steps $b\to0.29$ pp, $d\to0.32$ pp per doubling; epochs $b\to-0.15$ pp, $d\to2.06$ pp (my recomputation from the unrounded OLS slopes: 0.294, 0.320, -0.153, 2.062). $d$ is the effect of doubling $N$ at fixed $V$ (diversity at matched volume), $b$ the effect of doubling $V$ at fixed $N$.

Per-cell intervals [scripts/gate16/gate16_analyse.py:32-35,54]: seed-averaged per-problem value, percentile bootstrap over problems with non-NaN level 3 (1,135), 1,000 resamples, `np.random.default_rng(0)` (module-level generator, advanced across calls). DISCREPANCY: the docstring says "the same resample for every cell" [:3] but `boot` draws from the one shared generator `rng` (line 10), so the resamples differ between cells; the same holds for gates 13, 13b, 13c, 17.

### 6.3 Gate 17 (encoder sizes) and Gate 18 (cost)

**Gate 17** [scripts/gate17/gate17_extract.py, gate17_heads.py, gate17_analyse.py; docs/packages/P4_scaling/gate17_report.md:3]. Frozen Qwen2.5-Coder encoders, hidden-state index at the same relative depth (0.64): 1.5B hidden 1,536, layer 18 of 28; 7B (the Lock) hidden 3,584, layer 18 of 28; 32B hidden 5,120, layer 41 of 64. Features: at most 1,024 tokens, no prompt, bf16, hidden state `hs[LAYER]` mean-pooled over tokens without the first [scripts/gate17/gate17_extract.py:3,11,49-50]; the model is truncated to the first `LAYER+1` layers (`model.layers = model.layers[:LAYER+1]`, :30; hidden state of index LAYER is before the final norm). Heads: `gate17_heads.py` is a copy of gate16_scaling.py with `HIDDEN`, `STORED_LAYERS`, `FEATP`, `FEATQ` from the environment [scripts/gate17/gate17_heads.py:2-5,19-20]; same recipe, 129 optimiser steps in a 430-step schedule, 3 seeds, cells A250_K4, A1000_K4, A4000_K4, Aall_K4 and endpoint [results/gate15/cells_gate17.json; scripts/gate17/gate17_analyse.py:25]. The 7B column is the gate 16 result unchanged. "No training" row: cosine of standardised frozen features, scored by worker 0 [gate17_heads.py:457-462]. Intervals: percentile bootstrap over held-out problems, 1,000 resamples, `default_rng(0)` [gate17_analyse.py:8,18-19].
Layer-index pointer for the Lock: `layer: 18`, `LAYERS = [10,14,18,22]` stored in gate 8 [lock/recipe.json; scripts/gate16/gate16_scaling.py:25,59].

**Gate 18** [scripts/gate18/gate18_cost.py, gate18_analyse.py; docs/packages/P4_scaling/gate18_report.md]. CPU only. Cost of a cell in billed GPU-seconds:
$$C_{\text{cell}}=\underbrace{N\cdot c_{\text{data}}}_{\text{data creation}}+\underbrace{T_{\text{tok}}\cdot r_{\text{enc}}}_{\text{extraction}}+\underbrace{t_{\text{heads}}}_{\text{mean }t\_train\_s\ \text{of 3 seeds}},\qquad c_{\text{data}}=\frac{(618.8+39.5)\cdot3600}{11{,}065}=214.2\ \text{GPU-s per problem}$$
[gate18_analyse.py:12,22; the 618.8 (generation) and 39.5 (verification) billed GPU-hours are the ledger rows [ledger/spend_ledger.csv:7-8]]. $T_{\text{tok}}$ = tokens of the cell's training statements and selected programs (the gate 15 selection rules, programs truncated at 1,024 tokens) [gate18_cost.py:31-44]. Rates $r_{\text{enc}}$ (GPU-s per token, from the extraction logs): 1.5B $5.72\times10^{-6}$, 32B $8.85\times10^{-5}$, 7B $2.095\times10^{-5}$ = 19/28 of the full-depth rate $3.088\times10^{-5}$ of gate 8 (flagged as an estimate, because gate 8 ran all 28 layers) [gate18_cost.py:45-56; results/gate18/cost_model.json]. Data creation is 99.83% to 99.86% of the cost [results/gate18/gate18_tables.md].
Log-linear trend (all 30 AB cells, 7B): OLS of level 3 on $\ln(\text{total GPU-s})$ gives level 3 $=0.531+0.0089\ln(\text{cost in GPU-s})$, i.e. $+0.0062$ per doubling of cost [gate18_analyse.py:66-67; verified: my OLS on `results/gate18/cost_curve.csv` gives 0.5310, 0.00891, 0.00618]. This is "a regression for orientation" because cost is nearly proportional to $N$ [gate18_tables.md]; no interval is computed for it. The "diversity" second reading (clusters, effective clusters, clonotypes in place of $N$) uses the same bootstrap and a leave-one-cell-out error [gate18_analyse.py:95-131].

### 6.4 Gates 19-22: virtual screening

### 6.4.1 Pools (gate 19) [scripts/gate19/gate19_prep.py]

- Pool problems: held-out problems of split v2 with at least one correct program among their 112 programs: 1,150 problems, 128,800 programs [:3,21-22].
- Nested pools: `pool_p[u] = sorted(ks, key=lambda k: H("p5pool|" + k))`, with `H` = blake2b `digest_size=4` and `k` the program key `uid|lineage|draw` [:12,21]. A pool of size $N$ is the first $N$ programs; $N\in\{8,16,32,64,112\}$ (`SIZES` [scripts/gate21/p5_common.py:4]). The pools are nested. The ceiling at $N$ = share of the 1,861 held-out problems whose pool of $N$ holds a correct program: 0.364 (677), 0.450, 0.520, 0.575, 0.618 (1,150) [docs/packages/P5_screening/P5_PACKAGE.md:122; results/gate21/gate21_tables.md]. Mean base rate at 112: 22.38 correct programs per pool = 0.1998 [results/gate21/gate21_summary.json].
- Visible examples (rule A): `a = [i for i,t in enumerate(ts) if not t["src"].startswith("strengthened")][:2]`, i.e. the first two tests of the suite in stored order, excluding strengthened tests; rule B (second variant): tests with `src == "public_tests"`, at most two [:39]. A program passes the visible examples iff it passes every test of the set [DEFINITIONS.md]. Rule B exists for 802 of the 1,150 problems and is weaker than A on 317 of them [DEFINITIONS.md, disclosures]. Fig S6/S7 "2 sample tests" and "visible examples" = rule A.
- Non-cognate decoys: 20 programs per problem from the pools of other held-out problems in other clusters, excluding gate 7 hidden-positive pairs, ordered by `H("p5dec|%s|%s" % (u, key))` [:49-56]. Shuffled decoy: the first correct program of the pool with tokens shuffled (`random.Random(H(u+"p5shuf"))`) [:58-66].
- codeTLM score: heads `heads_full_s{0,1,2}_e3.pt` (Lock, arm full, epoch 3); score = dot product of the two normalised 512-vectors, program vector held in float16 [scripts/gate19/gate19_score_tlm.py:46-52]. Headline = seed 0 [DEFINITIONS.md, disclosures: with the mean of 3 seeds: 4.74 calls and 0.566 solved at the first call vs 4.82 and 0.562 for seed 0]. Control with the statement of another problem: `wrong[u] = argmin_{v in other cluster} H4("p5wrong|u|v")` [:14-15].

### 6.4.2 Selectors and metrics (gate 21) [scripts/gate21/gate21_analyse.py, p5_common.py]

- Selector = ordering of the $N$ programs of a pool. Random order is exact. For a pool with $c$ correct programs: expected position of the first correct program $\mathbb E[\text{first}]=\frac{N+1}{c+1}$ and $\Pr[\text{one of the first }k\text{ is correct}]=1-\binom{N-c}{k}/\binom{N}{k}$ [p5_common.py:34-35]. All other selectors: empirical average over $D=200$ tie-break draws; one matrix `jit = default_rng(1000+N).random((200, N))` shared by all selectors and all problems (not drawn per problem) [gate21_analyse.py:9,17; DEFINITIONS.md disclosure].
- Position of the first correct program (`first_pos`, [p5_common.py:36-45]): primary key = group rank of $-$score (equal scores form one group), key $=2\cdot\text{group}+\text{jitter}$; if a secondary score is given, key $=2\cdot\text{group}\cdot(N+1)+\text{rank}_{\text{secondary}}+0.5\cdot\text{jitter}$; stable argsort; position = index of the first correct program + 1, for each of the 200 draws.
- Per problem with $c>0$ correct programs among the first $N$: $\text{calls}=\frac1{200}\sum_{d}\text{pos}_d$; $\text{solved}@k=\frac1{200}\sum_d\mathbf 1[\text{pos}_d\le k]$; "solved at the first call" = solved@1; "top-$k$ share" (Fig S6a "problems with a verified binder in top $k$") = mean over the problems of solved@$k$ [gate21_analyse.py:19-38,42]. Aggregation is the mean over the problems that have a correct program in the pool of size $N$ (the denominator is conditional; Fig 6 source data also gives the unconditional value = value $\times1150/1861$ [figures/P5/fig6.py:113]). Calls for a hit rate $h$: the smallest $k$ with mean solved@$k\ge h$ [gate21_analyse.py:52-59].
- Selectors [gate21_analyse.py:20-32]: `oracle` (correct first), `onebody_llr/cond/pertoken` ($\text{cond}-\text{unc}$, $\text{cond}$, $\text{cond}/n_{\text{tokens}}$), `tlm_s0/s1/s2`, `tlm_wrong_statement_s0`, `visible_A`, `visible_B` (all programs score 0 if the problem has no rule-B tests), `agreement`, `cascade`, `tlm_behind_cascade`, `tlm_prefilter_then_cascade`.
- **Execution agreement (output consensus), exact implementation**:
  1. Inputs per problem: the two visible tests of rule A (with expected outputs) plus generated inputs: integer perturbations of the visible inputs of rule A made by `candidates(tests, rnd, CAND=60)` copied verbatim from `scripts/gate1/strengthen.py` [scripts/gate20/gate20_run.py:14-35]: source inputs are the rule-A inputs (1 to 20,000 characters); integers matched by `(?<![\d.])-?\d{1,18}(?![\d.])`; an input needs at least two integers; operation drawn uniformly from {add one of $-3,-2,-1,1,2,3$ to a random integer other than the first; swap two integers on a line with at least two; replace a non-first integer by the maximum of the non-first integers}; new inputs must differ from the visible ones and from each other; up to $3\times60$ attempts to keep 60; the first 20 are used, seed `random.Random(H(uid + "p5gen"))` [gate20_run.py:44]. No reference accepts these inputs, so no expected output exists. 849 of 1,150 problems have 20, 192 have none, 109 have 6 to 18 [docs/packages/P5_screening/gate20_report.md].
  2. Execution: every program of the pools (128,800), the 23,000 decoys and 1,150 shuffled decoys run in the sandbox [gate20_run.py:59-79]; each test runs in a forked process with the problem's time limit; verdict letters `p,w,r,t`, and for each test the hash `blake2b(" ".join(stdout.split()).encode(), digest_size=6).hexdigest()`; error or timeout gives hash `""` [scripts/sandbox/verify_fast.py:50-83; gate20_run.py:77 passes `True` as `hashes`]. Output tokens are whitespace-split, so formatting differences vanish.
  3. Number of generated inputs actually used: 10 (first 10 of 20). The calibration projected 8.55 billed GPU-h for 20 inputs against a budget of 3.5, so the run fell back to `n_gen_used = 10` [results/gate20/meta.json; gate20_run.py:80-87]. DISCREPANCY: Fig S6 docstring says "the visible and 20 generated inputs" [figures/supp/figS6.py:4] but the analysis used the visible examples and the first 10 (`ngen = meta["n_gen_used"] = 10`, [p5_common.py:9; gate21_analyse.py:12 prints it]; 949 problems 10 inputs, 192 none, 9 with 6 to 8 [gate20_report.md]).
  4. Equivalence classes: the key of a program is the tuple $h=(h_{\text{vis}_1},h_{\text{vis}_2},h_{\text{gen}_1},\dots,h_{\text{gen}_{n}})$ (rule-A visible tests, then generated inputs; the extra rule-B tests are excluded) [p5_common.py:22-24]. Programs with equal tuples form a class. Only programs among the first $N$ of the pool count.
  5. Score and ordering: `cluster_size` of a program = size of its class among the first $N$ programs; classes whose tuple is all `""` (error on every input) get $-1$ [p5_common.py:29-33]. Programs are ordered by class size descending, i.e. the plurality class first, then smaller classes (this is a full ordering by plurality, not a binary majority vote); ties in class size and the order inside a class are broken by the shared random jitter [`first_pos`].
  6. Cascade: $\text{pa}_j=\mathbf 1[\text{program } j \text{ passes the visible examples}]$; score $=1000\,\text{pa}_j+s_j$ where $s_j$ is the class size computed within the programs of the same visible-pass status (all-error $-1$) [gate21_analyse.py:28]; TLM behind the cascade: same score, with the codeTLM score (seed 0) as secondary key inside each cascade group [:29]; `tlm_prefilter_then_cascade`: the top `N // 2` programs by codeTLM score are placed first, ordered by the cascade, the rest follow in cascade order [:30-32] (disclosed as an extra selector, DEFINITIONS.md).
  7. How codeTLM breaks ties: ties of continuous cosine scores are exact-equal only rarely; they fall under the random jitter. codeTLM is used as the explicit tie-breaker only in `tlm_behind_cascade` and in the judge arms "ties by TLM" (§6.5).
- Fold-enrichment of a selector $=\overline{\text{solved}@k}_{\text{selector}}/\overline{\text{solved}@k}_{\text{random}}$, interval from a ratio-of-means bootstrap over problems [gate21_analyse.py:65].
- Intervals of Fig 6: [p5_common.py:49-51] `boot_mean`: mean over problems and (2.5, 97.5) percentiles of the mean over 1,000 problem resamples, drawn from one `default_rng(0)` created at [gate21_analyse.py:9] and advanced across rows.

### 6.4.3 Bayes constant-likelihood-ratio projection [gate21_analyse.py:72-85]

For a filter that keeps the top fraction $q$ of the pool of 112 by the codeTLM score (seed 0): $k=\max(1,\mathrm{round}(112q))$ programs kept per problem [:80]; pooled over problems $\mathrm{TPR}=\frac{\#\text{correct kept}}{\#\text{correct}}$, $\mathrm{FPR}=\frac{\#\text{failing kept}}{\#\text{failing}}$, $\mathrm{LR}^+=\mathrm{TPR}/\mathrm{FPR}$ [:82]. Verifier calls per correct program found at base rate $p$, when only programs that pass the filter are verified:
$$\frac{\text{kept}}{\text{correct kept}}=\frac{p\,\mathrm{TPR}+(1-p)\,\mathrm{FPR}}{p\,\mathrm{TPR}}=1+\frac{1-p}{p\cdot\mathrm{LR}^+},\qquad\text{random order: }1/p$$
[:83; same formula in figures/supp/figS6.py:4 docstring]. The constancy of $\mathrm{LR}^+$ at lower base rates is a labelled assumption [gate21_tables.md header]. For $q=0.05$: TPR 0.1473, FPR 0.0302, $\mathrm{LR}^+=4.883$; calls per correct 1.82, 4.89, 21.3, 205.6 at $p=0.2,0.05,0.01,0.001$ (random 5, 20, 100, 1,000) [results/gate21/gate21_summary.json `projection[0]`; gate21_tables.md]. Only $p=0.2$ is a measured base rate (22.38/112).
DISCREPANCY (small): gate 21 keeps `round(0.05*112)=6` programs (5.36%) and gets $\mathrm{LR}^+=4.88$ (Fig 6, Fig S6b); gate 22 keeps the fractional quota $0.05\cdot112=5.6$ programs and gets 4.90 (Fig 7b dotted line "4.9") [gate22_analyse.py:42-44; figures/P5/fig7.py:70].

### 6.4.4 Independent-product likelihood ratio and "observed over predicted" (gate 22) [scripts/gate22/gate22_analyse.py]

- A filter keeps the top fraction $q\in\{0.05,0.1,0.2,0.3,0.5\}$ of the pool of 112 by its score; boundary ties are kept with the fraction that fills the quota (`member`, :42-44). Scores: `tlm` = seed 0, `onebody` = llr, `agreement` = class size, `visible` = rule A pass (membership = pass indicator, only q = 0.05 reported) [:13,47].
- $\mathrm{LR}=\frac{\sum_u\sum_j M_{uj}\mathbf 1[\text{correct}]/\sum\text{correct}}{\sum_u\sum_j M_{uj}\mathbf 1[\text{failing}]/\sum\text{failing}}$ pooled over the 1,150 problems; interval = percentile (2.5, 97.5) of the same ratio over 1,000 problem resamples (`default_rng(0)`, ratio of resampled pooled sums) [:48-51].
- Combination keeps a program only if both filters keep it ($M_aM_b$); predicted $\mathrm{LR}_{\text{pred}}=\mathrm{LR}_a\cdot\mathrm{LR}_b$ (independence of the two filters conditional on failing: product of the individual ratios); "observed over predicted" $=\mathrm{LR}_{ab}/(\mathrm{LR}_a\mathrm{LR}_b)$ [:56-60]. Heterogeneity: same ratio per tercile of problem base rate at $q=0.2$ for codeTLM + agreement [:62-68].
- Rank correlation among failing programs of a problem: Spearman of two scores, median over problems with $\ge5$ failing programs and non-constant scores, interquartile range reported [:15-25].
- Observed numbers at $q=0.05$: codeTLM 4.90, agreement 4.08, 1-body 1.53, visible examples 12.32; codeTLM + agreement predicted 19.99, observed 11.86 (10.10 to 14.28), ratio 0.59; codeTLM + 1-body 7.47 vs 4.67 (0.63); codeTLM + visible 60.34 vs 23.98 (0.40); agreement + 1-body 6.22 vs 5.68 (0.91); agreement + visible 50.27 vs 18.07 (0.36) [results/gate22/gate22_tables.md].

### 6.5 Gate 23: LLM judges and the codeTLM cascade

### 6.5.1 Models, effort, API settings

- Judges (the only three that were run): `claude-sonnet-5-5` ("Sonnet 5.5"), `claude-opus-5-5` ("Opus 5.5"), `claude-fable-5-2` ("Fable 5.2") [scripts/gate23/gate23_judge.py:5; GATE23_DEFINITIONS.md]. RESOLVED (author-confirmed 2 December 2026): there was no Haiku 5.5 judge, so the absence below is correct and not an open question. Searched `rg -i haiku` over the repository: `claude-haiku-5-5` appears only as one of four generators in the gate 30 calibration of P8 (code generation, not judging) [scripts/gate30/gate30_calib_verify.sbatch:15; docs/packages/P8_recursive_sdml/gate30_report.md:15]. Haiku 5.5 was not used in gates 23-24.
- Call: Message Batches API, `max_tokens: 16000`, `system` = prompt below, `output_config: {"effort": "low"}` for arm A (all 112 programs of the 300 problems, plus the unrelated-problem control) and `{"effort": "high"}` for arm B (first 16 programs of the 300 problems) [gate23_judge.py:38-40; arms 19-27]. No sampling parameters (not accepted by these models), no fallback model, default adaptive thinking (`display` omitted), `anthropic.Anthropic(max_retries=4)`, chunks of 8,000 requests per batch (`CH = 8000`) [gate23_judge.py:32-33; GATE23_DEFINITIONS.md "Arms"]. NOT FOUND IN CODE: any `temperature`, `top_p`, `thinking` field (searched `rg -n "temperature|thinking" scripts/gate23`); the payloads sent are not stored (disclosure in GATE23_DEFINITIONS.md).
- Number of requests: per judge 44,800 at low (300 x 112 = 33,600 true + 100 x 112 = 11,200 control) + 4,800 at high (300 x 16) = 49,600; three judges 148,800 [gate23_judge.py:20-27; results/gate23/gate23_tables.md "44800 calls", "4800 calls"]. Calibration: 96 requests per judge and arm (first 6 control problems x first 16 programs), Opus and Fable only [gate23_judge.py:5-6,16-18; docs/packages/P5_screening/gate23_calibration.md].

### 6.5.2 The judge prompt (verbatim, identical in every arm)

System [scripts/gate23/gate23_judge.py:12-13]:
> You judge whether a Python program is a correct solution to a programming problem. You cannot run the program. Think about the problem and the program, then answer with the line SCORE: <integer from 0 to 100>, your estimate of the probability that the program passes every hidden test of the problem. Write nothing else.

User [gate23_judge.py:14]: `"Problem:\n\n<problem>\n%s\n</problem>\n\nProgram:\n\n<program>\n%s\n</program>"` with the statement and the program code. One program per request (pointwise).

### 6.5.3 Sample, parsing, selectors, intervals, cost

- Sample: the 300 pool problems with the smallest `H4("p5judge|" + uid)`; control subset = first 100 of the sample; wrong statement of a control problem = the problem of another cluster with the smallest `H4("p5wrong|uid|other uid")` over all 1,150 pool problems (same pairing as the codeTLM control) [scripts/gate23/gate23_sample.py:3,10-11]. 112 programs per problem in pool order [:5].
- Parsing [scripts/gate23/gate23_analyse.py:19-22]: concatenated text blocks of the response (thinking excluded); regex `SCORE:\s*(\d+)` on the last line; if none, search the whole text; last match, capped at 100: `min(100, int(m[-1]))`. Unparseable, refused (`stop_reason refusal`, no text) or errored requests get $-1$ and rank last (13 Sonnet, 1 Opus, 48 Fable at low effort = 62) [gate23_tables.md; GATE23_DEFINITIONS.md].
- Selectors on the same problems and pools [gate23_analyse.py:45-55]: judge alone (order by score, ties random); judge, ties by codeTLM (seed 0 score as secondary key); codeTLM top-$k$ then judge for $k=8,16,32,64$: scores of the programs outside the codeTLM top $k$ are set to $-2$ (`m = np.full(N,-2.0); m[top]=M[i][top]`) so they follow all judged programs, ordered by judge score (ties random, or by codeTLM in the "ties by TLM" variant); judge calls = $k$ for that selector (the pool size $N$ for judge alone); codeTLM alone as context. Tie-break draws: `JIT = {N: default_rng(0).random((200, N)) for N in (16, 112)}` [:12].
- Metrics: solved at the first call = share of the 200 draws whose first-ranked program is correct, mean over problems with a correct program among the first $N$ (300 for the pool of 112, 222 for the pool of 16); "verifier calls to the first correct" = mean first position [:26-32,41-42].
- Paired change and its interval: $\Delta_i=\text{solved}@1_i(\text{selector})-\text{solved}@1_i(\text{judge alone})$; reported mean over problems and the (2.5, 97.5) percentiles of the 1,000 bootstrap means over problems, `bidx = default_rng(0).integers(0, n_problems, (1000, n_problems))`, re-created for each (model, arm), shared by the selectors within it [:60,66]. No interval of the absolute value. No adjustment for multiple intervals [GATE23_DEFINITIONS.md disclosures].
- Unrelated-problem control (first 100 problems, effort low): solved@1 with the true statement vs another problem's statement, using `first_pos` with a fixed jitter [:79-87]. Within-problem AUC: rank-based Mann-Whitney per problem [:33-35].
- Cost model: standard prices (USD per million input, output tokens) Sonnet (2, 10), Opus (4, 20), Fable (8, 40) [gate23_analyse.py:8]; batch price = half; measured spend $=\frac{(\text{tokens}_{in}\,p_{in}+\text{tokens}_{out}\,p_{out})}{10^{6}\cdot2}$; per-call batch price $\frac12(\overline{\text{in}}\,p_{in}+\overline{\text{out}}\,p_{out})/10^{6}$ [:43-44]; judge cost per problem $=\text{judge calls}\times$ per-call price; total per problem $=\text{judge cost}+\overline{\text{verifier calls}}\times p_{\text{verifier}}$ with $p_{\text{verifier}}\in\{0.001,0.01,0.1,1,10\}$ USD (a labelled parameter, nothing is claimed about verifier cost) [:37,67-68]. Ledger: calibration 2.60 USD; full run 674.13 USD (Sonnet 111.56, Opus 189.27, Fable 373.30; cumulative 676.73) [ledger/spend_ledger.csv:46-47]. Budget rule of 575 USD was exceeded by expert decision [GATE23_DEFINITIONS.md; ledger note].
- Gate 23 pairwise Spearman (Fig 7a): seven selectors, Spearman among failing programs per problem (at least 5 failing programs, non-constant), median over problems, quartiles, and a bootstrap 95% interval of the median over 1,000 problem resamples with `default_rng(0)` re-created per pair [scripts/gate23/gate23_pairwise.py:23-34].

### 6.5.4 Gate 24

DISCREPANCY: gate 24 is not a judge cascade. It is the P6 CPU inventory of the neighbour panel (gate 7) and the single-token scan (gate 4) by held-out/training side, counts only, no score [scripts/gate24/gate24_inventory.py:2-4; ledger/spend_ledger.csv:48 (0.01 GPU-h)]. No judge call exists in gate 24.

### 6.6 Verified numbers (§6)

| Quantity | Value | Pointer |
|---|---|---|
| Rungs (problems) | 251, 500, 1000, 2000, 4000, 5808 | results/gate15/cells.json |
| Cells / runs | 36 cells (30 AB + 5 C + endpoint), 198 runs | results/gate15/gate15_cells.csv; ledger:38 |
| Level 3, A250_K4 / Aall_K4 (steps) | 0.624 (0.612 to 0.636) / 0.652 (0.640 to 0.664) | results/gate16/gate16_tables.md |
| Level 3, A250_K4 (epochs, 6 steps) | 0.564 | same |
| Level 3 endpoint | 0.651 (0.638 to 0.664) | same |
| b, d steps | 0.0042 (0.0023 to 0.0060); 0.0046 (0.0016 to 0.0077) | same |
| b, d epochs | -0.0022 (-0.0036 to -0.0007); 0.0297 (0.0261 to 0.0334) | same |
| LORO log / sat / power | 0.0037 / 0.0049 / 0.0032 | same |
| Encoders level 3 at 5,808 (cap 4) | 1.5B 0.620; 7B 0.652; 32B 0.640 | results/gate17/gate17_tables.md |
| Encoders at 251 problems | 0.592; 0.624; 0.608 | same |
| Cost, 251 to 5,808 problems (cap 4) | 15.0 to 346.1 billed GPU-h; data creation 99.83% | results/gate18/gate18_tables.md |
| Cost trend | 0.531 + 0.0089 ln(GPU-s); +0.0062 per doubling | same |
| Pool 112 ceiling | 1,150/1,861 = 0.618 | results/gate21/gate21_tables.md |
| Pool 112: random / codeTLM s0 / visible A / agreement / cascade / codeTLM behind cascade (solved@1) | 0.200 / 0.562 / 0.729 / 0.505 / 0.793 / 0.838 | same |
| Pool 112 calls to first correct: random / codeTLM s0 | 15.465 / 4.823 | same |
| $q=0.05$ TPR, FPR, LR+ | 0.147, 0.030, 4.88 (author's 0.147/0.030 = 4.88 confirmed: 0.1473/0.0302 = 4.883) | gate21_summary.json |
| Judge alone / ties by codeTLM (solved@1, 300 problems, low) | Sonnet 0.836 to 0.863 (+0.027, +0.012 to +0.045); Opus 0.845 to 0.853 (+0.009, -0.007 to +0.023); Fable 0.872 to 0.873 (+0.001, -0.017 to +0.018) | results/gate23/gate23_tables.md |
| codeTLM top 64 then judge, ties by codeTLM | Sonnet 0.863 (+0.027, +0.002 to +0.051); Opus 0.867 (+0.022, -0.001 to +0.046); Fable 0.867 (-0.006, -0.028 to +0.013) | same |
| Spend per arm (low) | Sonnet 98.86, Opus 164.73, Fable 334.02 USD; high: 12.71, 24.54, 39.28 | same |
| Pairwise sample | 300 of 1,150 (smallest `p5judge` hash); control = first 100 | gate23_sample.py:10 |

Unverifiable / not in the repository: the model identity recorded by the service and the batch end logs [GATE23_DEFINITIONS.md disclosures]; the original $574/$287 forecast (cannot be reconstructed); the 7B extraction rate is an estimate (19/28 scaling); the external Qwen token count used in Fig 9c is not part of this part.

---



Repo root: `codeTLM/` (all paths below are relative to it). Verified by reading the code and by instantiating the model on CPU (torch present; `KMP_DUPLICATE_LIB_OK=TRUE` needed on the Mac). Numbers quoted in the request are the author's expectations; each is marked CONFIRMED, DISCREPANCY or NOT FOUND IN CODE. Terminology: `problem`, `unrelated problem`, `codeTLM decoder`, `Qwen-7B (1-body)`; code identifiers appear only in backticks.

Provenance conventions. `[scripts/gate29/gate29_model.py:5]` = file:line. "P7" = gates 28-29 (split v2); "P8" = gates 30-31 (split v3). Two code copies of the model exist and are identical at default dimensions: `scripts/gate29/gate29_model.py` (constants hard-coded) and `scripts/gate31/p8_dec_model.py` (constants read from the environment `DEC_D`, `DEC_NH`, `DEC_FF`, `DEC_NL`, default 512, 8, 2048, 4) [scripts/gate31/p8_dec_model.py:7-8]. `diff` of the two files shows only the docstring, the `import os` line and the dimension line differ. `diff` of `scripts/gate31/p8_dec_train.py` against `scripts/gate29/gate29_train.py` shows one differing line, the import (`p8_dec_model` versus `gate29_model`) [scripts/gate31/p8_dec_train.py:7].

---

## §7 Generative codeTLM cross-attention decoder and FLOPs accounting (P7/P8: gates 28-31, audit A5)

### 7.1 Architecture (exact)

Module definitions [scripts/gate29/gate29_model.py:5-28], identical in [scripts/gate31/p8_dec_model.py:6-31].

Global constants: $V=16000$ (vocabulary), $L_{\max}=512$ (`MAXLEN`, program positions), $M_{\max}=1024$ (`MAXMEM`, problem-token positions), $D_{\rm in}=3584$ (`DIN`, Qwen2.5-Coder-7B hidden size). Per-size: $D$ (model dimension), $H$ (heads), $F$ (feed-forward width), $L$ (layers, `NL`). Head dimension $D/H=64$ in all three sizes.

| Property | Value | Pointer |
|---|---|---|
| Type | autoregressive, pre-norm Transformer decoder, causal self-attention + cross-attention + FFN in every block, trained from random initialisation | [gate29_model.py:1-2, 6-15] |
| Layers $L$, heads $H$, $D$, $F$ (default, "27.6M") | 4, 8, 512, 2048 | [gate29_model.py:5] |
| Small ("7.5M") | $L=2$, $D=256$, $H=4$, $F=1024$ | [scripts/gate31/loop/scaling_size.sbatch:19] |
| Large ("92M") | $L=8$, $D=768$, $H=12$, $F=3072$ | [scripts/gate31/loop/scaling_size.sbatch:19] |
| Dropout | 0.1 (embedding sum; each residual branch; inside both scaled-dot-product attentions via `dropout_p=0.1 if s.training else 0.0`); 0 at evaluation and in `sample` | [gate29_model.py:9, 12-14, 18, 26] |
| Positional embeddings | learned absolute `nn.Embedding(512, D)` for program tokens; learned absolute `nn.Embedding(1024, D)` for problem-token memory ("mempos"); no RoPE/ALiBi | [gate29_model.py:18, 23, 26] |
| Normalisation | `nn.LayerNorm(D)` (default eps 1e-5), pre-norm: `n1` before self-attention, `n2` before cross-attention, `n3` before FFN, final `nf` after the last block | [gate29_model.py:8-9, 18] |
| Activation | `nn.GELU()` (exact erf form, PyTorch default) in `ff = Linear(D,F) - GELU - Linear(F,D)` | [gate29_model.py:9] |
| Tied embeddings | YES: logits are `Fn.linear(s.nf(x), s.emb.weight)`, no output matrix, no output bias | [gate29_model.py:28] |
| Self-attention | one fused `qkv = Linear(D, 3D)`, `scaled_dot_product_attention(..., is_causal=True)`, output projection `o1 = Linear(D,D)` | [gate29_model.py:8, 12-13] |
| Cross-attention | query `q2 = Linear(D,D)` from the pre-normed decoder state; keys and values `kv2 = Linear(D, 2D)` applied to the shared memory `mem` (separate `kv2` per block); boolean mask `(B,1,1,M)` hides padded problem tokens; output projection `o2` | [gate29_model.py:8, 13-14, 25] |
| Memory (problem features) | frozen Qwen2.5-Coder-7B hidden states, standardised, linearly projected $3584\to512$ (one shared `memproj = Linear(3584, D)`) plus learned memory-position embedding; NO layer norm on memory before `kv2` | [gate29_model.py:18, 21-23] |
| Buffers (not parameters) | `mu`, `sd` of shape (3584,), per-feature mean and std stored in the state dict | [gate29_model.py:19] |
| Initialisation | `emb`, `pos`, `mempos`: $\mathcal N(0, 0.02^2)$; all `Linear`/`LayerNorm`: PyTorch default | [gate29_model.py:20] |
| Problem-feature extractor | `Qwen/Qwen2.5-Coder-7B` frozen, bf16, `hidden_states[18]` (i.e. the output of layer 18 of 28), at most `MAXTOK=1024` tokens of the problem text, first token dropped (large outlier state), stored float16, shape $(M_p, 3584)$ with $M_p=\min(\text{tokens},1024)-1\le 1023$; problem text only (no prompt template) | [scripts/gate29/gate29_featurize.py:8-10, 25-26] |
| Feature standardisation | $\tilde h=\mathrm{clip}\big((h-\mu)/\sigma,-10,10\big)$; $\mu,\sigma$ = mean and std over 200,000 feature tokens drawn at random (`torch.randint`) from the GPU-resident features of all problems that have a program entry (includes validation problems, no held-out problem), `sd.clamp(min=1e-3)`; sample drawn BEFORE `torch.manual_seed(seed)` so seed does not control it; stored in each checkpoint | [scripts/gate29/gate29_train.py:16-17; gate29_model.py:23; DEFINITIONS_DECODER_A.md:58] |
| Program tokenizer | byte-level BPE (HuggingFace `tokenizers`), `vocab_size=16000`, special tokens `<pad>`=0, `<bos>`=1, `<eos>`=2, `min_frequency=2`, `ByteLevel(add_prefix_space=False)`, fitted on the training passing programs outside the validation clusters; encoded as `[BOS]+ids+[EOS]` as `uint16`; programs with `len(ids)+2 > 512` are dropped | [scripts/gate29/gate29_prep.py:27-34; audit/A4/items_P7.md P7-SA-3] |
| Max problem tokens | 1023 (1024 tokenizer limit minus the dropped first token); `MAXMEM=1024` positions | [gate29_featurize.py:8, 11; gate29_model.py:5] |
| Max program tokens | 512 including `<bos>` and `<eos>` (training filter); generation emits at most 511 tokens after `<bos>` (`range(maxlen-1)`) | [gate29_prep.py:33; gate29_model.py:36] |
| Tokenizer of the frozen encoder | Qwen2.5-Coder tokenizer (`AutoTokenizer.from_pretrained("Qwen/Qwen2.5-Coder-7B")`), vocabulary not stated in code (not read from the file) | [gate29_featurize.py:9] |

Forward pass (training), with $B$ programs, $T\le512$ tokens, $M$ problem tokens (padded to the batch maximum):

$$m_i=\mathrm{clip}\!\Big(\tfrac{h_i-\mu}{\sigma},-10,10\Big)W_{\rm mem}+b_{\rm mem}+e^{\rm mem}_i,\quad i=1..M;\qquad x^{(0)}_t=\mathrm{Drop}\big(E[y_t]+e^{\rm pos}_t\big)$$
$$x\leftarrow x+\mathrm{Drop}\big(\mathrm{SelfAttn}_{\rm causal}(\mathrm{LN}_1x)\big);\ \ x\leftarrow x+\mathrm{Drop}\big(\mathrm{CrossAttn}(\mathrm{LN}_2x;\ m)\big);\ \ x\leftarrow x+\mathrm{Drop}\big(\mathrm{FFN}(\mathrm{LN}_3x)\big)$$
$$\text{logits}_t=\mathrm{LN}_f(x^{(L)}_t)\,E^{\top}\in\mathbb R^{16000}$$

Tensor shapes: `ids (B,T)`; `feats (B,M,3584)` float16; `mem_len (B,)`; `mem (B,M,D)`; `mask (B,1,1,M)`; training input `ids[:, :-1]`, logits `(B,T-1,16000)`, target `ids[:, 1:]` [gate29_model.py:24-28; gate29_train.py:38-39]. Heads: `x.view(b,t,H,D/H).transpose(1,2)` [gate29_model.py:10].

### 7.2 Parameter counts: computed on CPU and arithmetic

Method: `DEC_NL/DEC_D/DEC_NH/DEC_FF=... python3` instantiating `p8_dec_model.DecoderA()` and `sum(p.numel() for p in parameters())` (buffers excluded). Results: **7,514,368; 27,631,104; 91,836,672** (the values `p8_scaling_size.py` uses as `NP` [scripts/gate31/p8_scaling_size.py:10]; audit A5 reproduced the same [audit/A5/report.md:186]).

Closed form. Per block: self-attention $4D^2+4D$; cross-attention $4D^2+4D$ ($q$: $D^2+D$; $kv$: $2D^2+2D$; $o$: $D^2+D$); FFN $2DF+F+D$; three LayerNorms $6D$. Block total $8D^2+2DF+F+15D$. Outside blocks: $VD+L_{\max}D+M_{\max}D+(D_{\rm in}D+D)+2D$.
$$N(L,D,F)=VD+(L_{\max}+M_{\max})D+D_{\rm in}D+3D+L\,(8D^2+2DF+F+15D).$$

Arithmetic table for the 27.6M model (V=16000, D=512, F=2048, L=4):

| Component | Formula | Parameters |
|---|---|---|
| Token embedding (tied with output) | $16000\times512$ | 8,192,000 |
| Program position embedding | $512\times512$ | 262,144 |
| Problem-token position embedding (`mempos`) | $1024\times512$ | 524,288 |
| Memory projection `memproj` | $3584\times512+512$ | 1,835,520 |
| Final LayerNorm `nf` | $2\times512$ | 1,024 |
| Per block: LN1, LN2, LN3 | $3\times1024$ | 3,072 |
| Per block: self-attention `qkv` | $512\times1536+1536$ | 787,968 |
| Per block: self-attention `o1` | $512\times512+512$ | 262,656 |
| Per block: cross-attention `q2` | $512\times512+512$ | 262,656 |
| Per block: cross-attention `kv2` | $512\times1024+1024$ | 525,312 |
| Per block: cross-attention `o2` | $512\times512+512$ | 262,656 |
| Per block: FFN (`Linear(512,2048)` 1,050,624 + `Linear(2048,512)` 1,049,088) | | 2,099,712 |
| **Per block total** | | **4,204,032** |
| 4 blocks | $4\times4{,}204{,}032$ | 16,816,128 |
| **Total** | $8{,}192{,}000+262{,}144+524{,}288+1{,}835{,}520+1{,}024+16{,}816{,}128$ | **27,631,104** (CONFIRMED) |

Same table for the other sizes (computed from the code, instantiated on CPU):

| Size | $L,D,H,F$ | Token emb. | Positions (prog + mem) | `memproj` | Block total | All blocks | Total |
|---|---|---|---|---|---|---|---|
| small "7.5M" | 2, 256, 4, 1024 | 4,096,000 | 131,072 + 262,144 | 917,760 | 1,053,440 | 2,106,880 | **7,514,368** |
| mid "27.6M" | 4, 512, 8, 2048 | 8,192,000 | 262,144 + 524,288 | 1,835,520 | 4,204,032 | 16,816,128 | **27,631,104** |
| large "92M" | 8, 768, 12, 3072 | 12,288,000 | 393,216 + 786,432 | 2,753,280 | 9,451,776 | 75,614,208 | **91,836,672** |

Notes. (i) Expectation "91.8M" CONFIRMED (91,836,672 = 91.84M); "7.5M" CONFIRMED (7.51M); first A5 version used rounded 7.51e6 and 91.84e6 for FLOPs, corrected to exact [audit/A5/POST_AUDIT_CORRECTIONS_P8_scaling.md, row P8S-SA-17]. (ii) The token embedding is 29.6% of the 27.6M model (8,192,000/27,631,104); N below INCLUDES it and all position embeddings; non-embedding count (total minus token embedding) is 19,439,104 for mid (derived here). (iii) The frozen encoder's 7.6B parameters are not in N. (iv) `mu`, `sd` (2 x 3,584 values) are buffers, not parameters. (v) The 7.5M, 27.6M and 92M decoders share vocabulary (16000), tokenizer file (sha256 `3a1db941...` in every arm [audit/A5/report.md:176]), problem features and data preparation.

### 7.3 Training loss

For a problem $q$ with frozen features $H_q\in\mathbb R^{M_q\times3584}$ and a positive program $y=(y_0=\texttt{<bos>},y_1,\dots,y_{T},y_{T+1}=\texttt{<eos>})$ (BPE ids, $T+2\le512$), the loss on a mini-batch $\mathcal B$ of $64$ programs is the token-level (not per-sequence) mean cross-entropy over all non-pad targets:
$$\mathcal L_{\mathcal B}=-\frac{1}{\sum_{(q,y)\in\mathcal B}(T_y+1)}\sum_{(q,y)\in\mathcal B}\ \sum_{t=1}^{T_y+1}\log p_\theta\big(y_t\mid y_{<t},\,H_q\big),$$
with $p_\theta(\cdot\mid\cdot)=\mathrm{softmax}(\text{logits}_{t-1})$ (temperature 1 in training), inputs `x[:, :-1]`, targets `y = x[:, 1:]`, mask `m = y != 0` (pad id 0), `Fn.cross_entropy(lg.float()[m], y[m])` (default `reduction="mean"` over the masked tokens; logits cast to float32 after bf16 autocast) [scripts/gate29/gate29_train.py:38-39]. The `<bos>` token is never a target; `<eos>` is a target. Validation uses the same quantity summed and divided by the total masked tokens, batch 128 [gate29_train.py:25-30]. There is NO auxiliary loss in any run (the "auxiliary basin loss" is declared not done [docs/packages/P7_generation/DEFINITIONS_DECODER_A.md:11; gate29_report.md:66]). There is no label smoothing, no weighting by problem.

Optimiser and schedule (identical for all sizes and fractions; "no tuning") [scripts/gate31/p8_dec_train.py:8, 17-18, 36-39]:
`EPOCHS, BS, LR, WD, WARM = 10, 64, 3e-4, 0.01, 500`; `torch.optim.AdamW(lr=LR, weight_decay=WD, betas=(0.9, 0.98))` (default eps 1e-8); gradient-norm clip 1.0; bf16 autocast with fp32 master weights; per-step learning rate
$$\eta_s=\eta_{\max}\,\min\!\Big(1,\tfrac{s+1}{500}\Big)\Big(0.1+0.9\cdot\tfrac12\big(1+\cos\tfrac{\pi s}{S}\big)\Big),\quad S=10\cdot\lceil n_{\rm train}/64\rceil,\ \eta_{\max}=3\times10^{-4}$$
(warm-up multiplies the cosine from step 0; cosine floor 0.1; stated in [DEFINITIONS_DECODER_A.md:58]). Batch assembly: a fresh permutation of the training program indices each epoch from `np.random.default_rng(seed)` (no length bucketing), pad id 0, problem features padded to the batch maximum $M$. Seeds 0, 1, 2 (`torch.manual_seed(seed)` and `default_rng(seed)`), one process per seed on one GPU, three seeds in parallel on GPUs 0-2 of a 4-GPU node [scripts/gate29/gate29_train.sbatch; scripts/gate31/loop/scaling_dec.sbatch:22]. Checkpointing: state dict (CPU copy) at the epoch of lowest validation cross-entropy; saved with `{"state","epoch","val_ce","seed"}` and sha256 written before any generation [gate29_train.py:41-43]. Validation set = clusters with `H4("p7val|"+cluster) % 20 == 0`, with `H4 = blake2b(digest_size=4)` read as int [gate29_prep.py:10, 25-26; scripts/gate31/p8_prep.py:58-59]; "validation clusters of round 0 in every arm".

### 7.4 Positive-program selection, deduplication, counts per rung

Code (P8, used for all fraction and size arms) [scripts/gate31/p8_prep.py]:
1. Split: `split_v3.json` (`gate30/`), role `train` = 10,605 problems (E = 460 problems with role `eval`) [p8_prep.py:11; scripts/gate30/gate30_split.py:24-27; results/gate30/summary.json].
2. Positive program := a program (key `(uid, lineage, draw)`) of a training-role problem whose per-test verdict string `r["v"]` is all `p` (passes EVERY test of the full strengthened suite; gate 2 runs without short circuit) [p8_prep.py:13-16; scripts/gate2/verify_gate2.py:2-5]. Programs are the draws of the seven open generators of gate 2 (`scripts/gate2/lineages.json`: qwen32b, phi4, yicoder9b, granite8b, qwen7b, deepseek67b, qwen15b; 16 draws per problem each; 11,065 problems x 16 x 7 = 1,239,280 programs, 112 per problem).
3. `EXTRA` (programs of later loop rounds), `VAR_SRC`/`VRATIO` (variants) are all empty / 0 in the round-0 and scaling arms [scripts/gate31/loop/scaling_dec.sbatch:19; scripts/gate31/decoder_round.sbatch:17; loop/scaling_prepcheck.sbatch:15]. So the training data = gate-2 passing programs only, no scan variants, no lineage programs of rounds 1-3.
4. Deduplication: NONE at code level (NOT FOUND IN CODE: searched `p8_prep.py`, `gate29_prep.py`, `gate29_train.py` for dedup/unique/distinct; identical program texts from different draws or lineages are kept; the only uniqueness is the key `(uid, lineage, draw)` set, `assert len(progs) == len(passing)` [p8_prep.py:30]). Per-problem cap: NONE (`VRATIO` cap applies to variants only and `VRATIO=0` [p8_prep.py:32-33]). Median passing programs per training problem 14 (split v2) [audit/A4/items_P7.md P7-SA-1].
5. Cap on length: token count $+2\le512$ [p8_prep.py:71-75].
6. Nested subsets by cluster: keep a training program iff its cluster hash $\mathrm{H4}(\texttt{"p8scale|"}+\text{cluster})<f\cdot2^{32}$ (validation programs always kept), $f\in\{1/16,1/8,1/4,1/2,1\}$ [p8_prep.py:60-65; SCALING_PLAN.md:37]; tokenizer from round 0 (`TOKENIZER_FROM`) [p8_prep.py:66]; fraction 1 reproduces the five round-0 files byte for byte (sha256 equal; full sha256 re-checked after A5) [loop/scaling_prepcheck.sbatch:16-17; audit/A5/POST_AUDIT_CORRECTIONS_P8_scaling.md "Not an error"].

Realised counts [results/gate31/scaling/partB_training_counts.json] ("train_tokens" counts all stored ids including `<bos>`/`<eos>`; validation excluded; validation = 7,164 programs in every arm). Steps and tokens-seen computed here from `S=10*ceil(n/64)` and D = tokens x 10 (EPOCHS=10 [p8_dec_train.py:8]):

| Rung (nominal fraction) | Training problems | Training programs | Training tokens | Tokens per program | Optimizer steps $S$ | Tokens seen $D$ (x10 epochs) |
|---|---|---|---|---|---|---|
| 1/16 | 378 | 7,993 | 1,276,104 | 159.7 | 1,250 | 12,761,040 |
| 1/8 | 1,163 | 33,010 | 4,234,899 | 128.3 | 5,160 | 42,348,990 |
| 1/4 | 1,930 | 51,034 | 6,857,479 | 134.4 | 7,980 | 68,574,790 |
| 1/2 | 3,387 | 85,999 | 11,880,776 | 138.2 | 13,440 | 118,807,760 |
| all (round 0) | 6,222 | 153,551 | 21,750,629 | 141.7 | 24,000 | 217,506,290 |

All numbers CONFIRMED against the request (378/1,163/1,930/3,387/6,222; 7,993..153,551; 1,276,104..21,750,629). The realised shares of training programs are not the nominal fractions: 7,993, 51,034 and 85,999 of 153,551 are 5.2%, 33.2% and 56.0% at nominal 1/16, 1/4 and 1/2 (arithmetic verified; SCALING_PLAN.md:37), so the axes are the realised numbers of problems, programs and tokens. Total programs of at most 512 tokens in the round-0 preparation = 153,551 + 7,164 = 160,715 (derived; the preparation log is not in the repo). 6,688 = problems with a passing program before validation split and 512-token cap; 6,222 train after; 5,808 is a different corpus (split v2, package P4) [docs/03_EXTERNAL_REFS_AND_GUARDRAILS.md:27-31 (G4); SCALING_PLAN.md:7].

The P7 (gate 29) decoder was trained on split v2: 146,882 passing programs of 5,878 problems; after validation split and 512-token cap 138,771 programs of 5,474 problems (145,323 entries incl. 6,552 validation programs, 20,308,341 token positions) [DEFINITIONS_DECODER_A.md:7 and "Training set after the filters" ; gate29_report.md:9]. The whole-set decoder of P8 (`r0`, Figure 9) is the split-v3 decoder with 153,551 programs; do not interchange (see DISCREPANCY D9).

Kept epoch and validation cross-entropy per arm (seeds 0, 1, 2) [audit/A5/items_P8_scaling.md P8S-SA-7; verified by A5]: 1/16: 9,10,10 / 2.4038, 2.4230, 2.4120; 1/8: 7,7,6 / 1.7309, 1.7429, 1.7403; 1/4: 7,6,7 / 1.4409, 1.4624, 1.4444; 1/2: 7,7,7 / 1.1585, 1.1730, 1.1646; all: 7,8,8 / 0.9205, 0.9288, 0.9274; small 1/4: 9,10,9 / 1.6898, 1.6843, 1.6795; large 1/4: 5,5,5 / 1.3642, 1.3548, 1.3579; small all: 10,10,10 / 1.1291, 1.1346, 1.1124; large all: 6,5,5 / 0.8948, 0.8779, 0.8858. P7 decoder: kept epochs 7, 8, 7, validation CE 0.9671, 0.9670, 0.9752 [gate29_report.md:9].

Hardware and wall-clock: ALPS (CSCS Clariden), uenv `pytorch/v2.9.1:v2`, account `<SLURM_ACCOUNT>`, partition `normal`, `--nodes=1 --gpus-per-node=4 --cpus-per-task=64`; the compute nodes are ARM Grace-Hopper (GH200) [Context.md:12; scripts/calibration/summarise_calibration.py:17 "one GH200 GPU per lineage"; `AllocTRES` cpu=288,gres/gpu=4 in results/gate31/qwen_match/sacct_jobs.psv]. Training time of seed 0 on one GPU (logs): small 522 s, mid 1,115 s, large 2,785 s at all data [scripts/gate31/p8_llm_compare.py:38]; P7: 1,007, 1,017, 1,011 s [gate29_report.md:9].

### 7.5 FLOPs accounting (6ND)

Convention: $\mathrm{FLOPs}_{\rm train}=6\,N\,D$, with $N$ the total parameter count of the model whose weights are trained (embeddings, positions, memory projection and cross-attention INCLUDED; frozen encoder EXCLUDED), $D$ the number of training tokens seen. Statements in the repo: "the cross-attention to the statement features is counted in N" [SCALING_PLAN.md:19]; decoder: "$D=$ training tokens $\times$ 10 epochs" [p8_scaling_b.py:10, 31; p8_scaling_size.py:9, 36]. The attention-score term ($\propto$ sequence length) is not added; the encoder forward pass for the problem features is not in $6ND$ (G3 [docs/03_EXTERNAL_REFS_AND_GUARDRAILS.md:24]; featurisation cost 0.16 GPU-hours in gate 29 [gate29_report.md:3]). $D$ counts stored ids including `<bos>`, one more than the number of loss targets per program (0.7% overstatement at 141.7 tokens per program, derived here).

codeTLM decoders (computed from `partB_training_counts.json` and exact $N$; reproduces the values in `fig9_numbers.json` `training_flops` and `partB_*.json`):

| Model | $N$ | $D$ (tokens $\times$10) | $6ND$ |
|---|---|---|---|
| mid 27.6M, 1/16 | 27,631,104 | 12,761,040 | $2.116\times10^{15}$ |
| mid, 1/8 | 27,631,104 | 42,348,990 | $7.021\times10^{15}$ |
| mid, 1/4 | 27,631,104 | 68,574,790 | $1.137\times10^{16}$ |
| mid, 1/2 | 27,631,104 | 118,807,760 | $1.970\times10^{16}$ |
| **mid, all data** | 27,631,104 | 217,506,290 | $3.606\times10^{16}$ (3.6e16 CONFIRMED) |
| small 7.5M, 1/4 / all | 7,514,368 | 68,574,790 / 217,506,290 | $3.092\times10^{15}$ / $9.807\times10^{15}$ |
| large 92M, 1/4 | 91,836,672 | 68,574,790 | $3.779\times10^{16}$ |
| **large 92M, all data** | 91,836,672 | 217,506,290 | $1.1985\times10^{17}$ (1.2e17 CONFIRMED) |

Rung range 2.1e15 ... 3.6e16 CONFIRMED (2.116e15 ... 3.606e16) [results/gate31/scaling/partB_decoder_scaling.json `rows[].flops`; p8_scaling_b.py:31; results/gate31/scaling/partB_size_axis.json `cells[].flops`]. Nine cells together span 2.1e15 to 1.2e17 (5.8 doublings) [SCALING_PLAN.md:73].

Qwen2.5-Coder (pre-training FLOPs, Figure 9c): $N$ = (size in bytes of the bf16 safetensors)/2, i.e. all stored weights including embeddings; $D=5.5\times10^{12}$ tokens, an EXTERNAL input (Qwen2.5-Coder technical report arXiv 2409.12186; no auditor had the report; token count NOT AVAILABLE for audit) [scripts/gate31/p8_fig9_numbers.py:8, 77-79; docs/03_EXTERNAL_REFS_AND_GUARDRAILS.md:23].

| Model | bytes | $N$ = bytes/2 | $6ND$, $D=5.5\times10^{12}$ |
|---|---|---|---|
| Qwen2.5-Coder 1.5B | 3,087,467,144 | 1,543,733,572 | $6\times1.5437\times10^{9}\times5.5\times10^{12}=5.094\times10^{22}$ (5.1e22 CONFIRMED) |
| Qwen2.5-Coder 7B | 15,231,233,024 (index `total_size`) | 7,615,616,512 | $2.513\times10^{23}$ (2.5e23 CONFIRMED) |
| Qwen2.5-Coder 32B | 65,527,752,704 (index `total_size`) | 32,763,876,352 | $1.081\times10^{24}$ (1.1e24 CONFIRMED) |

Ratios to the 27.6M decoder (3.606e16): 1.41e6, 6.97e6, 3.00e7 (doc: 1.4, 7, 30 million [LLM_COMPARISON.md:28]); to the 91.8M decoder (1.1985e17): 0.43e6, 2.1e6, 9.0e6. Assumed-throughput conversion in `LLM_COMPARISON.md:28` (40% of 989 TFLOP/s, "an H100 in bf16; the assumption is mine") gives 1.76e5 GPU-hours for Qwen-7B (recomputed here: 2.513e23/(0.4*989e12)/3600 = 176,455 h); it is an assumption, not a measurement. Derived here: 27.6M training at all data used $3.606\times10^{16}$ FLOP in 1,115 s = $3.23\times10^{13}$ FLOP/s, 3.3% of 989 TFLOP/s. Frontier models (Sonnet 5.5, Opus 5.5): no FLOPs point (training compute undisclosed) [fig9_numbers.md; table3 footnote 3, docs/tables/table3_compute_ledger.md:42].

### 7.6 Decoding hyperparameters (codeTLM decoder)

[scripts/gate29/gate29_model.py:29-46 (`sample`); scripts/gate29/gate29_generate.py:28-36; scripts/gate31/p8_generate.py:21-28; DEFINITIONS_DECODER_A.md:15]

| Item | Value |
|---|---|
| Temperature | 0.8 (logits $/0.8$ before softmax) |
| Top-p | 0.95; kept set = sorted tokens with cumulative probability BEFORE the token $\le0.95$ (`sp[(cum - sp) > top_p] = 0`), renormalised, `torch.multinomial` |
| Max new tokens | 511 generated after `<bos>` (loop `range(maxlen-1)`, `maxlen=512`) |
| Stop condition | token id 2 (`<eos>`); per sequence `done` flag; after done, further positions are 0 and not counted; whole batch ends when all `done` or step limit; decode with `skip_special_tokens=True` |
| Samples per problem | $K=1000$ (E arms, held-out 1,861, training-side 300, wrong-problem control 100) |
| Batch | all 1,000 samples of one problem in one batched call (`n=K`), one problem at a time, KV-cache for self-attention, cross-attention keys/values computed once per problem and `expand`ed over the batch |
| Precision | `torch.autocast("cuda", dtype=torch.bfloat16)` |
| RNG | `torch.Generator(device="cuda")`, `manual_seed(1000*seed + shard)`; 4 shards (one per GPU), problem $i$ goes to shard $i \bmod 4$ [gate29_generate.py:23, 29] |
| Memory | whole problem features (up to 1,023 tokens x 3,584, float16) of one problem on GPU; no problem-token limit other than 1,024 |
| Verification | staged short-circuit: compile; first 3 tests; remaining tests; class 0 empty/uncompilable, 1 fails one of first 3, 2 fails later, 3 passes all; identical programs of a problem run once; per-test time limit $\min(\text{problem limit},4\,\text{s})$ [scripts/gate29/gate29_verify.py:8, 16-25, 29-37]. A hit = class 3 |

Populations of gate 29 (P7, split v2) [gate29_generate.py:12-23]: `held` (all 1,861 held-out problems), `id` (300 training-side problems outside validation clusters with smallest `H4("p7id|"+uid)`), `ctrl` (first 100 problems of the control subset of the gate 23 sample, run with the features of an unrelated problem: the held-out problem in another cluster with smallest `H4("p5wrong|u|v")` over all 1,861 held-out problems). 2,261,000 samples = (1,861 + 300 + 100) x 1,000 [analyse.py:31; ledger]. Unrelated-problem test: 100 problems x 1,000 = 100,000 samples, 0 hits with the features of an unrelated problem (95% upper bound by rule of three 0.00003 per sample), versus 355 hits (12 problems, hit rate 0.00355) with their own problem features [results/gate29/gate29_tables.md:23; gate29_report.md:19; gate29_analyse.py:26-27]. 63 of the 100 pairs coincide with the gate 19/23 assignment (drawn over the 1,150 pool problems).

### 7.7 pass@k estimator, aggregation, bootstrap

Unbiased estimator with $n$ samples of which $c$ are hits (class 3):
$$\widehat{\mathrm{pass@}k}=1-\frac{\binom{n-c}{k}}{\binom{n}{k}}=1-\prod_{i=0}^{k-1}\frac{n-c-i}{n-i},\qquad \text{(=1 if } n-c<k\text{)}.$$
CONFIRMED. Two code forms, algebraically identical: `1 - math.comb(K - c, k) / math.comb(K, k)` with `K=1000` [scripts/gate29/gate29_analyse.py:8]; product form `p *= (n - c - i) / (n - i)` [scripts/gate31/p8_fig9_numbers.py:17-22; p8_scaling_b.py:12-16; p8_frontier_compare.py:12-17]. $n=1000$ (codeTLM decoder), 100 (matched Qwen-7B sampler), 16 (frontier and the table's generators); $k>n$ gives NaN and is skipped. $k$ evaluated: gate 29 {1,3,10,30,100,300,1000} [gate29_analyse.py:5]; P8 scaling {1,10,100,1000} [p8_scaling_b.py:32]; fig 9 {1,4,16,100(,1000)} [p8_fig9_numbers.py:44-49].

Aggregation (P8; E = 460 problems in four strata easy 100, medium 120, hard 120, unsolved 120; stratum := number of passing programs among the 112 table programs of the problem: easy >40, medium 14-40, hard 1-13, unsolved 0 [scripts/gate30/gate30_split.py:14]). Per problem $u$: $\mathrm{pass@}k(u)$; within stratum $s$: $\overline{P}_s=\frac{1}{|E_s|}\sum_{u\in E_s}\mathrm{pass@}k(u)$; across strata
$$\mathrm{pass@}k_{w}=\sum_{s}w_s\,\overline P_s,\quad w^{\rm pop}=(0.1107,\,0.1972,\,0.3100,\,0.3821)\ \ \text{or}\ \ w^{\rm eq}=(0.25,\,0.25,\,0.25,\,0.25).$$
$w^{\rm pop}_s$ = share of stratum $s$ among the 1,861 held-out problems of split v2 = $206/1861,\ 367/1861,\ 577/1861,\ 711/1861$ = 0.11069, 0.19721, 0.31005, 0.38205 (easy, medium, hard, unsolved; computed from `problems.csv` `role_v2==heldout` `n_passing_programs`) [p8_fig9_numbers.py:14-16, 24; results/gate31/scaling/llm_comparison.json `stratum_share`]. CONFIRMED (weights 0.1107, 0.1972, 0.3100, 0.3821; equal 0.25). The primary measure of the scaling audit is the EQUAL-weight mean (pass@100 = 0.0843 at all data, mean of 3 seeds); the Figure 9 panels use the POPULATION weights (0.0409); the two differ by a factor $\approx2$ and "a figure must state which it plots" [LLM_COMPARISON.md:70]. Multi-seed: the mean over seeds of each seed's weighted pass@k (not pooled samples); spread over seeds uses `np.std(..., ddof=1)` [p8_scaling_b.py:33; p8_llm_compare.py:55]. The stratified population estimator is applied only to the codeTLM decoder, the matched Qwen-7B sampler and the frontier models, all measured on E; the table's generators are measured directly on the 1,861 held-out problems without strata (their samples define the strata) [p8_llm_compare.py:3, 20-35; LLM_COMPARISON.md:7].

Bootstrap: P8 stratified problem bootstrap, `rng = np.random.default_rng(0)`, 1,000 resamples; for each resample, for each stratum `rng.integers(0, len(E[s]), len(E[s]))`; the SAME resamples for every arm and weighting; interval = 2.5th and 97.5th percentile of the weighted statistic [scripts/gate31/p8_fig9_numbers.py:23, 36-40; p8_scaling_b.py:28; p8_frontier_compare.py:18, 28-29]. Gate 29 (P7): plain bootstrap over problems, `default_rng(0).integers(0, n, (1000, n))`, percentiles 2.5/97.5 [scripts/gate29/gate29_analyse.py:10-11]. Slopes: $y=a+b\log_2x$ least squares over the 15 points (5 fractions x 3 seeds) [p8_scaling_b.py:41-45]; saturating form $y=a-b\exp(-t/c)$ leave-one-fraction-out on seed means [p8_scaling_b.py:47-56]; the interval resamples problems of E only (not seeds, not subsets) [SCALING_PLAN.md:55]. Results (equal-weight, k=100): slope per doubling of tokens +0.0181 (+0.0136 to +0.0226, R2 0.71) [SCALING_PLAN.md:55]; pass@100 by fraction 0.0013, 0.0062, 0.0187, 0.0297, 0.0843 [SCALING_PLAN.md:53].

### 7.8 Novelty of generated programs (gates 28-29)

Similarity of two programs: Jaccard similarity of the sets of 5-gram shingles of normalised tokens, estimated by 128 MinHash values [scripts/gate28/gate28_novelty.py:12-31; gate29_novelty_hits.py:9-24]. Tokenisation regex `'(?:[^'\\\n]|\\.)*'|"(?:[^"\\\n]|\\.)*"|[A-Za-z_]\w*|\d+(?:\.\d+)?|\S`; ids: string literal 3; number 2; Python keyword $10+$ index in `keyword.kwlist`; other identifier 1; any other character $1000+\mathrm{ord}(c)$; shingle hash $h=\sum$ (polynomial base 1000003 over 5 ids) folded to 32 bits; MinHash constants from `np.random.default_rng(12345)`; $\hat J=$ share of equal MinHash values. Nearest training program by LSH 32 bands x 4 values; nothing in a colliding bucket gives similarity 0.0 [gate29_novelty_hits.py:46-53]. Bins (pre-registered): novel $\le0.60$ (95th percentile of the first, buggy, version; kept as primary), related $>0.60$ and $\le0.90$, copy $>0.90$; additionally $\le0.78$ (corrected 95th percentile of held-out passing programs to their nearest training program) [DEFINITIONS_DECODER_A.md:19, Addendum]. For the training-side population a hit is "new" if its similarity to every passing program of the same problem is $\le0.90$.

CONFIRMED the three bins (<=0.60, 0.60-0.90, >0.90). The first version of the code gave operator characters ids by first appearance per worker process (99% "novel"); fixed identifier $1000+\mathrm{ord}(c)$; all reported numbers use the corrected `novelty_v2` [gate28_report.md "Correction"; scripts/gate28/gate28_novelty.py:26]. Corrected results (held-out / training-side, distinct hits 5,779 / 30,994; seed 0): median similarity 0.65 / 0.81; novel (<=0.60) 35% / 13%; related 60% / 55%; copy 4.9% / 33%; <=0.78 81% / 43% [gate29_report.md:37-44; gate29_analyse.py:40-47]. Exact-Jaccard check on 300+300 hits: novel at 0.60 is 0.357 exact versus 0.320 committed for held-out [gate29_report.md:71]. 96 of 108 solved held-out problems have a novel hit at 0.60 and 107 at 0.78.

### 7.9 Results referenced (codeTLM decoder)

P7 (split v2, seed 0, 1,000 samples): held-out 1,861 problems pass@1 0.0053, pass@10 0.0149, pass@100 0.0329, pass@1000 0.0580 (0.0467 to 0.0693), 108 problems (5.8%) with a hit; training-side 300 problems 0.180, 0.348, 0.478, 0.560, 168 (56%) [gate29_report.md:15-16; results/gate29/gate29_tables.md:5-8]. P8 round-0 decoder (split v3, mean of three seeds, E): pass@k population-weighted 0.0054, 0.0115, 0.0219, 0.0409, 0.0662 at k=1,4,16,100,1000; equal-weight 0.0120, 0.0252, 0.0471, 0.0843, 0.1292 [results/gate31/scaling/fig9_numbers.md]. 91.8M decoder population-weighted: 0.0067 (k=1), 0.0144, 0.0256, 0.0458, 0.0677 (k=1000) [LLM_COMPARISON.md:20].

### 7.10 Matched Qwen-7B sampler harness on E

Purpose: remove the sampler mismatch between the table's generators (temperatures 0.6 and 1.0, 1,024 tokens) and the codeTLM decoder (0.8, top-p 0.95, 512). The model is the same frozen Qwen2.5-Coder-7B weights that serve elsewhere as the frozen encoder and in the Qwen-7B (1-body) scoring reference; here it is used as a base-model sampler (`kind: base`).

| Item | Value | Pointer |
|---|---|---|
| Model | `Qwen/Qwen2.5-Coder-7B` (base), bf16, `attn_implementation="sdpa"` | [scripts/gate31/qwen_match/qwen_worker.py:48; scripts/gate2/lineages.json:6] |
| Temperature, top-p, max new tokens | 0.8, 0.95, 512 (`TOP_P, MAX_NEW, MAX_STMT = 0.95, 512, 1500`) (CONFIRMED) | [qwen_worker.py:14; qwen_match/make_tasks.py:17] |
| Problem text limit | statement cut at 1,500 tokens of the model's tokenizer (happens for 5 problems, 500 samples) | [qwen_worker.py:64-68; LLM_COMPARISON.md:62] |
| Samples | 460 E problems x 100 = 46,000; 4 shards of 115 problems x 13 tasks (12 tasks of k=8 draws and 1 of k=4): 52 tasks; draw index $=\mathrm{temp\_index}\cdot k+j$ | [qwen_match/make_tasks.py:14-17; qwen_worker.py:105] (CONFIRMED 100 per problem) |
| Prompt (base model) | `"# Problem\n" + task + "\n\n# Solution in Python 3 (reads standard input, writes standard output)\n```python\n"`; `stop_strings=["```"]`; program = `text.split("```")[0]` | [qwen_worker.py:56, 62, 94] |
| Batch | 8 problems x k=8 draws = 64 sequences per `generate` call (32 for the k=4 task), `ppb=8` of `lineages.json`; left padding; OOM triggers recursive halving of the chunk | [qwen_worker.py:70-88, 99; lineages.json:6]. NOT FOUND IN REPO: the `lineages.json` actually used by `qwen_worker.py` (it reads `lineages.json` next to the script, i.e. `$C/gate31/qwen_match_bin/` on ALPS, [qwen_match.sbatch:15]); the repo copy is `scripts/gate2/lineages.json` (qwen7b: `ppb` 8, `rate` 2833) |
| Seed | `torch.manual_seed(blake2b4(task id))` | [qwen_worker.py:92-94] |
| Workers | 4 workers (one per GPU), shared claim queue, deadline 40,800 s | [qwen_match.sbatch:17-18] |
| Job | 4078561, 1 node x 4 GPUs, elapsed 01:48:54 (sacct) | [results/gate31/qwen_match/sacct_jobs.psv] |
| Verification | `gate29_verify.py` staged rule, job 4080695 (CPU node, 00:06:27) | [qwen_match/verify_cpu.sbatch:15; to_verify_format.py:6-13] |
| Completeness | 52 tasks, 46,000 samples; 45,298 distinct programs, 42,902 compile; 6,370 hit samples (13.85%); 207 of 460 problems have a hit at k=100 | [LLM_COMPARISON.md:62, 70; fig9_numbers.md] |

Result (population-weighted; equal-weight): k=1 0.0770 (0.0706 to 0.0834); 0.1548. k=4 0.1527; 0.2862. k=16 0.2249 (0.2077 to 0.2436); 0.3817. k=100 0.3143 (0.2855 to 0.3471); 0.4725 (0.4438 to 0.5038) [results/gate31/scaling/fig9_numbers.md]. The table's value for the same model (pass@1 0.0783, pass@16 0.246) is reproduced within 0.0014 at k=1 [LLM_COMPARISON.md:70].

Qwen table run (gate 2 generators; used for `llm_comparison`): 1,861 held-out problems of split v2, 16 samples per problem = 8 at temperature 0.6 and 8 at temperature 1.0 (`for ti, temp in enumerate((0.6, 1.0))`, `"k": 8`), top-p 0.95, `MAX_NEW=1024`, `MAX_STMT=1500`; base-model lineages use the completion prompt above, chat lineages (phi4, yicoder9b, granite8b, deepseek67b) use the chat template with `statement + "\n\nWrite a Python 3 program that reads from standard input and writes to standard output. Reply with the code in a single ```python block."`, extraction `re.search(r"```(?:python|py)?\n(.*?)(?:```|$)", text, re.S)` else the whole text [scripts/gate2/make_tasks.py:21-23; scripts/gate2/gen_worker.py:14, 51-62; scripts/gate2/lineages.json]. CONFIRMED (1,861 problems, 16 samples = 8+8, 1,024 tokens). Table per-sample GPU-s and pass@k (Qwen-1.5B 0.571 s, pass@1 0.034, pass@16 0.129; Qwen-7B 1.189, 0.078, 0.246; Qwen-32B 3.753, 0.129, 0.333; phi-4 2.263, 0.316, 0.583) [results/gate31/scaling/llm_comparison.json `generators`; p8_llm_compare.py:21-35]. Per-sample GPU-s here is the mean `gpu_s` over the HELD-OUT rows [p8_llm_compare.py:24-26]; `gate29_baselines.py` averages over ALL programs of the lineage (3.732 for Qwen-32B, 1.188 for Qwen-7B) [scripts/gate29/gate29_baselines.py:17-19] (see D8).

### 7.11 Frontier generation (Sonnet 5.5, Opus 5.5) on E, and last-block sensitivity

[scripts/gate31/frontier_gen.py; results/gate31/frontier/]

| Item | Value | Pointer |
|---|---|---|
| API model IDs | `claude-sonnet-5-5`, `claude-opus-5-5` (CLI argument `MODEL`) | [frontier_gen.py:4, 22] |
| API | Message Batches API (`client.messages.batches.create`) | [frontier_gen.py:24] |
| Effort | `"output_config": {"effort": "low"}` (CONFIRMED low) | [frontier_gen.py:22] |
| `max_tokens` | 8000 | [frontier_gen.py:22] |
| Temperature / top-p | not set (model default) | [frontier_gen.py:3, 22] |
| System prompt | none | [frontier_gen.py:22-23] |
| Prompt (user message) | `statement.strip() + "\n\nWrite a Python 3 program that reads from standard input and writes to standard output. Reply with the code in a single ```python block."` (the chat prompt of gate 2; no statement cut) | [frontier_gen.py:15, 23; LLM_COMPARISON.md:45] |
| Samples | 16 separate requests per problem (`range(K)`, $K=16$) x 460 problems of E = 7,360 per model; calibration mode `cal` = first 5 problems x 4 samples | [frontier_gen.py:13-14] |
| Problem text source | `../audit_workspace_A4/bundle/statements/statements.jsonl` (outside repo) | [frontier_gen.py:11] |
| Extraction (as used in all reported numbers) | FIRST fenced block: `re.search(r"```(?:python|py)?\n(.*?)(?:```|$)", text, re.S).group(1)`, else the whole text; an unterminated block is accepted up to end of text | [frontier_gen.py:31-32, 40] |
| Verification | staged `gate29_verify.py` (full suite), jobs 4078628 (Sonnet) and 4078631 (Opus) | [LLM_COMPARISON.md:45; results/gate31/qwen_match/sacct_jobs.psv] |
| Measured tokens | Sonnet 5,111,152 in / 5,349,914 out; Opus 5,111,152 in / 5,380,167 out; ~727 output tokens per call | [results/gate31/frontier/full_claude-sonnet-5-5.log; p8_fig9_numbers.py:63] |
| Cost estimate | 31.86 and 64.02 USD at 1 and 5 (Sonnet), 2 and 10 (Opus) USD per million tokens in and out (prices reconstructed from gate 23 spend fields; no invoice checked); with calibration batches 96.02 USD | [p8_fig9_numbers.py:63-65; LLM_COMPARISON.md:45; docs/03_EXTERNAL_REFS_AND_GUARDRAILS.md:18] |

Results (population-weighted; equal-weight; 16 samples; 460 problems): Sonnet 5.5 k=1 0.6946 (0.6598 to 0.7318); 0.7707; k=4 0.7578; 0.8222; k=16 0.7830 (0.7435 to 0.8220); 0.8425 (0.8133 to 0.8717); 385 problems with a hit, 5,619 hit samples. Opus 5.5 k=1 0.7006 (0.6641 to 0.7397); 0.7696; k=4 0.7605; 0.8199; k=16 0.7915 (0.7540 to 0.8306); 0.8471 (0.8200 to 0.8767); 387 problems, 5,606 hit samples [results/gate31/scaling/fig9_numbers.md; p8_frontier_compare.py:25-30]. Not a FLOPs point (training compute undisclosed).

Last-block sensitivity [scripts/gate31/frontier_lastblock.py:5-10]: same regular expression `PAT`, `findall` and last match; programs that differ between first and last block: 106 (Sonnet) and 43 (Opus) of 7,360 responses (CONFIRMED vs LLM_COMPARISON.md:45). After re-verification (jobs 4082531, 4082532): hits 5,619 to 5,699 (Sonnet), 5,606 to 5,636 (Opus); problems with a hit 385 to 386, 387 to 387; population pass@1 0.6946 to 0.7069 (Sonnet, +0.012) and 0.7006 to 0.7057 (Opus, +0.005); pass@16 0.7830 to 0.7855 and 0.7915 to 0.7915 [results/gate31/frontier_lastblock/comparison.json; comparison_passk.json]. The first-block extraction is the primary; the last-block result is a sensitivity.

### 7.12 Gate 30 calibration of the Claude lineages

[scripts/gate30/gate30_claude_generate.py; gate30_calib_prep.py; gate30_calib_verify.sbatch; docs/packages/P8_recursive_sdml/gate30_report.md]

| Item | Value | Pointer |
|---|---|---|
| Problems | 20 training-role problems of split v3 (10 unsolved, 10 hard: the 10 with smallest `H4("p8cal|"+uid)` in each stratum; never from E) | [gate30_calib_prep.py:7] |
| Model IDs | `claude-haiku-5-5`, `claude-sonnet-5-5`, `claude-opus-5-5`, `claude-fable-5-2` | [gate30_calib_verify.sbatch:15; results/gate30/calib/run.log] |
| Samples | 2 per problem per model = 40 requests per model, 160 in all (all `succeeded`) | [gate30_claude_generate.py:7, 14; results/gate30/calib/run.log] |
| Effort | `"effort": "medium"` (CONFIRMED) | [gate30_claude_generate.py:20] |
| `max_tokens` | 16000 | [gate30_claude_generate.py:20] |
| System prompt | `"You write correct Python 3 programs for programming problems. The program reads standard input and writes standard output exactly as the problem specifies. Reply with one Python code block and nothing else."` | [gate30_claude_generate.py:8] |
| User message | the problem statement only (`P[uid]["statement"]`, no instruction suffix) | [gate30_claude_generate.py:20] |
| Extraction | `re.findall(r"```(?:python\|py\|python3)?\s*\n(.*?)```", text, re.S)`, first match, else whole text (closed fence required) | [gate30_claude_generate.py:10-12] |
| Batches | chunks of 5,000 requests (`CH`), Message Batches API | [gate30_claude_generate.py:9, 19-21] |
| Verification | `gate29_verify.py`, 32 workers, job 4065223 (3 min 27 s, 0.23 GPU-hours) | [gate30_calib_verify.sbatch:15; ledger row 56] |

Results [gate30_report.md:13-18; recomputed means of `results.jsonl` `out`: Haiku 2,804.5, Sonnet 1,082.6, Opus 1,646.0, Fable 1,175.5, maxima 10,604 / 2,896 / 6,233 / 4,784]: batch cost per program 0.0007, 0.0063, 0.0181, 0.0269 USD; programs passing every test 22, 22, 20, 20 of 40; problems solved 12, 12, 10, 10 of 20; cost of 57,632 programs (7,204 problems x 8): 43, 360, 1,045, 1,549 USD; calibration cost 2.08 USD. Prices (USD per million tokens in/out, batch): Sonnet 1 and 5, Opus 2 and 10, Fable 4 and 20 [docs/tables/table3_compute_ledger.md:43 footnote 4]. NOT FOUND IN CODE: the Haiku 5.5 price pair (only the derived per-program cost is stored). The prompt of gate 30 and gate 31 differ (see D10).

### 7.13 Timing benchmark methodology (per-unit costs)

Hardware: ALPS Clariden, GH200 (Grace-Hopper, ARM), 4 GPUs and 288 allocated cpus per node (`AllocTRES billing=1,cpu=288,gres/gpu=4,mem=450G,node=1` for CPU-only verification jobs too) [Context.md:12; results/gate31/qwen_match/sacct_jobs.psv]. No H100 is named in code; 989 TFLOP/s in LLM_COMPARISON.md:28 is the bf16 dense peak of an H100 quoted as an assumption.

Accounting rule: "GPU-hours are the billed node-hours times four GPUs of each logged job" (CPU-only jobs also billed as whole nodes) [docs/tables/table3_compute_ledger.md:3; ledger/spend_ledger.csv notes "node billed whole"]. Examples: matched Qwen job 4078561: 01:48:54 = 1.815 h x 4 = 7.26 GPU-h [ledger row 73]; scaling arrays: sum of elapsed node-hours x 4 (fractions 3.49 x 4 = 13.97, +0.17 check = 14.14; sizes 6.19 x 4 = 24.76) [ledger rows 68-69]. These per-gate figures include training, generation and verification of each array task (not training alone) [scripts/gate31/loop/scaling_dec.sbatch:21-28]. Total GPU-hours of sections B+C = 99.81; of all logged jobs 3,088.38 (not itself audited) [table3_compute_ledger.md].

Per-unit costs (three numbers requested) [docs/tables/table3_compute_ledger.md:34]:

| Unit cost | Value | How measured | Includes | Excludes | Pointer |
|---|---|---|---|---|---|
| codeTLM scoring, per program | **0.0186 GPU-s** | billed GPU-hours of gate 8 divided by programs: $6.4\times3600/1{,}239{,}280=0.018591$; 6.4 = 5.94 (1.485 node-h on 16 nodes x 4 GPUs) + 0.46 (smoke test) | frozen Qwen2.5-Coder-7B bf16 forward of the FULL depth (28 layers, `AutoModel`, `output_hidden_states=True`) on the program text alone, $\le1024$ tokens, batches of $\le24{,}000$ tokens (`TOKBUDGET`) sorted by length, hidden states of layers 10, 14, 18, 22 pooled (mean without the first token and last-token), model loading, tokenisation, I/O; 16 nodes x 4 GPUs, 64 shards | the two heads (6,294,016 parameters together, no timing) and the matrix product of the scoring; problem features | [scripts/gate8/gate8_extract.py:19-20, 38-62; scripts/gate8/gate8_extract.sbatch; ledger row 21; docs/packages/P3_ablation/gate13b_report.md:33; docs/packages/P2_retrieval/gate8_gate9_report.md:12-15] |
| codeTLM decoder, per sample | **0.00437 GPU-s** | in-script wall-clock of seed 0, shard 0, round-0 decoder on E: 115 problems x 1,000 samples in 502 s on ONE GPU: $502/115{,}000=0.004365$ (small: 248 s, 0.002157; large: 1,208 s, 0.010504) | the loop of `p8_generate.py` from after model loading (`t0` set after `model.to(dev)`): reading problem features from the memory-mapped file to the GPU, batched sampling with KV cache (1,000 sequences per call), `tok.decode`, JSON write; bf16 autocast; other 3 GPUs run the other shards concurrently | model loading; encoder time for the problem features (precomputed: 0.16 GPU-h for all statements in gate 29, features shared by all arms); verification (0.0018 to 0.002 GPU-s per sample) | [scripts/gate31/p8_llm_compare.py:37; scripts/gate31/p8_generate.py:22, 26, 29; audit/A5/followup1/items_followup1.md F1-SA-13; BUNDLE_followup1.md row `g31_r0_gen_*.log`] |
| Qwen-7B sampler (matched), per sample | **0.553 GPU-s** | sum of `gpu_seconds` over the 52 `done/*.json` task records divided by 46,000 samples: $25{,}430.8/46{,}000=0.55284$ (busy time, not billed; billed would be $1.815\times4\times3600/46{,}000=0.568$) | per-chunk `dt` measured by `torch.cuda.synchronize()` around `model.generate(...)` shared equally over the chunk's samples; 193 new tokens per sample on average (8,868,983 new tokens) | model loading (done once per worker), tokenisation of prompts, `batch_decode`, verification (job 4080695, 0.43 GPU-h) | [scripts/gate31/qwen_match/qwen_worker.py:70-88, 109; scripts/gate31/p8_fig9_numbers.py:52-58; results/gate31/qwen_match/done/*.json (recomputed: 52 tasks, 46,000 samples, 25,430.8 s, 8,868,983 tokens)] |

Cost per verified hit (per-sample cost over population pass@1): codeTLM decoder $0.00437/0.005390=0.811$ GPU-s; Qwen-7B matched sampler $0.5528/0.0770=7.18$ GPU-s; ratio 8.9 [p8_fig9_numbers.py:51-66 (cost dict); fig9_numbers.md]. With the table's 1.189 GPU-s per sample for Qwen-7B the cost per hit is 15.2 [LLM_COMPARISON.md:23]. Cost per 1,000 samples of the decoder: $1000\times0.00437=4.37$ GPU-s per problem (population coverage 0.066) versus matched Qwen-7B $4\times0.553=2.21$ (coverage 0.153) [fig9_numbers.md "Coverage against GPU-seconds per problem"].

P7 gate-29 timing for comparison: generation 2,554 s on 4 GPUs for 2,261,000 samples = $2554\times4/2{,}261{,}000=0.00452$ GPU-s per sample (active run time of job logs; billed 2,573 s gives 0.0046); staged verification 1,026 node-seconds = $1026\times4/2{,}261{,}000=0.00182$ GPU-s per sample (billed 1,372 s: 0.0024); TLM reranking job billed 0.65 GPU-h for 293,594 unique programs = 0.0080 GPU-s per program (programs of 140 tokens on average) [gate29_report.md:35, 53; gate29_analyse.py:31-32 (values 2554, 1026, 2,261,000 hard-coded)]. Hence the two decoder per-sample numbers: 0.0045 (P7 decoder, split v2, 4 GPUs, whole job) and 0.00437 (P8 round-0 decoder, one shard, one GPU).

Which timer: 0.0186 = job accounting (billed); 0.00437 = in-script timer; 0.553 = in-script timer per chunk. Encoder time: NOT included in 0.00437 (features precomputed) and not applicable to 0.553; it is the whole of 0.0186.

---

## DISCREPANCY and NOT FOUND list

- **D1 (DISCREPANCY, scope of 0.0186).** The request/table describe 0.0186 as "per program for the codeTLM scoring". Code/ledger: it is billed gate-8 GPU-hours (5.94 + 0.46 smoke test = 6.4) per program of the encoder forward alone; the scoring heads are not timed. In-script active time of the same run: gate 18 reports 3.09e-05 s per token (6,846 s over 221.7M tokens), i.e. about 0.0055 GPU-s per program at 179 tokens per program (derived here), 3.4x lower than billed [docs/packages/P4_scaling/gate18_report.md:10; results/gate18/cost_model.json `7B_unscaled`]. Token counts per program differ across documents: 204 (253M tokens; gate8_gate9_report.md:12), 221.7M tokens (gate18_report.md:10), about 311 "new tokens" (gate29_report.md:53). Not reconciled in the repo.
- **D2 (DISCREPANCY, 0.00437 vs 0.0045).** 0.00437 (P8 round-0 decoder, 1 GPU shard) differs from 0.0045 (P7 decoder, whole-job active 4-GPU time, gate29_report.md:9, 35). Both stated above; they are different models and timers. The 0.00437 log (`g31_r0_gen_*.log`) is in the audit bundle, not in the repo; the repo carries only the constants `GEN_S`, `TRAIN_S` in `p8_llm_compare.py:37-38` (NOT FOUND IN REPO: the raw 502/248/1,208 s log lines).
- **D3 (DISCREPANCY, Qwen parameter counts).** `LLM_COMPARISON.md:28` says "1.54 B, 7.61 B and 32.5 B (model cards, not re-checked here)"; the code uses bytes/2 = 1.5437e9, 7.6156e9, 32.7639e9 (G3 says 32.76 B vs 32.5 B on the model card). FLOPs agree at the printed two-digit precision.
- **D4 (DISCREPANCY, "other batching").** `LLM_COMPARISON.md:62, 70` and the audit say the table's 1.189 GPU-s per sample used "other batching"; `scripts/gate2/lineages.json:6` and `gen_worker.py:99-100` give the table's Qwen-7B the same `ppb=8`, `k=8` (64 sequences per call) as the matched run. The matched run's own `lineages.json` is NOT FOUND IN REPO (loaded from the ALPS directory `qwen_match_bin`). The true differences visible in code: `MAX_NEW` 1,024 versus 512 and temperatures 0.6/1.0 versus 0.8.
- **D5 (NOT FOUND IN CODE).** Tokenizer vocabulary size of the Qwen2.5-Coder tokenizer is not stated in code; the codeTLM BPE vocabulary 16,000 is stated and read from `tok.get_vocab_size()` in the log, not in a file here.
- **D6 (NOT FOUND IN CODE).** Text-level deduplication and per-problem caps for the positive programs: searched `p8_prep.py`, `gate29_prep.py`, `gate29_train.py` for dedup/unique/distinct/cap; none for programs (only the variant cap `VRATIO`, off). The programs are all gate-2 passing programs of training problems of split v3 with $\le512$ tokens.
- **D7 (NOT FOUND IN CODE).** The preparation log of round 0 (counts 160,715 programs of at most 512 tokens, 6,688 problems, training-passing-program count before the cap); only the derived 153,551 + 7,164 and the plan text are in the repo.
- **D8 (DISCREPANCY, minor).** Per-sample GPU-s of the table's generators: `p8_llm_compare.py:24-26` averages over held-out rows (Qwen-32B 3.753, Qwen-1.5B 0.571); `gate29_baselines.py:17-19` averages over all programs of the lineage (Qwen-32B 3.732, Qwen-1.5B 0.571); P7 cost table uses 3.732 (29.0 GPU-s per hit), P8 uses 3.753 (29.2).
- **D9 (clarification, easily confused).** Two corpora: P7 decoder trained on split v2 (5,474 problems, 138,771 programs, 27.63M); P8 round-0 and scaling decoders on split v3 (6,222 problems, 153,551 programs). Split v3 puts the 1,401 held-out v2 problems outside E into training [DEFINITIONS_P8.md:11], so P8 population-weighted values (stratified from E) are not measurements on the 1,861 v2 held-out problems.
- **D10 (DISCREPANCY, prompts of the two Claude runs).** Gate 30 calibration: system prompt (7.12), user = problem text only, effort medium, `max_tokens` 16000, closed-fence regex. Gate 31 frontier: no system prompt, user = problem text + instruction, effort low, `max_tokens` 8000, open-fence regex. `gate30_report.md:11` says "the prompt of the definitions"; the prompt text is NOT FOUND in `DEFINITIONS_P8.md` (version 2), only in `gate30_claude_generate.py:8`.
- **D11 (clarification, FLOPs convention).** $N$ includes the 8.19M token embedding, position and memory-projection tables; $D$ includes `<bos>`/`<eos>` ids (not all are loss targets); 6ND omits attention-score FLOPs and the frozen-encoder forward.
- **D12 (NOT FOUND IN CODE).** The Haiku 5.5 / Fable 5.2 price per million tokens as stored numbers (only derived per-program costs and Sonnet, Opus, Fable pairs in footnote 4 of table 3). The decoder's per-token FLOP utilisation and an H100/GH200 model name are not in code beyond `Context.md:12` and `summarise_calibration.py:17`.
- **D13 (frontier statement source).** `frontier_gen.py:11` reads problem text from `../audit_workspace_A4/bundle/statements/statements.jsonl`, outside the repo.

## Verified numbers

| Value | Verified result | Pointer |
|---|---|---|
| Parameters 7.5M / 27.6M / 92M | 7,514,368 / 27,631,104 / 91,836,672 (CPU instantiation + closed form) | [scripts/gate31/p8_dec_model.py; p8_scaling_size.py:10] |
| Mid architecture | 4 layers, 8 heads, $D$ 512, $F$ 2048, dropout 0.1, pre-norm LayerNorm, GELU, learned positions, tied embeddings, memproj 3584 to 512 | [gate29_model.py:5-28] |
| Max problem tokens / program tokens | 1,023 (+1 dropped) / 512 incl. bos, eos | [gate29_featurize.py:8-11; gate29_prep.py:33] |
| Vocabulary | 16,000 (byte-level BPE), pad/bos/eos = 0/1/2 | [gate29_prep.py:27-29] |
| Training recipe | 10 epochs, batch 64, AdamW 3e-4, wd 0.01, betas (0.9, 0.98), warm-up 500, cosine floor 0.1, clip 1.0, bf16, seeds 0/1/2 | [p8_dec_train.py:8, 17-18, 36-39] |
| Rungs problems/programs/tokens | 378/7,993/1,276,104; 1,163/33,010/4,234,899; 1,930/51,034/6,857,479; 3,387/85,999/11,880,776; 6,222/153,551/21,750,629; val 7,164 | [results/gate31/scaling/partB_training_counts.json] |
| Steps per rung | 1,250; 5,160; 7,980; 13,440; 24,000 (derived) | [p8_dec_train.py:18] |
| FLOPs 27.6M all data | 6 x 27,631,104 x 217,506,290 = 3.606e16 | [fig9_numbers.json `training_flops`] |
| FLOPs 91.8M all data | 6 x 91,836,672 x 217,506,290 = 1.1985e17 | [same] |
| FLOPs rung range | 2.116e15 to 3.606e16 | [partB_decoder_scaling.json] |
| FLOPs Qwen 1.5B/7B/32B | 5.094e22 / 2.513e23 / 1.081e24 with $D=5.5\times10^{12}$ (external) | [p8_fig9_numbers.py:77-79] |
| Decoding | T 0.8, top-p 0.95, 511 new tokens, eos id 2, K=1000, bf16 | [gate29_model.py:30, 36, 42-44] |
| Estimator | unbiased $1-\binom{n-c}{k}/\binom{n}{k}$ | [gate29_analyse.py:8; p8_fig9_numbers.py:17-22] |
| Weights | population 0.1107/0.1972/0.3100/0.3821 (206, 367, 577, 711 of 1,861); equal 0.25 | [p8_fig9_numbers.py:14-24] |
| Bootstrap | 1,000 resamples within strata, `default_rng(0)` | [p8_fig9_numbers.py:23] |
| Matched Qwen-7B | T 0.8, top-p 0.95, 512 tokens, 460 x 100 = 46,000 samples | [qwen_worker.py:14; make_tasks.py:14-17] |
| Qwen table run | 1,861 problems, 16 = 8 at T 0.6 + 8 at T 1.0, 1,024 tokens | [scripts/gate2/make_tasks.py:21-23; gen_worker.py:14] |
| Frontier | `claude-sonnet-5-5`, `claude-opus-5-5`, effort low, 16 per problem, 8,000 max tokens, first fenced block | [frontier_gen.py:4, 13, 22, 31-32] |
| Last block | 106 (Sonnet), 43 (Opus) differing programs | [frontier_lastblock.py; comparison.json] |
| Gate 30 | 20 problems, 2 samples, effort medium, `claude-haiku-5-5`, `claude-sonnet-5-5`, `claude-opus-5-5`, `claude-fable-5-2` | [gate30_claude_generate.py:7-20; gate30_calib_verify.sbatch:15] |
| 0.0186 GPU-s | 6.4 x 3600 / 1,239,280 = 0.018591 (billed accounting) | [ledger row 21; gate13b_report.md:33] |
| 0.00437 GPU-s | 502 / 115,000 = 0.004365 (in-script, one GPU) | [p8_llm_compare.py:37] |
| 0.553 GPU-s | 25,430.8 / 46,000 = 0.55284 (busy) | [done/*.json; p8_fig9_numbers.py:52-58] |
| Cost per hit | 0.811 vs 7.18 GPU-s; ratio 8.9 | [fig9_numbers.md] |
| Population pass@k decoder | 0.0054, 0.0115, 0.0219, 0.0409, 0.0662 at k = 1, 4, 16, 100, 1000 | [fig9_numbers.md] |
| Novelty bins | <=0.60 / 0.60-0.90 / >0.90; held-out 35% / 60% / 4.9% | [gate29_report.md:37-44] |
| Unrelated-problem test | 0 hits in 100,000 samples vs 355 hits (12 problems) | [gate29_tables.md:23] |
| GPU-hour rule | billed node-hours x 4 GPUs | [table3_compute_ledger.md:3] |

Unverifiable from the repo: (a) Qwen2.5-Coder 5.5T training tokens (external, no source file); (b) raw generation and training logs (502, 248, 1,208, 522, 1,115, 2,785 s) and the round-0 preparation log; (c) `lineages.json` of the matched Qwen run; (d) frontier API prices (reconstructed, no invoice) and the Haiku price pair; (e) checkpoints and problem features (not shipped, hashes only: P8S-SA-9 NOT AVAILABLE); (f) the problem statements file used by `frontier_gen.py`; (g) the 989 TFLOP/s utilisation conversion (assumption). Verification of the P7 decoder's per-token timing is by job accounting only.


## §8 Statistical intervals and tests

### 8.1 Definitions of every interval type

1. **Wilson 95% score interval** for a proportion $\hat p=k/n$, $z=1.96$: 
$$c=\frac{\hat p+\frac{z^2}{2n}}{1+\frac{z^2}{n}},\qquad h=\frac{z\sqrt{\frac{\hat p(1-\hat p)}{n}+\frac{z^2}{4n^2}}}{1+\frac{z^2}{n}},\qquad [c-h,\ c+h]$$
   [figures/P1/fig2c.py:16; figures/P1/fig2f_v2.py:18; scripts/gate4/verifier_error_strata.py:22-25; scripts/gate5/gate5_adjudicate.py:26-29; figures/supp/figS7.py:79-81 (takes $\hat p$ directly)].
2. **Percentile bootstrap over problems, mean** (the default; one-level: the held-out problem is the only resampled unit, resampling with replacement, 1,000 resamples, percentile 2.5 and 97.5 of the resampled means, `numpy.random.default_rng(0)`; one generator per script advanced sequentially, so resamples differ between rows of one table): [scripts/gate16/gate16_analyse.py:10,32-34; gate13_analyse.py:9,17-19; gate13b_analyse.py:12,31-33; gate17_analyse.py:8,18-19; gate21 p5_common.py:49-51; gate29_analyse.py:10-12]. Frozen rule: "95%, bootstrap over problems, 1,000 resamples; seeds are separate points" [lock/recipe.json `intervals`]. Seeds: per-problem values are first averaged over the three seeds, then bootstrapped (seed-to-seed variance is not in these intervals) [gate16_analyse.py:27-31; gate13_analyse.py:13-15]. Problems with undefined value (NaN) are dropped (`ok` index) [gate16_analyse.py:33].
3. **Paired bootstrap for a difference**: per-problem difference $d_i=a_i-b_i$, bootstrap the mean of $d_i$ over problems, 1,000 resamples [gate13_analyse.py:20-22; gate13b_analyse.py:33; gate23_analyse.py:60,66]. In gate 23 the resample matrix is `default_rng(0).integers(0,n,(1000,n))`.
4. **Ratio-of-sums bootstrap** (clustered): gates 26 and 27 and the problem-unit rows of gate 25 sum the per-parent (per-variant) values within each held-out problem and resample problems: $\hat\mu^*=\sum_{u\in\text{resample}}S_u/\sum_{u}n_u$, `default_rng(0)`, 1,000 [scripts/gate26/gate26_analyse.py:37-42; gate27_analyse.py:71-74; gate25_analyse.py:49-53]. Gate 22 LR: ratio of resampled pooled sums, 1,000 [gate22_analyse.py:48-51].
5. **Bootstrap over parents** (gate 25 main rows): `boot`, `pboot` resample parents (variants of a problem not clustered), 1,000, `default_rng(0)` [gate25_analyse.py:44-47].
6. **Bootstrap interval of a median**: median of problem resamples, 1,000, `default_rng(0)` re-created per pair [gate23_pairwise.py:30].
7. **Bootstrap within strata** (E problems of Fig 9/S8): resample the problems of each stratum separately (1,000 resamples, `default_rng(0)`, the same resamples for every arm and weighting); pass@$k$ per problem by the unbiased estimator $1-\binom{n-c}{k}\big/\binom{n}{k}$, stratum means combined with weights (population shares or 0.25) [scripts/gate31/p8_fig9_numbers.py:23,34-41].
8. **1 s.d. over seeds** (Fig 9b, S8c): sample standard deviation `np.std(v, ddof=1)` of the equal-weighted pass@100 over the three seeds (n = 3), the point being the seed mean [scripts/gate31/p8_scaling_b.py:33; scripts/gate31/p8_scaling_size.py:38; scripts/gate31/p8_dec_grid_analyse.py:28]. Bars drawn $y\pm\text{sd}$ [figures/P7/fig9.py:60].
9. **Percentile bootstrap, 300 resamples, over parents** (Fig 2e source table): ratio of resampled sums $\sum p/\sum v$ over parents (`pid`), `default_rng(0)` global generator, percentile 2.5/97.5 [figures/P1/make_source_data.py:13,48-54].
10. **Interquartile range over problems** (Fig 7a bars; gate 22 correlations): 25th and 75th percentiles of the per-problem Spearman, no sampling model [gate22_analyse.py:25; gate23_pairwise.py:31; figures/P5/fig7.py:61].
11. **No interval**: points from audited counts (Fig 2a,b,d; Fig S1; Fig S2; Fig S3; Fig S6c "only the means were audited"; Fig 9c,d; Fig S8b,c except where noted).

### 8.2 Table: figure and panel to interval type

| Figure / panel | Interval drawn | Formula and unit | Resamples | Script:line |
|---|---|---|---|---|
| Fig 1 a,b | none | schematic | n/a | figures/P0/fig1ab.py |
| Fig 2 a, b, d | none | counts and shares | n/a | figures/P1/fig2a.py, fig2b.py, fig2d_v2.py |
| Fig 2 c left (controls) | none drawn (Wilson in the CSV, not plotted) | Wilson $k/n$ | closed form | fig2c.py:33-34; drawing :52-55 |
| Fig 2 c right (suite error) | Wilson 95% on the share of non-equivalent among adjudicated passing mutants | $k$ = not equivalent, $n$ = adjudicated, $z=1.96$ | closed form | gate4/verifier_error_strata.py:22-25,74; fig2c.py:63 |
| Fig 2 e left | percentile bootstrap over parents (the figure script's docstring says "Wilson") | ratio $\sum\text{passing}/\sum\text{variants}$ over parents | 300 | make_source_data.py:48-54; fig2e_v2.py:3,36 |
| Fig 2 e right | bootstrap bounds transformed by $x\mapsto x^{1/\text{edits}}$ (per-edit survival) | endpoints raised to $1/e$ | derived | fig2e_v2.py:24,46 |
| Fig 2 f | Wilson 95%, pairs binding every test of the other problem | $k/n$ over pairs per cosine bin | closed form | fig2f_v2.py:18-23,35-36 |
| Fig 3 a-d | bootstrap 95% over problems of seed 0 only, drawn at the tip of the three-seed mean | mean of per-problem values, 1,000 | 1,000, `default_rng(seed)` | gate9/gate9_heads.py:23,240-253,379-380; figures/P2/fig3.py:19 (`trained`: point = mean of 3 seeds, interval = seed 0) |
| Fig 3 (matched accuracy bars) | hard-coded intervals 0.652 (0.639 to 0.664), frozen 0.568 (0.555 to 0.581), unrelated problem 0.596 (0.587 to 0.606), frozen 0.492 (0.478 to 0.505) | bootstrap over problems of gates 17 and 13 | 1,000 | figures/P2/fig3.py:22 |
| Fig 4 a-d | bootstrap over the 1,150 held-out problems of the seed-averaged per-problem value | percentile | 1,000 | gate13_analyse.py:9,17-19; fig4.py:36-39 |
| Fig 5 a, b | bootstrap over held-out problems (interval only at the extreme caps of panel a) | per cell | 1,000 | gate16_analyse.py:32-35; figures/P4/fig5.py:61-65 |
| Fig 5 c | bootstrap over problems; 1.5B and 32B no-training points have no interval; 7B no-training from gate 13 `ref_frozen` | per cell | 1,000 | gate17_analyse.py:18-19; fig5.py:88-95 |
| Fig 6 a, b, c, d | bootstrap over problems for $k\le8$ and calls; none for $k=16,32$ | mean of per-problem solved@k or calls | 1,000 | p5_common.py:49-51; gate21_analyse.py:9; fig6.py:32-37,92-94 |
| Fig 7 a | IQR bars (median per pair); bootstrap CI of the median only in source data | Spearman per problem | 1,000 (median CI) | gate23_pairwise.py:30-31; fig7.py:61 |
| Fig 7 b | bootstrap over 1,150 problems, ratio of pooled sums (LR) | $\mathrm{TPR}/\mathrm{FPR}$ | 1,000 | gate22_analyse.py:48-51; fig7.py:70-73 |
| Fig 7 c | none (no interval of the absolute value in the tables) | | | fig7.py:91 |
| Fig 7 d | paired bootstrap over 300 problems, change in solved@1 vs judge alone | $\Delta_i$, mean | 1,000 | gate23_analyse.py:60,66 |
| Fig 8 a, b | bootstrap over held-out problems, ratio of sums over parents (AUC per parent group) | per problem sums | 1,000 | gate26_analyse.py:37-39 |
| Fig 8 c | bootstrap over held-out problems, ratio of sums over variants | | 1,000 | gate27_analyse.py:71-74 |
| Fig 8 d | bootstrap over parents (main rows); problem-unit version reported beside | | 1,000 | gate25_analyse.py:44-53 |
| Fig 9 a | pass@1 0.0053 (0.0030 to 0.0081), pass@1000 0.0580 (0.0467 to 0.0693): bootstrap over the 1,861 held-out problems of the per-problem unbiased pass@k, hard-coded in the figure | | 1,000 | gate29_analyse.py:8,11-12; figures/P7/fig9.py:40 |
| Fig 9 b | $\pm1$ s.d. over 3 seeds ($n-1$ denominator) | | none | p8_scaling_b.py:33; fig9.py:60 |
| Fig 9 c, d | none drawn | | | fig9.py (no `whisk` call outside panel b) |
| Fig S1, S2, S3 | none | counts | | figures/supp/figS1-3.py |
| Fig S4 a-c | bootstrap over held-out problems of the specification-test statistic (pair mean, then program mean, then problem mean) | 1,000 | gate13b_analyse.py:12,31-33; figS4.py:56,77 |
| Fig S5 a | bootstrap over held-out problems (per rung); fitted curves have no interval | 1,000 | gate16_analyse.py:32-35; figS5.py:37-38 |
| Fig S5 b | bootstrap of the OLS coefficients over 1,150 problems, converted to points per doubling (DERIVED) | $100\ln2\times$ slope | 1,000 | gate16_analyse.py:69-71; figS5.py:45-50 |
| Fig S5 c | bootstrap over problems of level 3 per cell; trend line has no interval | 1,000 | gate18_analyse.py:132-137; figS5.py:60-65 |
| Fig S6 a, d, b | none (b is a closed-form projection) | | | figures/supp/figS6.py |
| Fig S6 c | none (means only) | | | figS6.py:4 |
| Fig S7 a | bootstrap LR of the combination (gate 22); solo bar has none | 1,000 | gate22_analyse.py:48-51 |
| Fig S7 b, c | none | | | figS7.py |
| Fig S7 d | Wilson 95% with $n=222$ applied to the problem-level solved@1 (a mean over 200 draws, not a Bernoulli count): DERIVED, not audited | closed form | figS7.py:79-84 |
| Fig S8 a | per-stratum values (audited), no interval drawn | | figS8.py |
| Fig S8 c | ±1 s.d. over seeds | | p8_dec_grid_analyse.py:28 |

Derived or not separately audited intervals to flag: Fig S7d Wilson (a proportion interval on a mean of fractional values), Fig S5b per-doubling conversions (rounded slopes), Fig 2e right (transformed bounds), Fig 3 asymmetry (three-seed mean with the seed-0 interval) and Fig 9a hard-coded values.

### 8.3 Discrepancies and caveats in the statistics (consolidated)

- DISCREPANCY: Fig 2e docstring says "95% Wilson intervals as in the source table" [figures/P1/fig2e_v2.py:3]; the source table `source_data/P1/fig2f_passing_share_by_arm_and_edit_distance.csv` holds a 300-resample percentile bootstrap over parents [figures/P1/make_source_data.py:48-54]. Fig 2f and 2c-right do use Wilson.
- DISCREPANCY: gate 16 docstring "the same resample for every cell" vs one shared sequential generator [scripts/gate16/gate16_analyse.py:3,10,34].
- DISCREPANCY: 200 (not 1,000) bootstrap resamples for the leave-one-rung-out intervals [scripts/gate16/gate16_analyse.py:96]; 300 for Fig 2e [make_source_data.py:52].
- Level-3 per-cell intervals resample the 1,135 problems with a defined level 3 [gate16_analyse.py:33], while the regression and LORO bootstraps resample all 1,150 indices and use `nanmean` inside [:69,96]; gate 18 text says "1,150 held-out problems".
- The shared generator means that the draws of one table are one stream; intervals of different rows are therefore not paired by construction. For gate 23 and gate 22 the matrix is regenerated or fixed per arm (see above).
- Gate 29 note: the interval ends of the 300-problem sample row move by up to 0.0066 with `PYTHONHASHSEED` (set iteration), audit tolerance 0.007 [scripts/gate29/gate29_analyse.py:20].
- Seeds: intervals over problems exclude seed variance; seed variance appears as separate points (gate 16 regressions) or as s.d. over 3 seeds (Fig 9b).
- Headline seed: gates 21-23 use seed 0 of the Lock heads for codeTLM; the mean of three seeds is not used as the headline (disclosed) [DEFINITIONS.md].
- gate 20 / Fig S6 text says 20 generated inputs; the analysis used 10 (see §6.4.2).

### 8.4 Verified numbers (§8)

| Quantity | Value | Pointer |
|---|---|---|
| Bootstrap resamples (default) | 1,000, `numpy.random.default_rng(0)` | recipe.json `intervals`; gate scripts above |
| Wilson z | 1.96 | fig2c.py:16 |
| LORO bootstrap resamples | 200 | gate16_analyse.py:96 |
| Fig 2e bootstrap resamples | 300 | make_source_data.py:52 |
| Held-out problems | 1,861 total; 1,150 with a correct program; 1,135 with a defined level 3 | recipe.json; gate16 npz |
| Seeds for s.d. | 3, `ddof=1` | p8_scaling_b.py:33 |
| Fig 9a pass@1000 | 0.0580 (0.0467 to 0.0693), 108 of 1,861 problems | fig9.py:40; gate29_report.md |
| Gate 23 paired intervals | 1,000 resamples of 300 (pool 112) or 222 (pool 16) problems | gate23_analyse.py:60 |

Not verifiable from the code: the numerical equality of the "Wilson" labelled Fig 2e values with any Wilson formula (they are not Wilson); the A1 bundle-level inputs behind `verifier_error_strata.json` (bundle is outside the repository, `results/gate4/verifier_error_strata.json` holds the output); hard-coded constants in figure scripts (fig3.py:22, fig9.py:40) are traceable only to result tables, not recomputed by the figure scripts.


## §9 Build your own TLM (BYO-TLM): a one-page, domain-agnostic recipe distilled from this codebase

Every number below is one of the verified values of §1 to §8 or of Supplementary Tables ST2, ST3 and ST6; the section in brackets says where the exact specification is. Nothing here is a claim beyond what was run for code; transfer to another domain is a design statement, not a measurement.

**9.1 The three tensors.** A thermodynamic language model (TLM) needs a table of verified outcomes and nothing else that a lab does not already own:

1. `problem_spec[p]`: the text of the specification of problem $p$ (here a programming problem with its statement; a protein target or an assay description elsewhere).
2. `candidate[c]`: the text of a candidate $c$ (here a program; a sequence or a molecule elsewhere), with a set of passing candidates per problem and failing candidates of the same problem.
3. `verdict[p, c]` $\in \{\text{binder}, \text{partial binder}, \text{non-binder}\}$ from a binary or fractional verifier: here the fraction of the tests of $p$ that the program $c$ passes (binder = every test; §1). The verifier's own error rate bounds every label and must be measured and stated (controls and adjudication; ST1: 11.6% false pass among adjudicated declared-break variants that pass every test of the generated suite, 8.0% after the suites are strengthened).

**9.2 The score and the dual-tower recipe [§4, §5].** Freeze one open encoder (here Qwen2.5-Coder-7B, bf16, `hidden_states[18]` of 28 blocks, at most 1,024 tokens, mean over the tokens without the first token, per-dimension standardisation with the statistics of the training problems and programs). Train two small heads, one per side, $3584 \to 768 \to 512$ with GELU and dropout 0.1 (3,147,008 parameters each; 6,294,016 for the pair), and score by the cosine $s(p,c)=\langle \hat u_p,\hat v_c\rangle$ of the two L2-normalised 512-vectors with a learned temperature $\tau$ (initial 0.07; learned 0.0667 in the locked heads). The loss is the symmetric InfoNCE of §5: for each problem the numerator contains up to four passing programs (the positive set), the partition function contains up to 16 failing programs of the same problem and the in-batch negatives (128 problems from 128 different clusters per batch), a hidden-positive mask removes from the denominator the candidates of any other problem whose tests a program of the query's problem passes (hidden positives), and both directions (problem to program and program to problem) are averaged. AdamW, learning rate 5e-4, weight decay 0.01, cosine schedule with 5% warm-up over 10 epochs, seeds 0, 1 and 2; the epoch of the lock is 3 (129 optimiser steps). Only the heads train: 6 million of 7.6 billion parameters.

**9.3 What mattered and what did not (ST2, Figure 4; mean of three seeds, pass-vs-fail accuracy, lineage-matched, chance 0.5).** The full model reaches 0.653. Removing the failing programs of the same problem as negatives gives 0.574 and removing the verifier labels 0.585 (both $-0.07$ to $-0.08$); the pointwise head 0.637; an uncertified pool 0.640. Removing the learned temperature (fixed 0.07), one of the two directions, the basin term or the variant positives changes level 3 by at most 0.004 (0.649 to 0.655) although it changes the tolerance and retrieval metrics. The four alternative objectives (CLIP-like, CLM-like, EBT-like, JEPA-like) reach 0.514 to 0.550. The data design (verified labels, hard same-problem negatives) decides; the loss details do not. Always report the random level next to every number and hold out whole clusters of problems, not single problems (§1: split v2 links problems at problem cosine 0.70 and word 3-gram Jaccard 0.3).

**9.4 How it scales (ST3, Figure 5, Figure S5).** Level 3 rises with the number of training problems and saturates in the number of programs per problem at about four (cap 4). Over the 30 cells of gate 16 at matched gradient steps, the diversity regression $\text{level 3}=a+b\ln V+d\ln N$ gives $b=0.0042$ (0.0023 to 0.0060) for volume and $d=0.0046$ (0.0016 to 0.0077) for the number of problems at matched volume; at matched epochs $b=-0.0022$ and $d=0.0297$. The three curve forms (logarithm, saturating exponential, power law) are not separated over 4.6 doublings (mean leave-one-rung-out errors 0.0037, 0.0049, 0.0032). Add problems, not samples of the same problem; the trend is local and no law is claimed.

**9.5 The minimal perturbation assay [§3, §5, Figure 8].** Take the verified candidates of the table, make every single-token substitution at every position, run the verifier, and classify positions as essential (no alternative passes every test), mutable interface or neutral by the Boolean rules of §3. The same cosine score separates variants that keep every test from those that break one (single-token AUC 0.896 for codeTLM against 0.508 for the language model's own likelihood ratio, `Qwen-7B (1-body)`); the 1-body score adds nothing where the pair score does.

**9.6 The minimal decoder [§7, Figure 9].** A cross-attention autoregressive decoder (the codeTLM decoder) conditioned on the unpooled layer-18 problem token states, trained from random initialisation on verified passing programs only: 27,631,104 parameters at the default size (4 layers, 8 heads, model width 512, feed-forward 2,048, dropout 0.1, pre-norm LayerNorm, GELU, learned positions, tied embeddings, a 3584 to 512 memory projection of the problem token states; §7 gives the exact count arithmetic for 7.5M, 27.6M and 91.8M). On 460 unseen problems in four strata it solves 6.6% at 1,000 samples (population-weighted pass@1000); its value is per verified hit and per GPU-second, not per problem solved (ST6). State the training FLOPs with the arithmetic ($6ND$), and mark any external token count as an input.

**9.7 Four checks before any claim.** (i) A random level and a frozen-encoder level next to every number (ST2A, ST3A). (ii) The verifier's false-pass rate by suite strength (ST1). (iii) A control with an unrelated problem for every score that uses the problem (ST2A, ST2C slot swap). (iv) Name the split and the weighting (v2 or v3; population-weighted or equal-weighted) in every caption (ST7).

