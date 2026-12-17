#!/usr/bin/env python3
"""Config 1 (problems) and config 7 (split files on the cluster side).

Sources: gate 1 final problem file (all tests, original + strengthened), the raw-download manifest (licence, revision), the audited split files
(split_v2, split_v3, E) and the gate 3 per-problem file (number of binders among the 112 programs, for certified_by).
Columns of the output follow the specification; the source field `statement` is written as `problem_text`.
"""
import shutil
from export_common import *

LICENSE_NAME = {"cc-by-4.0": "CC-BY-4.0", "apache-2.0": "Apache-2.0", "mit": "MIT"}
SOURCE_REPO = {"code_contests": "deepmind/code_contests", "taco": "BAAI/TACO", "apps": "codeparrot/apps"}

TEST = pa.struct([("input", pa.string()), ("output", pa.string()), ("src", pa.string())])
SCHEMA = pa.schema([
    ("problem_uid", pa.string()), ("source_dataset", pa.string()), ("source_license", pa.string()), ("source_commit", pa.string()),
    ("source_name", pa.string()), ("source_url", pa.string()), ("source_split", pa.string()), ("difficulty", pa.string()),
    ("problem_text", pa.string()),
    ("original_tests", pa.list_(TEST)), ("strengthened_tests", pa.list_(TEST)),
    ("n_tests_original", pa.int16()), ("n_tests_strengthened", pa.int16()), ("n_tests_available_in_source", pa.int32()),
    ("test_source_stratum", pa.string()), ("time_limit_s", pa.float32()),
    ("certified", pa.bool_()), ("recovered", pa.bool_()), ("certified_by", pa.string()), ("n_binders_in_112", pa.int16()),
    ("cluster_id", pa.int32()), ("split_v2_role", pa.string()), ("split_v3_role", pa.string()), ("eval_E_stratum", pa.string()),
])


