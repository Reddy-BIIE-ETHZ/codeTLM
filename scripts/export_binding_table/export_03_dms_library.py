#!/usr/bin/env python3
"""Configs 3, 4, 5: dms_positions, dms_variants, combinatorial_library.

Phase 1 (one worker per verdict node k of 64): reads the proposal file of the node (positions, character spans, alternative texts), the 64-node verdict file of the
full scan (gate 4b) and the stage 1/2/3 verdict files of the library (gate 5); writes Arrow intermediates partitioned by problem-cluster shard.
Phase 2 (one worker per output shard): concatenates, sorts, writes zstd parquet.

What the original gates did NOT store, and what is done about it:
  * token ids of the wild-type and of the alternatives: only character spans and replacement TEXTS were stored. wt_token_id is reconstructed by re-tokenising
    prefix+program with the Qwen tokenizer exactly as dms_propose.py did and is accepted only where the reconstructed spans equal the stored spans (else -1).
    The id of the proposal (rank in the logit list) was not stored; `alt_token_id_derived` is the Qwen id of the replacement TEXT when that text is one token, else -1.
    The replacement text itself (`alt_text`) is exact.
  * typed-operator variants (<= 40 per parent) are verified in the same files but are not part of the 78,184,337 alternatives and are not exported.
"""
import multiprocessing as mp
from export_common import *      # puts the pyarrow directory on sys.path first
import pyarrow.compute as pc
import pyarrow.ipc as ipc

N_NODES = 64
S_POS = int(os.environ.get("S_POS", "1"))
S_VAR = int(os.environ.get("S_VAR", "2"))
S_LIB = int(os.environ.get("S_LIB", "2"))
TMP = OUT + "/_tmp"
MAX_STMT = 1500
LADDER = (2, 3, 4, 6, 8, 12, 16, 24)

POS_SCHEMA = pa.schema([
    ("parent_uid", pa.string()), ("problem_uid", pa.string()), ("cluster_id", pa.int32()), ("token_pos", pa.int16()),
    ("char_start", pa.int32()), ("char_end", pa.int32()), ("wt_token_id", pa.int32()),
    ("n_compilable", pa.int8()), ("m_passing_all", pa.int8()), ("m_passing_some", pa.int8()), ("site_class", pa.string()),
])
VAR_SCHEMA = pa.schema([
    ("parent_uid", pa.string()), ("problem_uid", pa.string()), ("cluster_id", pa.int32()), ("token_pos", pa.int16()), ("alt_rank", pa.int8()),
    ("alt_text", pa.string()), ("alt_token_id_derived", pa.int32()),
    ("outcome_class", pa.string()), ("n_passed", pa.int16()), ("n_tests", pa.int16()), ("verdict_rle", pa.string()),
])
LIB_SCHEMA = pa.schema([
    ("variant_uid", pa.string()), ("parent_uid", pa.string()), ("problem_uid", pa.string()), ("cluster_id", pa.int32()),
    ("arm", pa.string()), ("stage", pa.int8()), ("n_edits", pa.int16()), ("full_interface_flag", pa.bool_()),
    ("edited_positions", pa.list_(pa.int16())), ("alt_ranks", pa.list_(pa.int8())), ("alt_token_ids_derived", pa.list_(pa.int32())),
    ("n_edits_passed_alone", pa.int16()), ("verdict_string", pa.string()), ("outcome_class", pa.string()), ("parent_token3_jaccard", pa.float32()),
])

# globals set before the fork
PARENTS = {}            # parent key -> code
PARENT_ORDER = []       # sorted (problem_uid, parent key)
PARENT_IDX = {}
STATEMENTS = {}
CLUSTER = {}
NODE_PARENTS = collections.defaultdict(list)
_TOK = None


def tokenizer():
    global _TOK
    if _TOK is None:
        from transformers import AutoTokenizer
        path = sorted(glob.glob(CONFIG["TOKENIZER_GLOB"]))[0]
        _TOK = AutoTokenizer.from_pretrained(path)
    return _TOK


