#!/usr/bin/env python3
"""Config 6: adjudication_and_neighbors.

  (a) adjudication: every recorded pair (parent, passing variant) with the fresh inputs and the verdicts and outputs on each input, from the audited A1 bundle v3
      (operator variants of gate 4: 23,277 pairs; combinatorial variants of gate 5, stages 1+2: 25,916 pairs) and the stage 3 re-run of the audit (5,711 pairs).
      The decision (equivalent / not equivalent on the fresh inputs) is recomputed with the rule of verifier_error_strata.py and checked against the audited tallies.
  (b) neighbour_runs: gate 7, every parent against the tests of its 20 nearest and 20 random unrelated problems.
  (c) cross_passing_pairs: ordered pairs (problem of the program, unrelated problem whose every test it passes), recomputed from (b) and compared with the audited bundle file.
  (d) neighbours: the gate 6 nearest-problem lists (20 per problem), the input of (b).
The source field names `parent_output_hashes` / `variant_output_hashes` hold the whitespace-normalised output text (the runs were made in `text` mode); they are written as *_output_text.
"""
import csv, gzip
from export_common import *

ADJ_SCHEMA = pa.schema([
    ("adjudication_source", pa.string()), ("stratum", pa.string()), ("pair_key", pa.string()),
    ("parent_uid", pa.string()), ("problem_uid", pa.string()), ("time_limit_s", pa.float32()),
    ("operator_kind", pa.string()), ("operator_declared_effect", pa.string()), ("operator_variant_index", pa.int32()),
    ("parent_code", pa.string()), ("variant_code", pa.string()),
    ("fresh_inputs", pa.list_(pa.string())), ("parent_verdicts", pa.list_(pa.string())), ("variant_verdicts", pa.list_(pa.string())),
    ("parent_output_text", pa.list_(pa.string())), ("variant_output_text", pa.list_(pa.string())),
    ("n_fresh_inputs", pa.int8()), ("n_usable_inputs", pa.int8()), ("adjudicated", pa.bool_()), ("not_equivalent", pa.bool_()),
])
RUN_SCHEMA = pa.schema([
    ("parent_uid", pa.string()), ("parent_problem_uid", pa.string()), ("unrelated_problem_uid", pa.string()), ("neighbour_role", pa.string()),
    ("neighbour_rank", pa.int8()), ("cosine", pa.float32()), ("word3gram_jaccard", pa.float32()),
    ("verdict_string", pa.string()), ("outcome_class", pa.string()), ("passes_every_test", pa.bool_()),
])
PAIR_SCHEMA = pa.schema([("program_problem_uid", pa.string()), ("problem_passed_uid", pa.string()), ("n_passing_programs", pa.int32())])
NB_SCHEMA = pa.schema([("problem_uid", pa.string()), ("neighbour_rank", pa.int8()), ("neighbour_uid", pa.string()),
                       ("cosine", pa.float32()), ("word3gram_jaccard", pa.float32())])
SOURCES = (("operator_gate4", "ADJ_GATE4"), ("combinatorial_gate5_stage12", "ADJ_GATE5_S12"), ("combinatorial_gate5_stage3", "ADJ_GATE5_S3"))
N_ADJ_SHARDS = int(os.environ.get("ADJ_SHARDS", "2"))


def decide(r):
    """Rule of verifier_error_strata.py / build_bundle_A1_adjud.py."""
    vp, hp, vv, hv = r["parent_verdicts"], r["parent_output_hashes"], r["variant_verdicts"], r["variant_output_hashes"]
    us = [k for k in range(len(vp)) if vp[k] in ("pass", "wrong_answer")]
    if not us:
        return 0, False, False
    ne = any(vv[k] in ("runtime_error", "timeout") or hv[k] != hp[k] for k in us)
    return len(us), True, ne


