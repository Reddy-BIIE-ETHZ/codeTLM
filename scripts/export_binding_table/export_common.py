"""Shared helpers and the single configuration block of the codeTLM parquet export.

Every absolute path of the export is in the CONFIG block below and nowhere else (the later release step strips this block).
All other code refers to CONFIG["..."] keys. Nothing here uploads, publishes or reads credentials.
"""
# ============================ CONFIG: the only place with absolute paths ============================
_ROOT = "/path/to/codetlm_root"
_A1 = _ROOT + "/audit_A1/bundle_v3"
CONFIG = {
    "OUT": _ROOT + "/release_parquet",                       # the only directory the export writes to
    "PYLIBS": _ROOT + "/pylibs",                             # pyarrow built for the uenv python 3.12
    "HF_HOME": _ROOT + "/hf_cache",                          # offline cache holding the Qwen tokenizer
    "TOKENIZER_GLOB": _ROOT + "/hf_cache/hub/models--Qwen--Qwen2.5-Coder-7B/snapshots/*",
    "PROBLEMS": _ROOT + "/gate1/final/problems_gate1_all.jsonl",
    "RAW_MANIFEST": _ROOT + "/data/raw/data_manifest.json",
    "STATEMENTS": _ROOT + "/gate2/queue/statements.jsonl",
    "GEN_OUT_DIR": _ROOT + "/gate2/queue/out",
    "VERDICT_DIR": _ROOT + "/gate2/verdicts",
    "GATE3_PROBLEMS": _ROOT + "/gate3/out/problems.jsonl",
    "PARENTS": _ROOT + "/gate3/out/parents.jsonl",
    "CLONO_LEVELS": _A1 + "/tables/clonotype_levels.jsonl",
    "SPLIT_V2": _ROOT + "/gate6/out_v2/split_v2.json",
    "SPLIT_V3": _ROOT + "/gate30/split_v3.json",
    "E_JSON": _ROOT + "/gate30/E.json",
    "DMS_PROPOSALS": _ROOT + "/gate4/dms",                   # dms_00..31.jsonl : positions, character spans, alternative texts
    "DMS_VERDICTS": _ROOT + "/gate4/dms_verdicts",           # dms_verdicts_00..63.jsonl
    "G5_VERDICTS": _ROOT + "/gate5/verdicts",                # g5_verdicts_*, g5s2_verdicts_*, g5s3_verdicts_*
    "G7_VERDICTS": _ROOT + "/gate7/verdicts",
    "G7_PAIRS_BUNDLE": _A1 + "/tables/gate7_pairs.csv",
    "NEIGHBOURS": _A1 + "/tables/neighbours.jsonl",
    "GATE4_VARIANTS_BUNDLE": _A1 + "/tables/gate4_variants.csv.gz",
    "ADJ_GATE4": _A1 + "/adjudication/adjudication_pairs_gate4.jsonl",
    "ADJ_GATE5_S12": _A1 + "/adjudication/adjudication_pairs.jsonl",
    "ADJ_GATE5_S3": _ROOT + "/audit_A1/adj_s3/adjudication_pairs.jsonl",
    "ADJ_STRATA_JSON": _A1 + "/adjudication/verifier_error_strata.json",
}
# ====================================================================================================

import collections, glob, hashlib, itertools, json, os, re, sys, time

sys.path.append(CONFIG["PYLIBS"])              # appended, so the packages of the uenv win over the ones in this directory
os.environ.setdefault("HF_HOME", CONFIG["HF_HOME"])
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
import pyarrow as pa
import pyarrow.parquet as pq

LIMIT = int(os.environ.get("EXPORT_LIMIT", "0"))          # smoke tests: restrict to the first LIMIT items; row-count checks are then skipped
OUT = CONFIG["OUT"] + ("/_smoke" if LIMIT else "")

# Expected row counts of the specification (checked, never forced).
EXPECTED = {
    "problems": 11065, "repertoire": 1239280, "dms_positions": 4969097, "dms_variants": 78184337,
    "combinatorial_library": 12923568, "neighbour_runs": 1211760, "cross_passing_pairs": 2089,
}
SHA_EXPECTED = {
    "problems_gate1_all.jsonl": "74c335832b21e226642790fa9e63947ed982309e6aa10a992ede5abdb4ffced8",
    "parents.jsonl": "59d068f13afc25de318697793a95ae4e4bfc3fd48e756619180c3d1c63eab8a1",
    "split_v2.json": "2f15ecc7409e39d2fbf80a0f0c5380fadaaefbe3eb5799ad0b9ada0c91acee96",
    "neighbours.jsonl": "11cab640a4d60119846ddc8ec9b09191d9e861d7649895d360b740938b80aa1d",
    "gate7_pairs.csv": "d72731de6fe5620342697cd4158b3c6d24b62173d47dc96326cb9f2c77ca4fb1",
}
SPLIT_V3_PREFIX, SPLIT_V3_SUFFIX = "505aa77a", "3737"

