#!/usr/bin/env python3
"""A pool of sandboxed verification workers.

Each worker is one `bwrap` process: its own user, process, network, IPC and UTS namespaces; the host file system read-only and
reduced to the system directories and the Python environment (no home, scratch or project directories); a private memory-backed
/tmp of limited size; killed when the parent dies. Programs run as children of the worker with address-space, CPU, file-size and
process-count limits and with only standard input, output and error. The parent talks to a worker through its standard input and
output, one JSON line each way. A worker that dies or does not answer is replaced and its job is recorded as `worker_failed`.
"""
import json, os, subprocess, sys
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
PY = "/path/to/uenv/env/default/bin/python3"
TMP_BYTES = 256 << 20
WORK_BYTES = 64 << 20

def command():
    c = ["bwrap", "--unshare-user", "--unshare-pid", "--unshare-net", "--unshare-ipc", "--unshare-uts", "--die-with-parent", "--new-session",
         "--ro-bind", "/usr", "/usr", "--ro-bind", "/lib", "/lib", "--ro-bind", "/lib64", "/lib64", "--ro-bind", "/bin", "/bin", "--ro-bind", "/sbin", "/sbin",
         "--ro-bind", "/etc", "/etc", "--ro-bind", "/path/to/uenv", "/path/to/uenv", "--proc", "/proc", "--dev", "/dev",
         "--size", str(TMP_BYTES), "--tmpfs", "/tmp", "--size", str(WORK_BYTES), "--tmpfs", "/sbx/work",
         "--ro-bind", os.path.join(HERE, "sandbox_worker.py"), "/sbx/sandbox_worker.py", "--ro-bind", os.path.join(HERE, "verify_fast.py"), "/sbx/verify_fast.py",
         "--chdir", "/tmp", "--clearenv", "--setenv", "PATH", "/usr/bin:/bin", "--setenv", "HOME", "/tmp", "--setenv", "PYTHONDONTWRITEBYTECODE", "1",
         PY, "-I", "/sbx/sandbox_worker.py"]
    return c

class Worker:
    def __init__(self):
        self.p = None
        self.start()
    def start(self):
        self.p = subprocess.Popen(command(), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, bufsize=1)
    def run(self, jid, code, tests, tl, hashes=False):
        wait = tl * len(tests) + 20
        try:
            self.p.stdin.write(json.dumps({"id": jid, "code": code, "tests": tests, "tl": tl, "hashes": hashes}) + "\n")
            self.p.stdin.flush()
            import select
            r, _, _ = select.select([self.p.stdout], [], [], wait)
            line = self.p.stdout.readline() if r else ""
            if line:
                m = json.loads(line)
                return (m["verdicts"], m["hashes"]) if hashes else m["verdicts"]
        except (BrokenPipeError, ValueError, OSError):
            pass
        self.p.kill(); self.p.wait()
        self.start()
        return (["worker_failed"] * len(tests), [""] * len(tests)) if hashes else ["worker_failed"] * len(tests)

    def run_group(self, codes, tests, tl):
        """Several programs against one suite: the suite crosses the channel once. Returns one verdict list per program."""
        wait = tl * len(tests) * len(codes) + 20
        try:
            self.p.stdin.write(json.dumps({"id": 0, "codes": codes, "tests": tests, "tl": tl}) + "\n")
            self.p.stdin.flush()
            import select
            r, _, _ = select.select([self.p.stdout], [], [], wait)
            line = self.p.stdout.readline() if r else ""
            if line:
                return json.loads(line)["verdicts"]
        except (BrokenPipeError, ValueError, OSError):
            pass
        self.p.kill(); self.p.wait()
        self.start()
        return [["worker_failed"] * len(tests) for _ in codes]

_W = None

def _init():
    global _W
    _W = Worker()

def run_job(job):
    """job = (key, code, tests, time_limit[, want_hashes]); returns (key, verdicts) or (key, (verdicts, hashes))."""
    key, code, tests, tl = job[:4]
    return key, _W.run(0, code, tests, tl, hashes=len(job) > 4 and job[4])

def pool(n):
    return Pool(n, initializer=_init)

def run_group_job(job):
    """job = (key, codes, tests, time_limit); returns (key, list of verdict lists)."""
    key, codes, tests, tl = job
    return key, _W.run_group(codes, tests, tl)