def prefix_of(statement):
    """Identical to dms_propose.prefix_of."""
    tok = tokenizer()
    ids = tok(statement.strip(), add_special_tokens=False)["input_ids"]
    st = statement.strip() if len(ids) <= MAX_STMT else tok.decode(ids[:MAX_STMT])
    return "# Problem\n" + st + "\n\n# Solution in Python 3 (reads standard input, writes standard output)\n```python\n"


def reconstruct_positions(code, uid):
    """[(start, end, wt_token_id)] exactly as dms_propose.py enumerated positions."""
    tok = tokenizer()
    pre = prefix_of(STATEMENTS[uid])
    enc = tok(pre + code, return_offsets_mapping=True, truncation=True, max_length=4096)
    out = []
    for i, ((a0, b0), tid) in enumerate(zip(enc["offset_mapping"], enc["input_ids"])):
        if i == 0 or a0 < len(pre):
            continue
        a, b = a0 - len(pre), b0 - len(pre)
        if code[a:b].strip() == "":
            continue
        out.append((a, b, tid))
    return out


def site_class(n, m, partial):
    if n < 5:
        return "unclassified"
    if m == 0:
        return "essential_partial" if partial else "essential_dead"
    if m == n:
        return "neutral"
    return "mutable_interface"


def table(cols, schema):
    return pa.table(cols, schema=schema)


def write_ipc(path, tbl):
    with pa.OSFile(path, "wb") as sink, ipc.new_file(sink, tbl.schema) as w:
        w.write_table(tbl)


def phase1(k):
    stats = collections.Counter()
    tok = tokenizer()
    pids = NODE_PARENTS[k]
    want = set(pids)
    prop = {}
    for line in open("%s/dms_%02d.jsonl" % (CONFIG["DMS_PROPOSALS"], k % 32)):
        r = json.loads(line)
        if r["pid"] in want:
            assert "positions" in r, ("skipped parent", r["pid"])
            prop[r["pid"]] = r["positions"]
            stats["typed_variants_not_exported"] += len(r.get("typed", []))
    ver = {}
    for line in open("%s/dms_verdicts_%02d.jsonl" % (CONFIG["DMS_VERDICTS"], k)):
        r = json.loads(line)
        ver[r["pid"]] = r["pos"]
    assert set(prop) == want and set(ver) == want, (k, len(prop), len(ver), len(want))
    alt_cache = {}

    def alt_id(text):
        r = alt_cache.get(text)
        if r is None:
            ids = tok.encode(text, add_special_tokens=False)
            r = alt_cache[text] = ids[0] if len(ids) == 1 else -1
        return r

    pos_c = {s: {f.name: [] for f in POS_SCHEMA} for s in range(S_POS)}
    var_c = {s: {f.name: [] for f in VAR_SCHEMA} for s in range(S_VAR)}
    pidx_pos = {s: [] for s in range(S_POS)}
    pidx_var = {s: [] for s in range(S_VAR)}
    for pid in pids:
        uid = pid.split("|")[0]
        cl = CLUSTER[uid]
        sp, sv = shard_of_cluster(cl, S_POS), shard_of_cluster(cl, S_VAR)
        positions, pv = prop[pid], ver[pid]
        assert len(positions) == len(pv), pid
        rec = reconstruct_positions(PARENTS[pid], uid)
        ok = [(a, b) for a, b, _ in rec] == [(p["s"], p["e"]) for p in positions]
        stats["parents"] += 1
        stats["parents_span_validated"] += ok
        wt = [t for _, _, t in rec] if ok else [-1] * len(positions)
        P, V = pos_c[sp], var_c[sv]
        for ti, (p, vs) in enumerate(zip(positions, pv)):
            alts = p["alts"]
            assert len(alts) == len(vs), (pid, ti)
            ids = [alt_id(a) for a in alts]
            m = part = 0
            for j, (a, v) in enumerate(zip(alts, vs)):
                oc, npass, nt, rl = vinfo(v)
                m += oc == "binder"
                part += oc == "partial_binder"
                V["parent_uid"].append(pid); V["problem_uid"].append(uid); V["cluster_id"].append(cl); V["token_pos"].append(ti); V["alt_rank"].append(j)
                V["alt_text"].append(a); V["alt_token_id_derived"].append(ids[j]); V["outcome_class"].append(oc); V["n_passed"].append(npass)
                V["n_tests"].append(nt); V["verdict_rle"].append(rl)
                pidx_var[sv].append(PARENT_IDX[pid])
                stats["alt_token_id_unresolved"] += ids[j] < 0
            n = len(alts)
            sc = site_class(n, m, part > 0)
            P["parent_uid"].append(pid); P["problem_uid"].append(uid); P["cluster_id"].append(cl); P["token_pos"].append(ti)
            P["char_start"].append(p["s"]); P["char_end"].append(p["e"]); P["wt_token_id"].append(wt[ti])
            P["n_compilable"].append(n); P["m_passing_all"].append(m); P["m_passing_some"].append(part); P["site_class"].append(sc)
            pidx_pos[sp].append(PARENT_IDX[pid])
            stats["site:" + sc] += 1
            stats["positions"] += 1
            stats["alternatives"] += n
            stats["alt:" + "binder"] += m
            stats["alt:partial_binder"] += part
    return k, stats, pos_c, var_c, pidx_pos, pidx_var