# Boolean detector of an e-mail address. Equivalent to "[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}" matching somewhere, but linear in the text length
# (a match exists iff one local-part character stands directly before the '@').
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def H4(s):
    return int(hashlib.blake2b(s.encode(), digest_size=4).hexdigest(), 16)


def sha256_file(path, block=1 << 24):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(block)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def n_workers(default=200):
    if os.environ.get("EXPORT_WORKERS"):
        return int(os.environ["EXPORT_WORKERS"])
    try:
        n = len(os.sched_getaffinity(0))
    except AttributeError:
        n = os.cpu_count() or 1
    return max(1, min(default, n))


# ------------------------------------------------------------------ verdict strings
def outcome_class(v):
    """binder = passes every test; partial_binder = passes >=1 and fails >=1; non_binder = fails every test."""
    if not v:
        return "non_binder"
    if set(v) == {"p"}:
        return "binder"
    return "partial_binder" if "p" in v else "non_binder"


def rle(v):
    return "".join("%s%d" % (c, len(list(g))) for c, g in itertools.groupby(v))


_VCACHE = {}


def vinfo(v):
    """(outcome_class, n_passed, n_tests, rle) of one verdict string, cached per process."""
    r = _VCACHE.get(v)
    if r is None:
        if len(_VCACHE) > 3_000_000:
            _VCACHE.clear()
        r = _VCACHE[v] = (outcome_class(v), v.count("p"), len(v), rle(v))
    return r


# ------------------------------------------------------------------ checks and manifests
CHECKS = []


def check(name, got, expected):
    ok = (got == expected)
    CHECKS.append({"check": name, "got": got, "expected": expected, "ok": ok})
    log(("OK       " if ok else "MISMATCH ") + name, "got", got, "expected", expected)
    return ok


def check_count(table, got):
    if LIMIT:
        return True
    return check("rows:" + table, got, EXPECTED[table])


def write_manifest(name, extra):
    os.makedirs(OUT + "/manifests", exist_ok=True)
    d = {"table": name, "checks": CHECKS, **extra}
    with open(OUT + "/manifests/%s.json" % name, "w") as f:
        json.dump(d, f, indent=1, sort_keys=True)
    bad = [c for c in CHECKS if not c["ok"]]
    if bad:
        log("MISMATCHES in %s: %s" % (name, bad))
    return not bad


# ------------------------------------------------------------------ parquet output
class ShardedParquet:
    """Write one table as N shards <dir>/<name>-00000-of-0000N.parquet, zstd, atomic rename on close."""

    def __init__(self, folder, name, n_shards, schema, level=9, row_group_size=100_000):
        self.dir = os.path.join(OUT, folder)
        os.makedirs(self.dir, exist_ok=True)
        self.name, self.n, self.schema, self.rgs = name, n_shards, schema, row_group_size
        self.paths = ["%s/%s-%05d-of-%05d.parquet" % (self.dir, name, i, n_shards) for i in range(n_shards)]
        self.w = [pq.ParquetWriter(p + ".inprogress", schema, compression="zstd", compression_level=level,
                                   use_dictionary=True, write_statistics=True, dictionary_pagesize_limit=16 << 20,
                                   data_page_size=1 << 20) for p in self.paths]
        self.rows = [0] * n_shards

    def write(self, shard, table):
        if table.num_rows == 0:
            return
        table = table.cast(self.schema)
        self.w[shard].write_table(table, row_group_size=self.rgs)
        self.rows[shard] += table.num_rows

    def close(self):
        for w, p in zip(self.w, self.paths):
            w.close()
            os.replace(p + ".inprogress", p)
        return {"files": [os.path.basename(p) for p in self.paths], "rows_per_shard": self.rows, "rows": sum(self.rows),
                "bytes": sum(os.path.getsize(p) for p in self.paths)}


def shard_of_cluster(cluster, n_shards):
    return H4("shard|%s" % cluster) % n_shards


# ------------------------------------------------------------------ inputs shared by several scripts
def load_split_v2():
    p = CONFIG["SPLIT_V2"]
    got = sha256_file(p)
    check("sha256 split_v2.json", got, SHA_EXPECTED["split_v2.json"])
    return json.load(open(p))


def load_parents_keys():
    """Parent keys 'uid|lineage|draw' in file order (the 30,294 reference binders)."""
    keys = []
    with open(CONFIG["PARENTS"]) as f:
        for line in f:
            r = json.loads(line)
            keys.append("%s|%s|%d" % (r["uid"], r["lineage"], r["draw"]))
    return keys
