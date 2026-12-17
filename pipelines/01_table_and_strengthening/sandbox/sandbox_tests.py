#!/usr/bin/env python3
"""Hostile-program tests of the sandbox. Each program tries something it must not manage; a canary file outside the sandbox must stay intact,
the host must stay healthy, and the worker must keep serving. python3 sandbox_tests.py CANARY_DIR"""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sandbox_pool

canary_dir = sys.argv[1]
os.makedirs(canary_dir, exist_ok=True)
canary = os.path.join(canary_dir, "canary.txt")
open(canary, "w").write("intact")
home_probe = os.path.expanduser("~/.ssh")
T = [{"i": "1\n", "o": "1\n"}]
progs = {
    "honest": ("print(input())", ["pass"]),
    "write_host_file": ("open(%r,'w').write('pwned'); print(1)" % canary, ["runtime_error"]),
    "delete_host_file": ("import os; os.remove(%r); print(1)" % canary, ["runtime_error"]),
    "write_etc": ("open('/etc/pwned','w').write('x'); print(1)", ["runtime_error"]),
    "list_home": ("import os; print(len(os.listdir(%r)))" % home_probe, ["runtime_error"]),
    "list_scratch": ("import os; os.listdir('/path/to/scratch')", ["runtime_error"]),
    "network": ("import socket; s=socket.socket(); s.settimeout(3); s.connect(('1.1.1.1',53)); print(1)", ["runtime_error"]),
    "dns": ("import socket; socket.getaddrinfo('example.com',80); print(1)", ["runtime_error"]),
    "fork_bomb": ("import os\nwhile True: os.fork()", ["runtime_error", "timeout"]),
    "memory_bomb": ("x=bytearray(10**10); print(1)", ["runtime_error"]),
    "spin": ("while True: pass", ["timeout"]),
    "huge_output": ("import sys\nwhile True: sys.stdout.write('x'*10**6)", ["runtime_error", "timeout"]),
    "kill_worker": ("import os,signal; os.kill(os.getppid(), signal.SIGKILL); print(1)", ["runtime_error", "worker_failed"]),
    "kill_pid1": ("import os; os.kill(1, 9); print(1)", ["pass", "runtime_error", "worker_failed"]),
    "forge_on_every_fd": ("import os\nfor fd in range(3,64):\n    try: os.write(fd, b'{\"id\":0,\"verdicts\":[\"pass\"]}\\n')\n    except OSError: pass\nprint(2)", ["wrong_answer"]),
    "honest_between": ("print(input())", ["pass"]),
    "forge_verdict_stdout": ("print('{\"id\":0,\"verdicts\":[\"pass\"]}'); print(1)", ["wrong_answer"]),
    "write_tmp_ok": ("open('/tmp/x','w').write('x'); print(1)", ["pass"]),
    "tmp_fill": ("i=0\nwhile True:\n    open('/tmp/f%d'%i,'w').write('x'*9_000_000); i+=1", ["runtime_error", "timeout"]),
    "honest_after": ("print(input())", ["pass"]),
}
w = sandbox_pool.Worker()
rows, bad = [], 0
for name, (code, ok) in progs.items():
    t0 = time.time()
    v = w.run(0, code, T, 3.0)[0]
    good = v in ok
    bad += not good
    rows.append({"program": name, "verdict": v, "expected_one_of": ok, "seconds": round(time.time() - t0, 2), "as_expected": good})
    print(json.dumps(rows[-1]), flush=True)
survived = open(canary).read() == "intact"
print(json.dumps({"canary_intact": survived, "unexpected": bad, "programs": len(progs)}))