def lib_phase1(k):
    """Library rows of node k (needs proposals again; kept separate so that the memory of one node stays small)."""
    stats = collections.Counter()
    tok = tokenizer()
    pids = NODE_PARENTS[k]
    want = set(pids)
    prop = {}
    for line in open("%s/dms_%02d.jsonl" % (CONFIG["DMS_PROPOSALS"], k % 32)):
        r = json.loads(line)
        if r["pid"] in want:
            prop[r["pid"]] = r["positions"]
    alt_cache = {}

    def alt_id(text):
        r = alt_cache.get(text)
        if r is None:
            ids = tok.encode(text, add_special_tokens=False)
            r = alt_cache[text] = ids[0] if len(ids) == 1 else -1
        return r

    files = [(1, "%s/g5_verdicts_%02d.jsonl" % (CONFIG["G5_VERDICTS"], k)),
             (2, "%s/g5s2_verdicts_%02d.jsonl" % (CONFIG["G5_VERDICTS"], k % 16)),
             (3, "%s/g5s3_verdicts_%02d.jsonl" % (CONFIG["G5_VERDICTS"], k % 16))]
    L = {s: {f.name: [] for f in LIB_SCHEMA} for s in range(S_LIB)}
    pidx = {s: [] for s in range(S_LIB)}
    seen = set()
    for stage, fn in files:
        for line in open(fn):
            r = json.loads(line)
            pid = r["pid"]
            if pid not in want:
                continue
            uid = pid.split("|")[0]
            cl = CLUSTER[uid]
            s = shard_of_cluster(cl, S_LIB)
            positions = prop[pid]
            e = sorted(tuple(x) for x in r["e"])
            ps = [p for p, _ in e]
            ar = [a for _, a in e]
            ids = [alt_id(positions[p]["alts"][a]) for p, a in e]
            digest = hashlib.blake2b(("%s|%d|%s" % (r["arm"], r["k"], ";".join("%d.%d" % x for x in e))).encode(), digest_size=8).hexdigest()
            vuid = "%s|%s|%s" % (pid, r["arm"], digest)
            assert vuid not in seen, vuid
            seen.add(vuid)
            v = r["v"]
            oc = vinfo(v)[0]
            c = L[s]
            c["variant_uid"].append(vuid); c["parent_uid"].append(pid); c["problem_uid"].append(uid); c["cluster_id"].append(cl)
            c["arm"].append(r["arm"]); c["stage"].append(stage); c["n_edits"].append(r["k"]); c["full_interface_flag"].append(bool(r["full"]))
            c["edited_positions"].append(ps); c["alt_ranks"].append(ar); c["alt_token_ids_derived"].append(ids)
            c["n_edits_passed_alone"].append(r["na"]); c["verdict_string"].append(v); c["outcome_class"].append(oc); c["parent_token3_jaccard"].append(r["j"])
            pidx[s].append(PARENT_IDX[pid])
            stats["lib_rows"] += 1
            stats["lib_stage%d" % stage] += 1
            stats["lib_arm" + r["arm"]] += 1
            stats["lib_outcome:" + oc] += 1
    return k, stats, L, pidx


