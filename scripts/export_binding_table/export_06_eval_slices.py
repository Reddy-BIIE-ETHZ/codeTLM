#!/usr/bin/env python3
"""Config 10 to 14: the held-out evaluation slices of the binding table, rebuilt from the public Parquet tables and split v2 alone.

    python3 export_06_eval_slices.py DATASET_DIR SPLIT_V2_JSON OUT_DIR

DATASET_DIR holds the configs of the dataset (`dms_variants/`, `combinatorial_library/`, `neighbour_runs/`). Nothing else is needed: every slice is selected by a rule
of the original build, applied to columns that the tables carry, and each result was checked against the sample of the original build (below).

    eval_single_token_heldout      98,136 single-token variants of the full scan, 4,907 held-out parents (1,150 problems with a binder): for each parent and each class
                                   (survives = passes every test, killed = fails at least one) the 10 variants with the smallest blake2b-8 of "parent|token_pos|alt_rank".
    eval_combinatorial_heldout     228,556 multi-token variants of 3,900 held-out parents (1,098 problems): for each parent and class the 30 variants with the smallest
                                   blake2b-8 of "parent|arm|k|json(edits)" (k is the ladder step, recovered from the hash inside `variant_uid`); parents with only surviving variants
                                   (1,002 parents, 29,930 variants) have nothing to compare with and are left out, as in the paper.
    eval_per_test_heldout          6,539 partial-binder variants (some tests pass, some fail) of the scan sample, from 969 problems: the evaluation half (parity 1 of the
                                   blake2b-4 of "variant_key|p6hist"); `per_test_history_half` holds the other 6,590, which give the failure history of each test.
    eval_neighbours_heldout        196,280 cross-binding verdicts of the 4,907 held-out parents against 20 nearest and 20 random other problems.

Checks made against the original build (results of the gate 26 and 27 sample files of the development repository): the scan selection and the library selection reproduce the
stored sample exactly (same variants, same ladder steps, same class counts); the rebuilt scan keys equal the 98,136 keys of the evaluation set; 13,129 partial variants, 6,539 in the
evaluation half from 969 problems; the neighbour slice has 196,280 rows. The numbers are written to manifests/eval_slices.json.
"""
import collections, hashlib, json, os, sys
import pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq

DS, SPLIT, OUT = sys.argv[1:4]
B = hashlib.blake2b
H8 = lambda s: int(B(s.encode(), digest_size=8).hexdigest(), 16)
H4 = lambda s: int(B(s.encode(), digest_size=4).hexdigest(), 16)
LIB_CAP, SCAN_CAP, KMAX = 30, 10, 400
split = json.load(open(SPLIT))
held = sorted(u for u, s in split.items() if s["role"] == "heldout")
os.makedirs(OUT, exist_ok=True)


def write(cfg, table):
    d = os.path.join(OUT, cfg); os.makedirs(d, exist_ok=True)
    pq.write_table(table, os.path.join(d, "train-00000-of-00001.parquet"), compression="zstd")
    print(cfg, table.num_rows, flush=True)


def unrle(s):
    out, n, ch = [], "", None
    for c in s:
        if c.isdigit(): n += c
        else:
            if ch is not None: out.append(ch * int(n or 1))
            ch, n = c, ""
    if ch is not None: out.append(ch * int(n or 1))
    return "".join(out)


def read(cfg, cols):
    t = pq.read_table(os.path.join(DS, cfg), columns=cols)
    return t


def held_filter(t, col):
    return t.filter(pc.is_in(t[col], value_set=pa.array(held)))


# ------------------------------------------------------------------------------------------------------------------ library (needed first: its size shifts the scan keys)
lib_cols = ["variant_uid", "parent_uid", "problem_uid", "cluster_id", "arm", "stage", "n_edits", "full_interface_flag", "edited_positions", "alt_ranks", "n_edits_passed_alone",
            "verdict_string", "outcome_class", "parent_token3_jaccard"]
lib = held_filter(read("combinatorial_library", lib_cols), "problem_uid")
cand = collections.defaultdict(list)
lvu, lpar, larm, lep, lar, loc = (lib[c].to_pylist() for c in ("variant_uid", "parent_uid", "arm", "edited_positions", "alt_ranks", "outcome_class"))
for i in range(lib.num_rows):
    ed = sorted(zip(lep[i], lar[i])); es = ";".join("%d.%d" % x for x in ed); suf = lvu[i].rsplit("|", 1)[1]; k = None
    for kk in range(KMAX):
        if B(("%s|%d|%s" % (larm[i], kk, es)).encode(), digest_size=8).hexdigest() == suf: k = kk; break
    assert k is not None, lvu[i]
    ident = "%s|%s|%d|%s" % (lpar[i], larm[i], k, json.dumps([list(x) for x in ed]))
    cand[(lpar[i], loc[i] == "binder")].append((H8(ident), i, k))
lib_sel, lib_order = {}, {}
for key, L in cand.items():
    L.sort()
    lib_order[key] = [i for h, i, k in L[:LIB_CAP]]
    for h, i, k in L[:LIB_CAP]: lib_sel[i] = k
