#!/usr/bin/env python3
"""Config 2 (repertoire): one row per generated program, 11,065 problems x 7 lineages x 16 draws.

Sources: generation outputs of gate 2 (code, tokens, model), per-test verdict strings of gate 2, parents of gate 3 (reference binders), split_v2 (cluster).
Clonotype assignments were NOT stored per program by the original gates (gate 3 stored counts only). They are RECOMPUTED here with the code of gate 3 and of
clonotype_levels.py (greedy leader clustering on token 3-gram Jaccard, same program order) and checked against the stored counts of EVERY problem:
the number of clonotypes per problem must equal the gate 3 count (token level, 0.50, 0.70, 0.80) and the clonotype_levels count (names and syntax tree, 0.80).
A clonotype id is the 0-based rank of its leader within the problem, in the order of the gate 3 program list.
"""
import ast, builtins, keyword, multiprocessing as mp, warnings
from export_common import *

N_SHARDS = int(os.environ.get("REPERTOIRE_SHARDS", "2"))
TH = (0.5, 0.7, 0.8)
KEEP = set(keyword.kwlist) | set(dir(builtins))
TOKRE = re.compile(r"[A-Za-z_]\w*|\d+|\S")

SCHEMA = pa.schema([
    ("program_uid", pa.string()), ("problem_uid", pa.string()), ("lineage", pa.string()), ("model", pa.string()),
    ("temperature", pa.float32()), ("draw_idx", pa.int8()), ("generated_tokens", pa.int32()), ("hit_token_budget", pa.bool_()),
    ("code", pa.string()), ("verdict_string", pa.string()), ("n_tests", pa.int16()), ("outcome_class", pa.string()), ("pass_fraction", pa.float32()),
    ("clonotype_token_050", pa.int16()), ("clonotype_token_070", pa.int16()), ("clonotype_token_080", pa.int16()),
    ("clonotype_norm_080", pa.int16()), ("clonotype_ast_080", pa.int16()), ("ast_parse_failed", pa.bool_()),
    ("is_reference_binder", pa.bool_()), ("holdprog_withheld", pa.bool_()), ("cluster_id", pa.int32()),
])

BY = None          # uid -> list of (lineage, model, draw, temperature, code, new_tokens, hit_budget, verdict), set before the pool forks


def shingles(toks, n=3):
    return frozenset(zip(*[toks[i:] for i in range(n)])) if len(toks) >= n else frozenset([tuple(toks)])


def jac(x, y):
    u = len(x | y)
    return len(x & y) / u if u else 1.0


def assign(sets, t):
    """Greedy leader clustering identical to gate3.leaders: each item joins the first leader with J >= t, else becomes a leader.
    Returns the leader rank of every item and the number of leaders."""
    reps, out = [], []
    for s in sets:
        for k, r in enumerate(reps):
            if jac(s, r) >= t:
                out.append(k)
                break
        else:
            reps.append(s)
            out.append(len(reps) - 1)
    return out, len(reps)


def names_tokens(toks):
    return ["N" if re.match(r"[A-Za-z_]", t) and t not in KEEP else t for t in toks]


def tree_seq(code):
    try:
        return [type(n).__name__ for n in ast.walk(ast.parse(code))]
    except Exception:
        return None


def work(uid):
    warnings.simplefilter("ignore")
    progs = BY[uid]
    toks = [TOKRE.findall(p[4]) for p in progs]
    A = [shingles(t) for t in toks]
    B = [shingles(names_tokens(t)) for t in toks]
    seqs = [tree_seq(p[4]) for p in progs]
    C = [shingles(s) if s else B[i] for i, s in enumerate(seqs)]
    res = {"uid": uid, "tok": {}, "n_clono": {}}
    for t in TH:
        res["tok"][t], res["n_clono"][("tok", t)] = assign(A, t)
    res["norm"], res["n_clono"][("norm", 0.8)] = assign(B, 0.8)
    res["ast"], res["n_clono"][("ast", 0.8)] = assign(C, 0.8)
    res["parse_failed"] = [s is None for s in seqs]
    res["email"] = sum(1 for p in progs if EMAIL_RE.search(p[4]))
    return res