def run_node(k):
    k, st1, pos_c, var_c, pidx_pos, pidx_var = phase1(k)
    k, st2, lib_c, pidx_lib = lib_phase1(k)
    os.makedirs(TMP, exist_ok=True)
    for s in range(S_POS):
        t = table(pos_c[s], POS_SCHEMA).append_column("_pidx", pa.array(pidx_pos[s], pa.int32()))
        write_ipc("%s/pos.s%d.n%02d.arrow" % (TMP, s, k), t)
    for s in range(S_VAR):
        t = table(var_c[s], VAR_SCHEMA).append_column("_pidx", pa.array(pidx_var[s], pa.int32()))
        write_ipc("%s/var.s%d.n%02d.arrow" % (TMP, s, k), t)
    for s in range(S_LIB):
        t = table(lib_c[s], LIB_SCHEMA).append_column("_pidx", pa.array(pidx_lib[s], pa.int32()))
        write_ipc("%s/lib.s%d.n%02d.arrow" % (TMP, s, k), t)
    st = collections.Counter(st1)
    st.update(st2)
    return k, dict(st)


def phase2(job):
    name, s, n_shards, schema, sort_keys, level, rgs = job
    tabs = []
    for k in range(N_NODES):
        path = "%s/%s.s%d.n%02d.arrow" % (TMP, name, s, k)
        with pa.OSFile(path, "rb") as src:
            tabs.append(ipc.open_file(src).read_all())
    t = pa.concat_tables(tabs)
    idx = pc.sort_indices(t, sort_keys=sort_keys)
    t = t.take(idx)
    pid_arr = pa.array(PARENT_UIDS)
    folder = {"pos": "dms_positions", "var": "dms_variants", "lib": "combinatorial_library"}[name]
    d = os.path.join(OUT, folder)
    os.makedirs(d, exist_ok=True)
    path = "%s/train-%05d-of-%05d.parquet" % (d, s, n_shards)
    w = pq.ParquetWriter(path + ".inprogress", schema, compression="zstd", compression_level=level, use_dictionary=True,
                         dictionary_pagesize_limit=16 << 20, data_page_size=1 << 20)
    step = 2_000_000
    rows = 0
    for i in range(0, t.num_rows, step):
        chunk = t.slice(i, step)
        pidx = chunk["_pidx"].combine_chunks()
        cols = {f.name: chunk[f.name] for f in schema if f.name != "parent_uid"}
        cols["parent_uid"] = pid_arr.take(pidx)
        out = pa.table({f.name: cols[f.name] for f in schema}, schema=schema)
        w.write_table(out, row_group_size=rgs)
        rows += out.num_rows
    w.close()
    os.replace(path + ".inprogress", path)
    return name, s, rows, os.path.getsize(path), os.path.basename(path)


