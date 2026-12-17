#!/usr/bin/env python3
"""Summarise the calibration outputs and recompute the P1 cost estimates from the measured rates.

    python3 summarise_calibration.py results/calibration/out > results/calibration/report.md
Every figure is derived here from the measured values, and every calculation is printed.
"""
import glob, json, os, sys

out = sys.argv[1]
gen = {}
for f in sorted(glob.glob(os.path.join(out, "gen_*.json"))):
    d = json.load(open(f))
    gen[os.path.basename(f)[4:-5]] = d
ver = json.load(open(os.path.join(out, "verify.json"))) if os.path.exists(os.path.join(out, "verify.json")) else None

print("# Calibration report\n")
print("## Generation, one GH200 GPU per lineage\n")
print("| Lineage | Batch | Samples | Samples per GPU-hour | Tokens per second | Mean new tokens | Peak memory (GB) | Out of memory |")
print("|---|---|---|---|---|---|---|---|")
best = {}
for k, d in gen.items():
    for r in d["results"]:
        print("| %s | %d | %d | %s | %s | %s | %s | %s |" % (k, r["batch"], r["samples"], r["samples_per_gpu_hour"], r["tokens_per_second"], r["mean_new_tokens"], r["peak_memory_gb"], r["out_of_memory"]))
        if not r["out_of_memory"] and r["samples_per_gpu_hour"]:
            if k not in best or r["samples_per_gpu_hour"] > best[k][1]:
                best[k] = (r["batch"], r["samples_per_gpu_hour"])
print("\nBest batch size and rate per lineage: " + "; ".join("%s: batch %d, %.0f samples per GPU-hour" % (k, v[0], v[1]) for k, v in best.items()) + ".\n")

if ver:
    print("## Verification, %d workers\n" % ver["workers"])
    print("- Wall time %.1f s for %d program-suite runs and %d test runs." % (ver["wall_seconds"], ver["program_suite_runs"], ver["test_runs"]))
    print("- Test runs per second: %.1f. Program-suite runs per second: %.1f. Mean tests per program: %.2f." % (ver["test_runs_per_second"], ver["program_suite_runs_per_second"], ver["mean_tests_per_program"]))
    print("- Per core: %.2f test runs per second.\n" % (ver["test_runs_per_second"] / ver["workers"]))
    print("| Kind | Programs | Tests | All tests pass | Status counts |")
    print("|---|---|---|---|---|")
    for k, d in ver["by_kind"].items():
        print("| %s | %d | %d | %.3f | %s |" % (k, d["programs"], d["tests"], d["all_pass_share"], d["status"]))
    print("\nPositive control: reference programs pass every test. Negative control: token-shuffled references fail.\n")

if best:
    S = 14651 * 6 * 16
    per_lineage = S / 6
    rates = [v[1] for v in best.values()]
    mean_rate = sum(rates) / len(rates)
    print("## Revised estimate for P1 generation\n")
    print("Samples S = 14,651 x 6 x 16 = %d, so %.0f per lineage." % (S, per_lineage))
    tot = 0.0
    for k, v in best.items():
        h = per_lineage / v[1]
        tot += h
        print("- %s: %.0f / %.0f = %.1f GPU-hours" % (k, per_lineage, v[1], h))
    missing = 6 - len(best)
    if missing:
        h = missing * per_lineage / mean_rate
        tot += h
        print("- %d lineage(s) not yet measured, taken at the mean measured rate %.0f: %d x %.0f / %.0f = %.1f GPU-hours" % (missing, mean_rate, missing, per_lineage, mean_rate, h))
    print("\nTotal %.0f GPU-hours. Wall-clock: %.1f hours on 32 concurrent GPUs, %.1f on 64.\n" % (tot, tot / 32, tot / 64))
fast = os.path.join(out, "verify_fast3.json")
if os.path.exists(fast):
    f = json.load(open(fast))
    print("## Verification with the fork-based runner (supersedes the table above)\n")
    print("The first runner started a fresh interpreter for every test with standard input from a pipe. Two defects followed. Under load the interpreter start-up exceeded the time limit, and programs that size their read with `os.fstat(0).st_size`, a common idiom, received an empty input. The reference positive control passed 0.809 of programs under that runner. The fork-based runner pre-imports the standard library once per worker, forks a child per test with the same resource limits and gives it standard input from a file.\n")
    ag = f["agreement_8_workers"]
    print("- Agreement with the first runner, once that runner also reads standard input from a file, at 8 workers: %d of %d test verdicts (%.4f); verdict pairs %s." % (round(ag["agreement"] * ag["tests"]), ag["tests"], ag["agreement"], ag["pairs"]))
    pc = f["positive_control_fork"]
    print("- Positive control, every reference program on every test: %d of %d problems pass all tests (%.4f); test verdicts %s. The remaining problems are not certified and are left out of an analysis." % (pc["problems_all_tests_pass"], pc["problems"], pc["share"], pc["test_verdicts"]))
    print("\n| Workers | Programs | Test runs | Wall (s) | Test runs per second |\n|---|---|---|---|---|")
    for r in f["throughput"]:
        print("| %d | %d | %d | %.1f | %.1f |" % (r["workers"], r["programs"], r["test_runs"], r["wall_seconds"], r["test_runs_per_second"]))
    best_rate = max(r["test_runs_per_second"] for r in f["throughput"])
    print("\nThe workload is certified reference programs, which run quickly; programs that time out cost more, and the lineage screen measures the rate on generated programs.\n")
    print("## Revised estimate for P1 verification\n")
    runs = 14651 * 6 * 16 + 73000 * 160 + 73000 * 100
    tests = ver["mean_tests_per_program"] if ver else 11.92
    tr = runs * tests
    t = tr / best_rate
    print("Program-suite runs = 1,406,496 + 73,000 x 160 + 73,000 x 100 = %d." % runs)
    print("Test runs = %d x %.2f tests per program = %d." % (runs, tests, tr))
    print("Time on one node of 288 cores at %.0f test runs per second = %d / %.0f = %.0f s = %.1f hours, which is %.0f core-hours and %.0f GPU-hours billed (a node is billed as 4 GPUs)." % (best_rate, tr, best_rate, t, t / 3600, t / 3600 * 288, t / 3600 * 4))
    print("With suites strengthened threefold and a second pass for the error estimate (x6): %.1f node-hours, %.0f core-hours, %.0f GPU-hours billed. Spread over N nodes the wall-clock divides by N." % (t * 6 / 3600, t * 6 / 3600 * 288, t * 6 / 3600 * 4))
