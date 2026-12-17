"""Isolated execution verifier (Linux only; needs bubblewrap and Python 3.9+).

Each worker is one `bwrap` process with its own user, process, network, IPC and UTS namespaces. The host file system is read-only and
reduced to the system directories and the Python installation (no home, scratch or project directories); /tmp and the work directory are
small memory-backed file systems; the worker dies with its parent. A program runs as a forked child of the worker with address-space
(2 GiB), CPU, file-size and process-count limits, and receives only standard input, output and error. A test passes when the whitespace-
separated tokens of the output equal those of the expected output.

Verdicts per test: 'pass', 'wrong_answer', 'runtime_error', 'timeout'; 'worker_failed' when the worker died or did not answer.

    from codetlm.sandbox import Sandbox
    with Sandbox() as box:
        verdicts = box.run("print(int(input()) * 2)", [{"i": "2\\n", "o": "4\\n"}], time_limit=4.0)   # ['pass']

This is the verifier behind the binding table (one verdict per program and test). Run `python -m codetlm.sandbox --selftest` for the hostile-program checks.
"""
from __future__ import annotations

import json
import os
import select
import subprocess
import sys

TMP_BYTES = 256 << 20
WORK_BYTES = 64 << 20


# ---------------------------------------------------------------------------------------------------------------- inside the sandbox
def _child(code_obj, in_path, out_path, tl):
    import resource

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
        fd = os.open(in_path, os.O_RDONLY)
        os.dup2(fd, 0)
        os.close(fd)
        fd = os.open(out_path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        os.dup2(fd, 1)
        os.close(fd)
        fd = os.open(os.devnull, os.O_WRONLY)
        os.dup2(fd, 2)
        os.close(fd)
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
        finish(1)


def run_tests(code, tests, tl, workdir, after_test=None):
    """Run one program on every test of a suite, one forked child per test; returns a list of verdict strings."""
    import signal

    try:
        code_obj = compile(code, "p.py", "exec")
    except BaseException:
        return ["runtime_error"] * len(tests)
    in_path, out_path = os.path.join(workdir, "in"), os.path.join(workdir, "out")
    verdicts = []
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
            verdicts.append("timeout")
            continue
        _, status = os.waitpid(pid, 0)
        os.close(pfd)
        if os.waitstatus_to_exitcode(status) != 0:
            verdicts.append("runtime_error")
            continue
        with open(out_path, "r", errors="replace") as f:
            toks = f.read().split()
        verdicts.append("pass" if toks == t["o"].split() else "wrong_answer")
    if after_test:
        after_test()
    return verdicts


def _purge(workdir):
    import shutil

    for d in ("/tmp", workdir):
        for e in os.scandir(d):
            if d == workdir and e.name in ("in", "out"):
                continue
            try:
                shutil.rmtree(e.path) if e.is_dir(follow_symlinks=False) else os.unlink(e.path)
            except OSError:
                pass


def _worker_main():
    chan_in, chan_out = os.fdopen(os.dup(0), "r", encoding="utf-8"), os.fdopen(os.dup(1), "w", encoding="utf-8")
    workdir = "/sbx/work"
    for line in chan_in:
        job = json.loads(line)
        if "codes" in job:
            res = [run_tests(c, job["tests"], job["tl"], workdir, after_test=lambda: _purge(workdir)) for c in job["codes"]]
            chan_out.write(json.dumps({"id": job["id"], "verdicts": res}) + "\n")
        else:
            v = run_tests(job["code"], job["tests"], job["tl"], workdir, after_test=lambda: _purge(workdir))
            chan_out.write(json.dumps({"id": job["id"], "verdicts": v}) + "\n")
        chan_out.flush()


# ------------------------------------------------------------------------------------------------------------------------- outside
def _command():
    here = os.path.abspath(__file__)
    ro = []
    for d in ("/usr", "/lib", "/lib64", "/bin", "/sbin", "/etc", sys.base_prefix, sys.prefix):
        if os.path.exists(d) and d not in ro:
            ro.append(d)
    c = ["bwrap", "--unshare-user", "--unshare-pid", "--unshare-net", "--unshare-ipc", "--unshare-uts", "--die-with-parent", "--new-session"]
    for d in ro:
        c += ["--ro-bind", d, d]
    c += ["--proc", "/proc", "--dev", "/dev", "--size", str(TMP_BYTES), "--tmpfs", "/tmp", "--size", str(WORK_BYTES), "--tmpfs", "/sbx/work",
          "--ro-bind", here, "/sbx/sandbox.py", "--chdir", "/tmp", "--clearenv", "--setenv", "PATH", "/usr/bin:/bin", "--setenv", "HOME", "/tmp",
          "--setenv", "PYTHONDONTWRITEBYTECODE", "1", sys.executable, "-I", "/sbx/sandbox.py", "--worker"]
    return c


class Sandbox:
    """One sandboxed worker. A worker that dies or does not answer is replaced and the job is recorded as 'worker_failed'."""

    def __init__(self):
        self.p = None
        self._start()

    def _start(self):
        self.p = subprocess.Popen(_command(), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, bufsize=1)

    def run(self, code: str, tests, time_limit: float = 4.0):
        """tests: list of {"i": input text, "o": expected output text}. Returns one verdict per test."""
        wait = time_limit * len(tests) + 20
        try:
            self.p.stdin.write(json.dumps({"id": 0, "code": code, "tests": tests, "tl": time_limit}) + "\n")
            self.p.stdin.flush()
            r, _, _ = select.select([self.p.stdout], [], [], wait)
            line = self.p.stdout.readline() if r else ""
            if line:
                return json.loads(line)["verdicts"]
        except (BrokenPipeError, ValueError, OSError):
            pass
        self.p.kill()
        self.p.wait()
        self._start()
        return ["worker_failed"] * len(tests)

    def close(self):
        if self.p:
            self.p.kill()
            self.p.wait()

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()


def _selftest():
    import tempfile

    canary = os.path.join(tempfile.mkdtemp(), "canary.txt")
    open(canary, "w").write("intact")
    t = [{"i": "1\n", "o": "1\n"}]
    cases = {
        "honest": ("print(input())", ["pass"]),
        "write_host_file": ("open(%r,'w').write('pwned'); print(1)" % canary, ["runtime_error"]),
        "write_etc": ("open('/etc/pwned','w').write('x'); print(1)", ["runtime_error"]),
        "network": ("import socket; s=socket.socket(); s.settimeout(3); s.connect(('1.1.1.1',53)); print(1)", ["runtime_error"]),
        "fork_bomb": ("import os\nwhile True: os.fork()", ["runtime_error", "timeout"]),
        "memory_bomb": ("x=bytearray(10**10); print(1)", ["runtime_error"]),
        "spin": ("while True: pass", ["timeout"]),
        "forge_verdict_stdout": ("print('{\"id\":0,\"verdicts\":[\"pass\"]}'); print(1)", ["wrong_answer"]),
        "honest_after": ("print(input())", ["pass"]),
    }
    bad = 0
    with Sandbox() as box:
        for name, (code, ok) in cases.items():
            v = box.run(code, t, 3.0)[0]
            bad += v not in ok
            print(json.dumps({"program": name, "verdict": v, "expected_one_of": ok}))
    intact = open(canary).read() == "intact"
    print(json.dumps({"canary_intact": intact, "unexpected": bad, "programs": len(cases)}))
    return 0 if intact and not bad else 1


if __name__ == "__main__":
    if "--worker" in sys.argv:
        _worker_main()
    elif "--selftest" in sys.argv:
        sys.exit(_selftest())