def adjudication():
    t0 = time.time()
    # operator metadata of the gate 4 variants, needed keys only
    need = set()
    for line in open(CONFIG["ADJ_GATE4"]):
        r = json.loads(line)
        need.add((r["pid"], str(r["i"])))
        if LIMIT and len(need) >= LIMIT:
            break
    op = {}
    with gzip.open(CONFIG["GATE4_VARIANTS_BUNDLE"], "rt") as f:
        for r in csv.DictReader(f):
            k = (r["pid"], r["i"])
            if k in need:
                op[k] = (r["kind"], r["declared"])
    w = ShardedParquet("adjudication", "train", N_ADJ_SHARDS, ADJ_SCHEMA, level=9, row_group_size=500)
    tally = collections.defaultdict(collections.Counter)
    n_rows = collections.Counter()
    emails = 0
    cols = {s: {f.name: [] for f in ADJ_SCHEMA} for s in range(N_ADJ_SHARDS)}
    i = 0
    for source, key in SOURCES:
        for line in open(CONFIG[key]):
            if LIMIT and n_rows[source] >= LIMIT:
                break
            r = json.loads(line)
            n_usable, adj, ne = decide(r)
            if source == "operator_gate4":
                stratum, pair_key = r["stratum"], "%s#%s" % (r["pid"], r["i"])
                kind, declared = op.get((r["pid"], str(r["i"])), (None, None))
                vidx = r["i"]
            else:
                stratum, pair_key = r["bin"], "%s#%s" % (r["key"][0], r["key"][1])
                kind = declared = None
                vidx = None
            tally[source][(stratum, "pairs")] += 1
            tally[source][(stratum, "adjudicated")] += adj
            tally[source][(stratum, "not_equivalent")] += ne
            emails += 1 if (EMAIL_RE.search(r["parent_code"]) or EMAIL_RE.search(r["variant_code"])) else 0
            s = H4("adj|" + source + "|" + pair_key) % N_ADJ_SHARDS
            c = cols[s]
            c["adjudication_source"].append(source); c["stratum"].append(stratum); c["pair_key"].append(pair_key)
            c["parent_uid"].append(r["pid"]); c["problem_uid"].append(r["uid"]); c["time_limit_s"].append(r["time_limit"])
            c["operator_kind"].append(kind); c["operator_declared_effect"].append(declared); c["operator_variant_index"].append(vidx)
            c["parent_code"].append(r["parent_code"]); c["variant_code"].append(r["variant_code"])
            c["fresh_inputs"].append(r["fresh_inputs"]); c["parent_verdicts"].append(r["parent_verdicts"]); c["variant_verdicts"].append(r["variant_verdicts"])
            c["parent_output_text"].append(r["parent_output_hashes"]); c["variant_output_text"].append(r["variant_output_hashes"])
            c["n_fresh_inputs"].append(len(r["fresh_inputs"])); c["n_usable_inputs"].append(n_usable); c["adjudicated"].append(adj); c["not_equivalent"].append(ne if adj else None)
            n_rows[source] += 1
            if len(c["parent_uid"]) >= 2000:
                w.write(s, pa.table(c, schema=ADJ_SCHEMA))
                cols[s] = {f.name: [] for f in ADJ_SCHEMA}
    for s in range(N_ADJ_SHARDS):
        if cols[s]["parent_uid"]:
            w.write(s, pa.table(cols[s], schema=ADJ_SCHEMA))
    info = w.close()
    if not LIMIT:
        check("adjudication pairs operator_gate4", n_rows["operator_gate4"], 23277)
        check("adjudication pairs gate5 stage 1+2", n_rows["combinatorial_gate5_stage12"], 25916)
        check("adjudication pairs gate5 stage 3", n_rows["combinatorial_gate5_stage3"], 5711)
        # audited tallies of the operator adjudication, by stratum
        aud = {r["stratum"]: r for r in json.load(open(CONFIG["ADJ_STRATA_JSON"]))}
        for st, r in aud.items():
            check("gate4 stratum %s adjudicated" % st, tally["operator_gate4"][(st, "adjudicated")], r["adjudicated"])
            check("gate4 stratum %s not_equivalent" % st, tally["operator_gate4"][(st, "not_equivalent")], r["not_equivalent"])
        # gate 5 audited tallies quoted in the A1 manifest (stage 1+2: 708 of 2,744 at 24 edits) and the stage 3 sample (713 of 2,745)
        check("gate5 stage1+2 24 edits adjudicated/not_equivalent", (tally["combinatorial_gate5_stage12"][("24", "adjudicated")], tally["combinatorial_gate5_stage12"][("24", "not_equivalent")]), (2744, 708))
        check("gate5 stage3 24 edits adjudicated/not_equivalent", (tally["combinatorial_gate5_stage3"][("24", "adjudicated")], tally["combinatorial_gate5_stage3"][("24", "not_equivalent")]), (2745, 713))
    flat = {src: {"%s|%s" % k: v for k, v in c.items()} for src, c in tally.items()}
    return {"write": info, "pairs": dict(n_rows), "tally": flat, "email_in_code_pairs": emails, "seconds": round(time.time() - t0)}


