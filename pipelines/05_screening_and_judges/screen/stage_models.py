#!/usr/bin/env python3
"""Stage model checkpoints on a node with internet access, checking every file size against the hub metadata.
    HF_HOME=... python3 stage_models.py bigcode/starcoder2-7b microsoft/phi-4 ...
"""
import os, sys
from huggingface_hub import HfApi, snapshot_download

api = HfApi()
for mid in sys.argv[1:]:
    info = api.model_info(mid, files_metadata=True)
    ignore = ["consolidated*", "*.msgpack", "*.h5", "*.ot", "original/*", "*.gguf"]
    keep = [s for s in info.siblings if not any(__import__("fnmatch").fnmatch(s.rfilename, p) for p in ignore)]
    path = snapshot_download(mid, ignore_patterns=ignore)
    bad = [s.rfilename for s in keep if s.size and os.path.getsize(os.path.join(path, s.rfilename)) != s.size]
    total = sum(s.size or 0 for s in keep) / 1e9
    print("%-45s %.1f GB, %d files, size mismatches: %s" % (mid, total, len(keep), bad or "none"), flush=True)
