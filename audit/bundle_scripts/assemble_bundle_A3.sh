#!/bin/bash
# Assembles the A3 bundle (package P4, scaling) on the Mac: the files inherited from the A2 bundle (split, statements, three tables, the arm minus_variants of gate 13 that the endpoint of gate 16 must reproduce),
# the results of gates 15 to 18 that are in the repository (the per-run npz files of gates 16 and 17 included, which are not committed), and the new parts fetched from ALPS (token files, tokenizer, accounting).
#   bash assemble_bundle_A3.sh REPO_DIR A2_BUNDLE_DIR NEW_PARTS_DIR OUT_BUNDLE_DIR
# NEW_PARTS_DIR holds p4/ntok (keys_*.json and ntok_*.json of gate17/feats_15_programs and feats_15_problems on ALPS), tokenizer/ (Qwen2.5-Coder-7B), jobs/sacct_P4.csv.
set -euo pipefail
REPO=$1; A2=$2; NEW=$3; OUT=$4
mkdir -p "$OUT/tables" "$OUT/gate13/perproblem/main4" "$OUT/p4"
rsync -a "$A2/split" "$A2/statements" "$OUT/"
for f in programs.csv.gz problems.csv passing_programs.jsonl.gz; do cp -p "$A2/tables/$f" "$OUT/tables/"; done
cp -p "$A2/gate13/spec_meta.npz" "$A2/gate13/held_problems.json" "$OUT/gate13/"
for p in p0 p1 p2 p3; do mkdir -p "$OUT/gate13/perproblem/main4/$p"; cp -p "$A2"/gate13/perproblem/main4/$p/perproblem_minus_variants_s?_e3.npz "$A2"/gate13/perproblem/main4/$p/perproblem_ref_frozen_s0_e0.npz "$OUT/gate13/perproblem/main4/$p/" 2>/dev/null || true; done
for g in gate15 gate16 gate17 gate18; do rsync -a --exclude 'Icon*' --exclude '__pycache__' "$REPO/results/$g/" "$OUT/p4/$g/"; done
rsync -a "$NEW"/ "$OUT"/
find "$OUT" -name 'Icon*' -delete 2>/dev/null || true
echo "bundle assembled: $(du -sh "$OUT" | cut -f1)"