def main():
    t0 = time.time()
    os.makedirs(OUT, exist_ok=True)
    # --- audited split files (hash-checked, never recomputed)
    split2 = load_split_v2()
    p3 = CONFIG["SPLIT_V3"]
    h3 = sha256_file(p3)
    check("sha256 split_v3.json prefix", h3[:8], SPLIT_V3_PREFIX)
    check("sha256 split_v3.json suffix", h3[-4:], SPLIT_V3_SUFFIX)
    split3 = json.load(open(p3))
    E = json.load(open(CONFIG["E_JSON"]))
    e_set = {u for lst in E.values() for u in lst}
    check("sha256 problems_gate1_all.jsonl", sha256_file(CONFIG["PROBLEMS"]), SHA_EXPECTED["problems_gate1_all.jsonl"])
    # --- manifest of the raw downloads: licence and pinned revision per source
    man = {}
    for r in json.load(open(CONFIG["RAW_MANIFEST"])):
        lic = r["license"] if isinstance(r["license"], str) else r["license"][0]
        man[r["repo"]] = (r["revision"], LICENSE_NAME[lic.lower()])
    npass = {}
    for line in open(CONFIG["GATE3_PROBLEMS"]):
        r = json.loads(line)
        npass[r["uid"]] = r["n_pass"]

    cols = {f.name: [] for f in SCHEMA}
    stats = collections.Counter()
    n = 0
    with open(CONFIG["PROBLEMS"]) as f:
        for line in f:
            if LIMIT and n >= LIMIT:
                break
            r = json.loads(line)
            n += 1
            uid = r["uid"]
            tests = r["tests"]
            orig = [{"input": t["i"], "output": t["o"], "src": t["src"]} for t in tests if not t["src"].startswith("strengthened")]
            new = [{"input": t["i"], "output": t["o"], "src": t["src"]} for t in tests if t["src"].startswith("strengthened")]
            if len(orig) != r["n_tests_original"] or len(new) != r["n_tests_new"]:
                stats["tests_count_mismatch_with_record_counts"] += 1
            stats["strengthened_tests"] += len(new)
            stats["strengthened_tests_ref1"] += sum(1 for t in new if t["src"] == "strengthened_ref1")
            stats["problems_with_strengthened"] += 1 if new else 0
            stats["strengthened_in_recovered"] += len(new) if r["recovered"] else 0
            stats["strengthened_in_main"] += 0 if r["recovered"] else len(new)
            stats["problems_with_strengthened_main"] += 1 if (new and not r["recovered"]) else 0
            stats["problems_with_strengthened_recovered"] += 1 if (new and r["recovered"]) else 0
            stats["original_tests"] += len(orig)
            stats["email_in_problem_text"] += 1 if EMAIL_RE.search(r["statement"]) else 0
            stats["email_in_tests"] += 1 if any(EMAIL_RE.search(t["i"]) or EMAIL_RE.search(t["o"]) for t in tests) else 0
            src = r["source"]
            rev, lic = man[SOURCE_REPO[src]]
            if r["recovered"]:
                by = "recovered_reference_programs"
            elif r["certified"]:
                by = "reference_programs"
            elif npass.get(uid, 0) > 0:
                by = "generated_program"
            else:
                by = "none"
            stats["certified_by:" + by] += 1
            s2, s3 = split2[uid], split3[uid]
            assert str(s2["cluster"]) == str(s3["cluster"]) and s2["role"] == s3["v2_role"], uid
            stratum = s3["stratum"] if s3["role"] == "eval" else None
            assert (s3["role"] == "eval") == (uid in e_set), uid
            row = {
                "problem_uid": uid, "source_dataset": src, "source_license": lic, "source_commit": rev,
                "source_name": r.get("name"), "source_url": r.get("url"), "source_split": r.get("split_src"), "difficulty": r.get("difficulty"),
                "problem_text": r["statement"], "original_tests": orig, "strengthened_tests": new,
                "n_tests_original": len(orig), "n_tests_strengthened": len(new), "n_tests_available_in_source": r.get("tests_available"),
                "test_source_stratum": r["test_source"], "time_limit_s": r["time_limit"],
                "certified": bool(r["certified"]), "recovered": bool(r["recovered"]), "certified_by": by, "n_binders_in_112": npass.get(uid),
                "cluster_id": int(s2["cluster"]), "split_v2_role": s2["role"], "split_v3_role": s3["role"], "eval_E_stratum": stratum,
            }
            for k in cols:
                cols[k].append(row[k])
    table = pa.table(cols, schema=SCHEMA)
    w = ShardedParquet("problems", "train", 1, SCHEMA, level=9, row_group_size=256)
    w.write(0, table)
    info = w.close()
    check_count("problems", info["rows"])
    check("problem_uid unique", len(set(cols["problem_uid"])), len(cols["problem_uid"]))
    check("strengthened tests (n_tests_new summed)", stats["strengthened_tests"], 122148 if not LIMIT else stats["strengthened_tests"])
    check("original tests count equals record counts", stats["tests_count_mismatch_with_record_counts"], 0)
    if not LIMIT:
        check("problems split_v2 heldout", sum(1 for x in cols["split_v2_role"] if x == "heldout"), 1861)
        check("problems split_v3 eval", sum(1 for x in cols["split_v3_role"] if x == "eval"), 460)
        check("certified problems", sum(cols["certified"]), 7510)
    # --- config 7, cluster side: the audited split files, copied byte for byte
    d = OUT + "/splits_and_source_data"
    os.makedirs(d, exist_ok=True)
    copies = {}
    for key, name in (("SPLIT_V2", "split_v2.json"), ("SPLIT_V3", "split_v3.json"), ("E_JSON", "E.json")):
        shutil.copyfile(CONFIG[key], d + "/" + name)
        copies[name] = sha256_file(d + "/" + name)
    check("copied split_v2.json sha256", copies["split_v2.json"], SHA_EXPECTED["split_v2.json"])
    check("copied split_v3.json sha256 prefix/suffix", copies["split_v3.json"][:8] + copies["split_v3.json"][-4:], SPLIT_V3_PREFIX + SPLIT_V3_SUFFIX)
    ok = write_manifest("problems", {"write": info, "stats": dict(stats), "split_files_sha256": copies,
                                     "split_v3_sha256_real": h3, "seconds": round(time.time() - t0)})
    log("done problems", info, dict(stats))
    sys.exit(0 if ok else 2)


if __name__ == "__main__":
    main()