def main():
    global BY
    t0 = time.time()
    split2 = load_split_v2()
    check("sha256 parents.jsonl", sha256_file(CONFIG["PARENTS"]), SHA_EXPECTED["parents.jsonl"])
    parents = set(load_parents_keys())
    check("parents unique", len(parents), 30294)
    # verdicts
    keep = None
    if LIMIT:        # smoke test: only the programs of the first LIMIT problems of the problem file
        keep = []
        for line in open(CONFIG["PROBLEMS"]):
            keep.append(json.loads(line)["uid"])
            if len(keep) >= LIMIT:
                break
        keep_pat = ['"uid": "%s"' % u for u in keep]
    V = {}
    for fn in sorted(glob.glob(CONFIG["VERDICT_DIR"] + "/verdicts_*.jsonl")):
        for line in open(fn):
            if keep and not any(p in line[:80] for p in keep_pat):
                continue
            r = json.loads(line)
            k = (r["uid"], r["lineage"], r["draw"])
            assert k not in V, ("duplicate verdict", k)
            V[k] = r["v"]
    log("verdicts", len(V))
    # generations, in the order of gate 3 (sorted file names, file order)
    by = collections.defaultdict(list)
    n_gen = 0
    files = sorted(glob.glob(CONFIG["GEN_OUT_DIR"] + "/*.jsonl"))
    for fn in files:
        for line in open(fn):
            if keep and not any(p in line[:400] for p in keep_pat):
                continue
            s = json.loads(line)
            n_gen += 1
            v = V.pop((s["uid"], s["lineage"], s["draw"]))     # KeyError = a program without verdict (or a duplicate)
            by[s["uid"]].append((s["lineage"], s["model"], s["draw"], s["temperature"], s["code"], s["new_tokens"], bool(s["hit_budget"]), v))
    check("generation records", n_gen, 1239280 if not LIMIT else n_gen)
    check("verdicts without a program", len(V), 0 if not LIMIT else len(V))
    uids = sorted(by)
    if LIMIT:
        uids = uids[:LIMIT]
    check("problems with programs", len(by), 11065 if not LIMIT else len(by))
    # expected clonotype counts
    g3 = {}
    for line in open(CONFIG["GATE3_PROBLEMS"]):
        r = json.loads(line)
        g3[r["uid"]] = r["clonotypes"]
    cl = {}
    for line in open(CONFIG["CLONO_LEVELS"]):
        r = json.loads(line)
        cl[r["uid"]] = r["levels"]
    # tests per problem for the verdict-length check
    ntests = {}
    for line in open(CONFIG["PROBLEMS"]):
        r = json.loads(line)
        ntests[r["uid"]] = len(r["tests"])
    BY = by
    w = ShardedParquet("repertoire", "train", N_SHARDS, SCHEMA, level=9, row_group_size=20_000)
    buf = [{k: [] for k in SCHEMA.names} for _ in range(N_SHARDS)]
    stats = collections.Counter()
    bad_counts = collections.Counter()

    def flush(s):
        if buf[s]["program_uid"]:
            w.write(s, pa.table(buf[s], schema=SCHEMA))
            buf[s] = {k: [] for k in SCHEMA.names}

    ctx = mp.get_context("fork")
    with ctx.Pool(n_workers(240)) as pool:
        for res in pool.imap(work, uids, chunksize=4):
            uid = res["uid"]
            progs = BY[uid]
            for t in TH:
                if res["n_clono"][("tok", t)] != g3[uid]["%.2f" % t]["all"]:
                    bad_counts["token_%.2f" % t] += 1
            if res["n_clono"][("norm", 0.8)] != cl[uid]["names"]["0.80"]["all"]:
                bad_counts["norm_0.80"] += 1
            if res["n_clono"][("ast", 0.8)] != cl[uid]["tree"]["0.80"]["all"]:
                bad_counts["ast_0.80"] += 1
            stats["problems_clonotype_checked"] += 1
            stats["email_in_code"] += res["email"]
            stats["ast_parse_failed"] += sum(res["parse_failed"])
            cl_id = int(split2[uid]["cluster"])
            s = shard_of_cluster(cl_id, N_SHARDS)
            order = sorted(range(len(progs)), key=lambda i: (progs[i][0], progs[i][2]))
            b = buf[s]
            for i in order:
                lin, model, draw, temp, code, ntok, hit, v = progs[i]
                if len(v) != ntests[uid]:
                    stats["verdict_length_mismatch"] += 1
                oc, npass, nt, _ = vinfo(v)
                key = "%s|%s|%d" % (uid, lin, draw)
                b["program_uid"].append(key); b["problem_uid"].append(uid); b["lineage"].append(lin); b["model"].append(model)
                b["temperature"].append(temp); b["draw_idx"].append(draw); b["generated_tokens"].append(ntok); b["hit_token_budget"].append(hit)
                b["code"].append(code); b["verdict_string"].append(v); b["n_tests"].append(nt); b["outcome_class"].append(oc)
                b["pass_fraction"].append(npass / nt if nt else 0.0)
                b["clonotype_token_050"].append(res["tok"][0.5][i]); b["clonotype_token_070"].append(res["tok"][0.7][i]); b["clonotype_token_080"].append(res["tok"][0.8][i])
                b["clonotype_norm_080"].append(res["norm"][i]); b["clonotype_ast_080"].append(res["ast"][i]); b["ast_parse_failed"].append(res["parse_failed"][i])
                b["is_reference_binder"].append(key in parents); b["holdprog_withheld"].append(H4("holdprog|" + key) % 10 == 0)
                b["cluster_id"].append(cl_id)
                stats["rows"] += 1
                stats["is_reference_binder"] += key in parents
                stats["holdprog_withheld"] += H4("holdprog|" + key) % 10 == 0
                stats["outcome:" + oc] += 1
                stats["hit_token_budget"] += hit
            if len(b["program_uid"]) >= 20_000:
                flush(s)
    for s in range(N_SHARDS):
        flush(s)
    info = w.close()
    check_count("repertoire", info["rows"])
    if not LIMIT:
        check("reference binders True", stats["is_reference_binder"], 30294)
    for k in ("token_0.50", "token_0.70", "token_0.80", "norm_0.80", "ast_0.80"):
        check("problems whose recomputed clonotype count differs from the stored one: " + k, bad_counts[k], 0)
    check("verdict length differs from the problem's test count", stats["verdict_length_mismatch"], 0)
    ok = write_manifest("repertoire", {"write": info, "stats": dict(stats), "clonotype_count_mismatches": dict(bad_counts),
                                       "n_shards": N_SHARDS, "seconds": round(time.time() - t0)})
    log("done repertoire", info, dict(stats))
    sys.exit(0 if ok else 2)


if __name__ == "__main__":
    main()