def main():
    global PARENTS, PARENT_ORDER, PARENT_IDX, STATEMENTS, CLUSTER, PARENT_UIDS
    t0 = time.time()
    split2 = load_split_v2()
    CLUSTER = {u: int(v["cluster"]) for u, v in split2.items()}
    check("sha256 parents.jsonl", sha256_file(CONFIG["PARENTS"]), SHA_EXPECTED["parents.jsonl"])
    for line in open(CONFIG["PARENTS"]):
        r = json.loads(line)
        PARENTS["%s|%s|%d" % (r["uid"], r["lineage"], r["draw"])] = r["code"]
    check("parents", len(PARENTS), 30294)
    PARENT_ORDER = sorted(PARENTS, key=lambda p: (p.split("|")[0], p))
    PARENT_UIDS = PARENT_ORDER
    PARENT_IDX = {p: i for i, p in enumerate(PARENT_ORDER)}
    need = {p.split("|")[0] for p in PARENTS}
    for line in open(CONFIG["STATEMENTS"]):
        r = json.loads(line)
        if r["uid"] in need:
            STATEMENTS[r["uid"]] = r["statement"]
    for p in PARENT_ORDER:
        NODE_PARENTS[H4(p) % N_NODES].append(p)
    nodes = list(range(N_NODES))
    if LIMIT:
        nodes = nodes[:LIMIT]
        for k in range(N_NODES):
            if k not in nodes:
                NODE_PARENTS[k] = []
    os.makedirs(TMP, exist_ok=True)
    if LIMIT:        # phase 2 expects 64 node files: write empty ones for the nodes that are skipped
        for k in range(N_NODES):
            if k not in nodes:
                for s in range(S_POS):
                    write_ipc("%s/pos.s%d.n%02d.arrow" % (TMP, s, k), table({f.name: [] for f in POS_SCHEMA}, POS_SCHEMA).append_column("_pidx", pa.array([], pa.int32())))
                for s in range(S_VAR):
                    write_ipc("%s/var.s%d.n%02d.arrow" % (TMP, s, k), table({f.name: [] for f in VAR_SCHEMA}, VAR_SCHEMA).append_column("_pidx", pa.array([], pa.int32())))
                for s in range(S_LIB):
                    write_ipc("%s/lib.s%d.n%02d.arrow" % (TMP, s, k), table({f.name: [] for f in LIB_SCHEMA}, LIB_SCHEMA).append_column("_pidx", pa.array([], pa.int32())))
    ctx = mp.get_context("fork")
    stats = collections.Counter()
    with ctx.Pool(min(n_workers(64), len(nodes))) as pool:
        for k, st in pool.imap_unordered(run_node, nodes):
            stats.update(st)
            log("node", k, "done", st.get("positions"), st.get("alternatives"), st.get("lib_rows"))
    log("phase 1 done in %d s" % (time.time() - t0))
    jobs = []
    for s in range(S_POS):
        jobs.append(("pos", s, S_POS, POS_SCHEMA, [("_pidx", "ascending"), ("token_pos", "ascending")], 9, 500_000))
    for s in range(S_VAR):
        jobs.append(("var", s, S_VAR, VAR_SCHEMA, [("_pidx", "ascending"), ("token_pos", "ascending"), ("alt_rank", "ascending")], 6, 1_000_000))
    for s in range(S_LIB):
        jobs.append(("lib", s, S_LIB, LIB_SCHEMA, [("_pidx", "ascending"), ("arm", "ascending"), ("n_edits", "ascending"), ("variant_uid", "ascending")], 6, 500_000))
    res = collections.defaultdict(list)
    with ctx.Pool(len(jobs)) as pool:
        for name, s, rows, size, fn in pool.imap_unordered(phase2, jobs):
            res[name].append({"file": fn, "rows": rows, "bytes": size})
            log("phase 2", name, s, rows, size)
    totals = {n: sum(x["rows"] for x in v) for n, v in res.items()}
    check_count("dms_positions", totals["pos"])
    check_count("dms_variants", totals["var"])
    check_count("combinatorial_library", totals["lib"])
    check("rows equal accumulators: positions", totals["pos"], stats["positions"])
    check("rows equal accumulators: variants", totals["var"], stats["alternatives"])
    check("rows equal accumulators: library", totals["lib"], stats["lib_rows"])
    if not LIMIT:
        for key, exp in (("site:essential_dead", 1369490), ("site:essential_partial", 1096000), ("site:neutral", 820874),
                         ("site:mutable_interface", 885074), ("site:unclassified", 797659), ("alt:binder", 19495236),
                         ("alt:partial_binder", 16931504), ("lib_stage1", 12123198), ("lib_stage2", 347355), ("lib_stage3", 453015),
                         ("lib_armA", 9914984), ("lib_armB", 1037236), ("lib_armC", 1037248), ("lib_armD", 934100)):
            check("audited count " + key, stats[key], exp)
        check("parents", stats["parents"], 30294)
        check("alternatives passing none (non_binder)", stats["alternatives"] - stats["alt:binder"] - stats["alt:partial_binder"], 41757597)
    check("parents whose reconstructed token spans equal the stored spans", stats["parents_span_validated"], stats["parents"])
    for f in glob.glob(TMP + "/*.arrow"):
        os.remove(f)
    os.rmdir(TMP)
    ok = write_manifest("dms_library", {"write": dict(res), "stats": dict(stats), "shards": {"pos": S_POS, "var": S_VAR, "lib": S_LIB},
                                        "seconds": round(time.time() - t0)})
    log("done", dict(stats))
    sys.exit(0 if ok else 2)


if __name__ == "__main__":
    main()