print("library sample", len(lib_sel), flush=True)
# ------------------------------------------------------------------------------------------------------------------ scan
scan_cols = ["parent_uid", "problem_uid", "cluster_id", "token_pos", "alt_rank", "alt_text", "alt_token_id_derived", "outcome_class", "n_passed", "n_tests", "verdict_rle"]
sc = held_filter(read("dms_variants", scan_cols), "problem_uid")
par, pos, alt, oc2 = (sc[c].to_pylist() for c in ("parent_uid", "token_pos", "alt_rank", "outcome_class"))
by = collections.defaultdict(list)
for i in range(sc.num_rows): by[(par[i], oc2[i] == "binder")].append((H8("%s|%d|%d" % (par[i], pos[i], alt[i])), i))
chosen = {}
for key, L in by.items():
    L.sort()
    for h, i in L[:SCAN_CAP]: chosen[i] = key
# the original key of a variant: uid|vscan_<lineage>_<draw>|<running index>, the index counting, per parent, the library items (survivors first) and the scan items in the order of selection
order = collections.defaultdict(list)
for i, key in chosen.items(): order[key].append((H8("%s|%d|%d" % (par[i], pos[i], alt[i])), i))
vkey, lkey = {}, {}
for p in sorted({k[0] for k in by} | {k[0] for k in lib_order}):
    n = 0
    uid, lin, draw = p.split("|")
    for ok in (True, False):
        for i in lib_order.get((p, ok), []):
            lkey[i] = "%s|vlib_%s_%s|%d" % (uid, lin, draw, n); n += 1
        for h, i in sorted(order.get((p, ok), [])):
            vkey[i] = "%s|vscan_%s_%s|%d" % (uid, lin, draw, n); n += 1
surv = collections.Counter(); kill = collections.Counter()
for i in lib_sel: (surv if loc[i] == "binder" else kill)[lpar[i]] += 1
both = {p for p in set(surv) | set(kill) if surv[p] > 0 and kill[p] > 0}
idx = sorted(i for i in lib_sel if lpar[i] in both)
ks = pa.array([lib_sel[i] for i in idx], pa.int16())
sub = lib.take(pa.array(idx))
sub = sub.append_column("variant_key", pa.array([lkey[i] for i in idx])).append_column("survives", pa.array([loc[i] == "binder" for i in idx])).append_column("ladder_k", ks)
write("eval_combinatorial_heldout", sub)
lib_stats = {"sample_variants": len(lib_sel), "sample_survivors": sum(1 for i in lib_sel if loc[i] == "binder"), "parents_in_sample": len({lpar[i] for i in lib_sel}), "parents_with_both_classes": len(both),
             "variants_in_slice": len(idx), "variants_of_survivor_only_parents": len(lib_sel) - len(idx), "problems_in_slice": len({lib["problem_uid"][i].as_py() for i in idx})}

idx = sorted(chosen)
t = sc.take(pa.array(idx))
verd = [unrle(sc["verdict_rle"][i].as_py()) for i in idx]
t = t.append_column("survives", pa.array([oc2[i] == "binder" for i in idx])).append_column("variant_key", pa.array([vkey[i] for i in idx])).append_column("verdict_string", pa.array(verd))
t = t.drop_columns(["verdict_rle"])
write("eval_single_token_heldout", t)
part = [j for j, i in enumerate(idx) if oc2[i] == "partial_binder"]
half = {j: H4(vkey[idx[j]] + "|p6hist") % 2 for j in part}
ev = [j for j in part if half[j] == 1]; hi = [j for j in part if half[j] == 0]
write("eval_per_test_heldout", t.take(pa.array(ev)))
write("per_test_history_half", t.take(pa.array(hi)))
scan_stats = {"variants": len(idx), "parents": len({par[i] for i in idx}), "problems_with_binder": len({sc["problem_uid"][i].as_py() for i in idx if oc2[i] == "binder"}), "partial_variants": len(part),
              "evaluation_half": len(ev), "evaluation_half_problems": len({sc["problem_uid"][idx[j]].as_py() for j in ev}), "history_half": len(hi)}

# ------------------------------------------------------------------------------------------------------------------ neighbours
nb = held_filter(read("neighbour_runs", ["parent_uid", "parent_problem_uid", "unrelated_problem_uid", "neighbour_role", "neighbour_rank", "cosine", "word3gram_jaccard", "verdict_string", "outcome_class", "passes_every_test"]), "parent_problem_uid")
role = [split.get(u, {}).get("role", "none") for u in nb["unrelated_problem_uid"].to_pylist()]
nb = nb.append_column("target_role_split_v2", pa.array(role))
write("eval_neighbours_heldout", nb)
stats = {"scan": scan_stats, "library": lib_stats, "neighbours": {"rows": nb.num_rows, "parents": len(set(nb["parent_uid"].to_pylist()))}, "heldout_problems_split_v2": len(held)}
os.makedirs(os.path.join(OUT, "manifests"), exist_ok=True)
json.dump(stats, open(os.path.join(OUT, "manifests", "eval_slices.json"), "w"), indent=1)
print(json.dumps(stats, indent=1))
