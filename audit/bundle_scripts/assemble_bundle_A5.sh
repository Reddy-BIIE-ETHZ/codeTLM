#!/bin/bash
# Assembles the A5 bundle (decoder scaling, P8 part 2 Part B) on the Mac: the inherited files from the A4 follow-up bundle (programs and problems tables, split v2, the gate 1 tests) and the parts fetched from ALPS by scripts/audit/a5_build.py (+ sacct).
#   bash assemble_bundle_A5.sh A4F_BUNDLE_DIR NEW_PARTS_DIR OUT_BUNDLE_DIR
# HASHES.txt, HASHES_SCRIPTS.txt and the history bundle (repo.bundle) are made by the freeze procedure after this script.
set -euo pipefail
A4F=$1; NEW=$2; OUT=$3
mkdir -p "$OUT/tables" "$OUT/split" "$OUT/inherited/gate1/final"
for f in programs.csv.gz problems.csv; do cp -p "$A4F/tables/$f" "$OUT/tables/"; done
cp -p "$A4F/split/split_v2.json" "$A4F/split/split_v2_sha256.txt" "$OUT/split/"
cp -p "$A4F/inherited/gate1/final/problems_gate1_all.jsonl" "$OUT/inherited/gate1/final/"
rsync -a --exclude 'Icon*' "$NEW"/ "$OUT"/
find "$OUT" -name 'Icon*' -delete 2>/dev/null || true
echo "bundle assembled: $(du -sh "$OUT" | cut -f1), files: $(find "$OUT" -type f | wc -l)"