def neighbour_runs():
    t0 = time.time()
    w = ShardedParquet("neighbour_runs", "train", 1, RUN_SCHEMA, level=9, row_group_size=200_000)
    cols = {f.name: [] for f in RUN_SCHEMA}
    pass_count = collections.Counter()
    roles = collections.Counter()
    n = 0
    for fn in sorted(glob.glob(CONFIG["G7_VERDICTS"] + "/g7_verdicts_*.jsonl")):
        for line in open(fn):
            if LIMIT and n >= LIMIT * 1000:
                break
            r = json.loads(line)
            v = r["v"]
            oc = outcome_class(v)
            uid = r["pid"].split("|")[0]
            c = cols
            c["parent_uid"].append(r["pid"]); c["parent_problem_uid"].append(uid); c["unrelated_problem_uid"].append(r["target"])
            c["neighbour_role"].append(r["role"]); c["neighbour_rank"].append(r["rank"]); c["cosine"].append(r["cos"]); c["word3gram_jaccard"].append(r["j"])
            c["verdict_string"].append(v); c["outcome_class"].append(oc); c["passes_every_test"].append(oc == "binder")
            roles[r["role"]] += 1
            if oc == "binder":
                assert uid != r["target"]
                pass_count[(uid, r["target"])] += 1
            n += 1
            if len(c["parent_uid"]) >= 200_000:
                w.write(0, pa.table(c, schema=RUN_SCHEMA))
                cols = {f.name: [] for f in RUN_SCHEMA}
    if cols["parent_uid"]:
        w.write(0, pa.table(cols, schema=RUN_SCHEMA))
    info = w.close()
    check_count("neighbour_runs", info["rows"])
    # (c) pairs
    pairs = sorted(pass_count.items())
    wp = ShardedParquet("cross_passing_pairs", "train", 1, PAIR_SCHEMA, level=9)
    wp.write(0, pa.table({"program_problem_uid": [a for (a, b), _ in pairs], "problem_passed_uid": [b for (a, b), _ in pairs],
                          "n_passing_programs": [c for _, c in pairs]}, schema=PAIR_SCHEMA))
    pinfo = wp.close()
    check_count("cross_passing_pairs", pinfo["rows"])
    if not LIMIT:
        check("sha256 gate7_pairs.csv (audited bundle)", sha256_file(CONFIG["G7_PAIRS_BUNDLE"]), SHA_EXPECTED["gate7_pairs.csv"])
        bundle = {}
        with open(CONFIG["G7_PAIRS_BUNDLE"]) as f:
            for r in csv.DictReader(f):
                bundle[(r["program_problem"], r["problem_passed"])] = int(r["n_passing_programs"])
        check("recomputed cross-passing pairs equal the audited bundle file (pairs and counts)", dict(pass_count) == bundle, True)
        check("programs with a binder verdict on an unrelated problem", sum(pass_count.values()), sum(bundle.values()))
    return {"write_runs": info, "write_pairs": pinfo, "roles": dict(roles), "seconds": round(time.time() - t0)}


def neighbours():
    check("sha256 neighbours.jsonl", sha256_file(CONFIG["NEIGHBOURS"]), SHA_EXPECTED["neighbours.jsonl"]) if not LIMIT else None
    cols = {f.name: [] for f in NB_SCHEMA}
    for line in open(CONFIG["NEIGHBOURS"]):
        r = json.loads(line)
        for k, (u, cos, jac) in enumerate(r["nn"]):
            cols["problem_uid"].append(r["uid"]); cols["neighbour_rank"].append(k); cols["neighbour_uid"].append(u)
            cols["cosine"].append(cos); cols["word3gram_jaccard"].append(jac)
        if LIMIT and len(cols["problem_uid"]) >= LIMIT * 20:
            break
    w = ShardedParquet("neighbours", "train", 1, NB_SCHEMA, level=9)
    w.write(0, pa.table(cols, schema=NB_SCHEMA))
    info = w.close()
    return {"write": info}


def main():
    os.makedirs(OUT, exist_ok=True)
    out = {"adjudication": adjudication(), "neighbour_runs_and_pairs": neighbour_runs(), "neighbours": neighbours()}
    ok = write_manifest("adjudication_and_neighbors", out)
    log("done", json.dumps(out)[:2000])
    sys.exit(0 if ok else 2)


if __name__ == "__main__":
    main()
