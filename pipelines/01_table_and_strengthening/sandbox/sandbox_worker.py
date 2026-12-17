#!/usr/bin/env python3
"""Runs inside the sandbox. Reads one JSON job per line on standard input, writes one JSON verdict line on standard output.
The channel to the parent is a private copy of the two descriptors; the forked program never inherits it (closerange in verify_fast)."""
import json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verify_fast

chan_in, chan_out = os.fdopen(os.dup(0), "r", encoding="utf-8"), os.fdopen(os.dup(1), "w", encoding="utf-8")
workdir = "/sbx/work"

def purge():
    """Remove everything a program left in the two writable areas, so one program cannot starve the next."""
    import shutil
    for d in ("/tmp", workdir):
        for e in os.scandir(d):
            if d == workdir and e.name in ("in", "out"):
                continue
            try:
                shutil.rmtree(e.path) if e.is_dir(follow_symlinks=False) else os.unlink(e.path)
            except OSError:
                pass

for line in chan_in:
    job = json.loads(line)
    if "codes" in job:
        res = [verify_fast.run_tests(code, job["tests"], job["tl"], workdir, after_test=purge) for code in job["codes"]]
        chan_out.write(json.dumps({"id": job["id"], "verdicts": res}) + "\n")
        chan_out.flush()
        continue
    if job.get("hashes"):
        v, h = verify_fast.run_tests(job["code"], job["tests"], job["tl"], workdir, after_test=purge, hashes=job["hashes"])
        chan_out.write(json.dumps({"id": job["id"], "verdicts": v, "hashes": h}) + "\n")
    else:
        v = verify_fast.run_tests(job["code"], job["tests"], job["tl"], workdir, after_test=purge)
        chan_out.write(json.dumps({"id": job["id"], "verdicts": v}) + "\n")
    chan_out.flush()
