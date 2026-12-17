#!/usr/bin/env python3
"""Gate 1, step 1. Download APPS, TACO and CodeContests on a node with internet access.

Each repository is pinned to the revision seen at the start. Every file is checked against the size in the hub metadata,
then validated by reading it (parquet footer and first row group, or the first lines of a jsonl file), and hashed only
after validation. Writes data_manifest.json: repository, revision, licence, file, size, rows, sha256.
    python3 download.py /path/to/codetlm_root/data/raw
"""
import hashlib, json, os, sys
import pyarrow.parquet as pq
from huggingface_hub import HfApi, hf_hub_download

OUT = sys.argv[1]
SOURCES = {
    "deepmind/code_contests": lambda p: p.startswith("data/") and p.endswith(".parquet"),
    "BAAI/TACO": lambda p: p.startswith("ALL/") and p.endswith(".parquet"),
    "codeparrot/apps": lambda p: p in ("train.jsonl", "test.jsonl"),
}
api = HfApi()
manifest = []

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 24), b""):
            h.update(b)
    return h.hexdigest()

def validate(path):
    if path.endswith(".parquet"):
        pf = pq.ParquetFile(path)
        n = pf.metadata.num_rows
        assert n > 0 and pf.metadata.num_row_groups > 0
        pf.read_row_group(0, columns=[pf.schema_arrow.names[0]])
        return n
    n = 0
    with open(path, "rb") as f:
        for line in f:
            n += 1
            if n <= 20:
                json.loads(line)
    assert n > 0
    return n

for repo, keep in SOURCES.items():
    info = api.dataset_info(repo, files_metadata=True)
    lic = (info.card_data or {}).get("license") if info.card_data else None
    files = [s for s in info.siblings if keep(s.rfilename)]
    print(repo, "revision", info.sha, "license", lic, "files", len(files), "bytes", sum(s.size for s in files), flush=True)
    for s in files:
        local = hf_hub_download(repo, s.rfilename, repo_type="dataset", revision=info.sha, local_dir=os.path.join(OUT, repo.replace("/", "__")))
        size = os.path.getsize(local)
        assert size == s.size, "size mismatch for %s: %d on disk, %d in the hub metadata" % (s.rfilename, size, s.size)
        rows = validate(local)
        manifest.append({"repo": repo, "revision": info.sha, "license": lic, "file": s.rfilename, "bytes": size, "rows": rows, "sha256": sha256(local)})
        print("  ok", s.rfilename, size, rows, flush=True)
json.dump(manifest, open(os.path.join(OUT, "data_manifest.json"), "w"), indent=1)
print("files", len(manifest), "bytes", sum(m["bytes"] for m in manifest), "rows", sum(m["rows"] for m in manifest))
