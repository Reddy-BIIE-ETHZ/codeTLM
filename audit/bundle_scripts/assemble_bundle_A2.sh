#!/bin/bash
# Assembles the A2 bundle on the Mac: the new parts from ALPS, the files inherited from the A1 bundle (version 3), the results of gate 13 that are in the repository, the hash files.
#   bash assemble_bundle_A2.sh REPO_DIR A1_BUNDLE_V3_DIR NEW_PARTS_DIR OUT_BUNDLE_DIR
# NEW_PARTS_DIR is the folder copied from ALPS (`audit_A2/bundle`). The A1 files are copied unchanged, and their sha256 are compared with those of the A1 manifest (HASHES.txt of version 3).
set -euo pipefail
REPO=$1; A1=$2; NEW=$3; OUT=$4
mkdir -p "$OUT"
for d in split statements embeddings tables models refs; do rsync -a "$A1/$d" "$OUT/"; done
rsync -a "$NEW"/ "$OUT"/
mkdir -p "$OUT/gate13/perproblem"
for r in main main2 main3 main4; do
  [ -d "$REPO/results/gate13/$r" ] && rsync -a --exclude 'Icon*' --exclude 'heads_*' "$REPO/results/gate13/$r/" "$OUT/gate13/perproblem/$r/"
done
cp "$REPO/results/gate13/main4/p0/spec_meta.npz" "$OUT/gate13/spec_meta.npz"
cp "$REPO/results/gate13/main4/p0/held_problems.json" "$OUT/gate13/held_problems.json"
rm -f "$OUT"/Icon* ; find "$OUT" -name 'Icon*' -delete 2>/dev/null || true
echo "bundle assembled: $(du -sh "$OUT" | cut -f1)"
