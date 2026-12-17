#!/usr/bin/env python3
"""Sandbox copy. Fork-based verifier: one pre-warmed interpreter per worker, a forked child per test.

The subprocess verifier starts a fresh interpreter for every test, and that startup is bound by shared file-system access on the
compute nodes. Here the standard library is imported once per worker and each test runs in a forked child with its own resource
limits, stdin and stdout redirected to files on node-local memory, and a wall-clock limit enforced through a pidfd.
Verdicts are 'pass', 'wrong_answer', 'runtime_error' or 'timeout', as in verify_bench.py.
"""
import collections, array, bisect, copy, datetime, decimal, fractions, functools, heapq, io, itertools, math, operator, os, random, re, resource, select, signal, string, sys, tempfile, time, typing  # noqa: F401  pre-warmed

def _child(code_obj, in_path, out_path, tl):
    def finish(code):
        try:
            sys.stdout.flush()
        except BaseException:
            pass
        os._exit(code)
    try:
        os.setsid()
        resource.setrlimit(resource.RLIMIT_NPROC, (64, 64))
        resource.setrlimit(resource.RLIMIT_AS, (2 << 30, 2 << 30))
        resource.setrlimit(resource.RLIMIT_CPU, (int(tl) + 1, int(tl) + 1))
        resource.setrlimit(resource.RLIMIT_FSIZE, (10_000_000, 10_000_000))
        fd = os.open(in_path, os.O_RDONLY); os.dup2(fd, 0); os.close(fd)
        fd = os.open(out_path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600); os.dup2(fd, 1); os.close(fd)
        fd = os.open(os.devnull, os.O_WRONLY); os.dup2(fd, 2); os.close(fd)
        os.closerange(3, 4096)  # nothing inherited from the worker, including its channel to the parent, survives into the program
        sys.stdin = open(0, "r", encoding="utf-8", errors="replace", closefd=False)
        sys.stdout = open(1, "w", encoding="utf-8", closefd=False)
        sys.stderr = open(os.devnull, "w")
        sys.setrecursionlimit(1000)
        exec(code_obj, {"__name__": "__main__", "__builtins__": __builtins__})
        finish(0)
    except SystemExit as e:
        finish(0 if e.code in (None, 0) else 1)
    except BaseException:
        if os.environ.get("VF_DEBUG"):
            import traceback
            with open(out_path + ".err", "w") as f:
                traceback.print_exc(file=f)
        finish(1)

def run_tests(code, tests, tl, workdir, after_test=None, hashes=False):
    try:
        code_obj = compile(code, "p.py", "exec")
    except BaseException:
        return (["runtime_error"] * len(tests), [""] * len(tests)) if hashes else ["runtime_error"] * len(tests)
    in_path, out_path = os.path.join(workdir, "in"), os.path.join(workdir, "out")
    verdicts, hs = [], []
    for t in tests:
        if after_test:
            after_test()
        with open(in_path, "w") as f:
            f.write(t["i"])
        pid = os.fork()
        if pid == 0:
            _child(code_obj, in_path, out_path, tl)
        pfd = os.pidfd_open(pid)
        ready, _, _ = select.select([pfd], [], [], tl)
        if not ready:
            try:
                os.killpg(pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            os.waitpid(pid, 0)
            os.close(pfd)
            verdicts.append("timeout"); hs.append("")
            continue
        _, status = os.waitpid(pid, 0)
        os.close(pfd)
        if os.waitstatus_to_exitcode(status) != 0:
            verdicts.append("runtime_error"); hs.append("")
            continue
        with open(out_path, "r", errors="replace") as f:
            toks = f.read().split()
        verdicts.append("pass" if toks == t["o"].split() else "wrong_answer")
        if hashes:
            import hashlib
            joined = " ".join(toks)
            hs.append(joined[:200000] if hashes == "text" else hashlib.blake2b(joined.encode("utf-8", "replace"), digest_size=6).hexdigest())
    if after_test:
        after_test()
    return (verdicts, hs) if hashes else verdicts

_WORKDIR = None

def run_job_fast(job):
    """Same signature as verify_bench.run_job: (kind, pid, code, tests, time_limit) -> (kind, pid, verdicts)."""
    global _WORKDIR
    kind, pid, code, tests, tl = job
    if _WORKDIR is None:
        _WORKDIR = tempfile.mkdtemp(prefix="vf_", dir="/tmp")
    return kind, pid, run_tests(code, tests, tl, _WORKDIR)
