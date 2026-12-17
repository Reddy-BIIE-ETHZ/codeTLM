#!/bin/bash
# Assembles the A4 bundle (packages P5, P6, P7) on the Mac: the files inherited from the A3 follow-up bundle (split, statements, the three tables, tokenizer) and from the A2 bundle (the other tables, the one-body scores of gate 12, the papers),
# the papers of the drug-target and the generation work from the project folder, and the parts fetched from ALPS by the audit preparation (heads, decoders, samples, accounting, hashes).
#   bash assemble_bundle_A4.sh A3F_BUNDLE_DIR A2_BUNDLE_DIR NEW_PARTS_DIR REFS_DIR OUT_BUNDLE_DIR
# The history bundle (repo.bundle), HASHES_SCRIPTS.txt and HASHES.txt are made by the freeze procedure in audit/A4/FREEZE.md, after this script.
set -euo pipefail
A3F=$1; A2=$2; NEW=$3; REFS=$4; OUT=$5
mkdir -p "$OUT/tables" "$OUT/refs"
rsync -a --exclude 'Icon*' "$A3F/split" "$A3F/statements" "$A3F/tokenizer" "$OUT/"
rsync -a --exclude 'Icon*' "$A2/tables/" "$OUT/tables/"
for f in programs.csv.gz problems.csv passing_programs.jsonl.gz; do cp -p "$A3F/tables/$f" "$OUT/tables/"; done
rsync -a --exclude 'Icon*' "$A2/gate12" "$OUT/"
for f in "Reddy_dtSFM_bioRxiv_2026.pdf" "4-8_Taft_DML-RBD_Cell_2022.pdf" "4-9_Mason_DL-Ab_NatBME_2021.pdf"; do cp -p "$A2/refs/$f" "$OUT/refs/"; done
cp -p "$REFS/Reddy_GenLoop_2026_bioRxiv.pdf" "$OUT/refs/"
rsync -a --exclude 'Icon*' "$NEW"/ "$OUT"/
find "$OUT" -name 'Icon*' -delete 2>/dev/null || true
echo "bundle assembled: $(du -sh "$OUT" | cut -f1)"
