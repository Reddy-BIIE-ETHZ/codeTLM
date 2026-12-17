#!/usr/bin/env python3
"""Release claims that have no done record, after the jobs that held them have ended. python3 requeue.py ROOT"""
import os, shutil, sys
root = sys.argv[1]
n = 0
for t in os.listdir(root + "/claims"):
    if not os.path.exists("%s/done/%s.json" % (root, t)):
        shutil.rmtree("%s/claims/%s" % (root, t)); n += 1
        for f in ("%s/out/%s.jsonl.tmp" % (root, t),):
            if os.path.exists(f): os.remove(f)
print("released", n, "claims; done", len(os.listdir(root + "/done")), "failed", len(os.listdir(root + "/failed")))
