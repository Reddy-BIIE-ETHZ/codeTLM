#!/usr/bin/env python3
"""Final pass: row counts from the parquet footers, schemas, email scan counts, sizes and sha256 of every output file."""
import multiprocessing as mp
from export_common import *


def one(path):
    md = pq.ParquetFile(path).metadata
    return path, md.num_rows, md.num_row_groups, os.path.getsize(path), sha256_file(path)


def main():
    files = sorted(glob.glob(OUT + "/*/*.parquet"))
    out = collections.OrderedDict()
    with mp.get_context("fork").Pool(n_workers(32)) as pool:
        for path, rows, rgs, size, sha in pool.imap(one, files):
            folder = os.path.basename(os.path.dirname(path))
            d = out.setdefault(folder, {"files": [], "rows": 0, "bytes": 0})
            d["files"].append({"file": os.path.basename(path), "rows": rows, "row_groups": rgs, "bytes": size, "sha256": sha})
            d["rows"] += rows
            d["bytes"] += size
    for folder, d in out.items():
        d["gb"] = round(d["bytes"] / 1e9, 3)
        d["n_shards"] = len(d["files"])
        d["schema"] = [(f.name, str(f.type)) for f in pq.read_schema(os.path.join(OUT, folder, d["files"][0]["file"]))]
        exp = EXPECTED.get(folder)
        d["expected_rows"] = exp
        d["rows_match_expected"] = (exp is None) or (exp == d["rows"])
        log(folder, d["n_shards"], "shards", d["gb"], "GB", d["rows"], "rows", "expected", exp, "MATCH" if d["rows_match_expected"] else "MISMATCH")
    extra = {}
    for f in sorted(glob.glob(OUT + "/splits_and_source_data/*")):
        extra[os.path.basename(f)] = sha256_file(f)
    with open(OUT + "/MANIFEST.json", "w") as f:
        json.dump({"tables": out, "split_files_sha256": extra}, f, indent=1)
    with open(OUT + "/SHA256SUMS.txt", "w") as f:
        for folder, d in out.items():
            for x in d["files"]:
                f.write("%s  %s/%s\n" % (x["sha256"], folder, x["file"]))
        for k, v in extra.items():
            f.write("%s  splits_and_source_data/%s\n" % (v, k))
    total = sum(d["bytes"] for d in out.values())
    log("total GB", round(total / 1e9, 3))


if __name__ == "__main__":
    main()
