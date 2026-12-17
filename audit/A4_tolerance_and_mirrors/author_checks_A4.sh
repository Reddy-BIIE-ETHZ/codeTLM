#!/bin/bash
# Author's checks before the freeze of A4: regenerates committed tables of P5, P6 and P7 from the checkout and the bundle and compares them with the committed ones. Not audit evidence.
#   bash author_checks_A4.sh REPO BUNDLE OUT
set -uo pipefail
R=$(cd "$1" && pwd); B=$(cd "$2" && pwd); OUT=$3; rm -rf "$OUT"; mkdir -p "$OUT"; OUT=$(cd "$OUT" && pwd)
ok(){ echo "[$1] $2"; }
cd $R
# P5 gate 21, 22
python3 scripts/gate21/gate21_analyse.py results/gate19 results/gate20 results/gate10/final_results.json $OUT/g21 > $OUT/g21.log 2>&1
for f in gate21_tables.md gate21_curves.csv gate21_summary.json; do cmp -s $OUT/g21/$f results/gate21/$f && ok P5-g21 "$f identical" || ok P5-g21 "$f DIFFERENT"; done
python3 scripts/gate22/gate22_analyse.py results/gate19 results/gate20 $OUT/g22 > $OUT/g22.log 2>&1
for f in gate22_tables.md gate22_summary.json; do cmp -s $OUT/g22/$f results/gate22/$f && ok P5-g22 "$f identical" || ok P5-g22 "$f DIFFERENT"; done
# P5 gate 23
W=$OUT/ws23; mkdir -p $W/results/gate23 $W/scripts; ln -s $R/results/gate19 $W/results/gate19; ln -s $R/scripts/gate21 $W/scripts/gate21; ln -s $R/results/gate23/sample.json $W/results/gate23/sample.json; ln -s $R/results/gate23/runs $W/results/gate23/runs
(cd $W && python3 $R/scripts/gate23/gate23_analyse.py > $OUT/g23.log 2>&1)
for f in gate23_tables.md gate23_summary.json; do cmp -s $W/results/gate23/$f results/gate23/$f && ok P5-g23 "$f identical" || ok P5-g23 "$f DIFFERENT"; done
W2=$OUT/ws_sample; mkdir -p $W2/results/gate23; ln -s $R/results/gate19 $W2/results/gate19
(cd $W2 && python3 $R/scripts/gate23/gate23_sample.py > $OUT/g23s.log 2>&1)
for f in sample.json keys.json; do cmp -s $W2/results/gate23/$f results/gate23/$f && ok P5-g23sample "$f identical" || ok P5-g23sample "$f DIFFERENT"; done
# P6 gate 25, 26, 27
mkdir -p $OUT/r25/results/gate25 && cp results/gate25/pairs_scores.npz $OUT/r25/results/gate25/ && (cd $OUT/r25 && python3 $R/scripts/gate25/gate25_analyse.py > ../g25.log 2>&1)
for f in gate25_tables.md gate25_summary.json; do cmp -s $OUT/r25/results/gate25/$f results/gate25/$f && ok P6-g25 "$f identical" || ok P6-g25 "$f DIFFERENT"; done
mkdir -p $OUT/r26/results/gate26 $OUT/r26/results/gate24; cp results/gate26/{meta_all,variants_held_scores,parse}.npz $OUT/r26/results/gate26/; cp results/gate24/inventory_dms.json $OUT/r26/results/gate24/
(cd $OUT/r26 && python3 $R/scripts/gate26/gate26_analyse.py > ../g26.log 2>&1)
for f in gate26_tables.md gate26_summary.json; do cmp -s $OUT/r26/results/gate26/$f results/gate26/$f && ok P6-g26 "$f identical" || ok P6-g26 "$f DIFFERENT"; done
mkdir -p $OUT/r27/results/gate27 && cp results/gate27/{labels.npz,testmeta.json} $B/heads/gate27/out_scores.npz $OUT/r27/results/gate27/ && (cd $OUT/r27 && python3 $R/scripts/gate27/gate27_analyse.py > ../g27.log 2>&1)
for f in gate27_tables.md gate27_summary.json; do cmp -s $OUT/r27/results/gate27/$f results/gate27/$f && ok P6-g27 "$f identical" || ok P6-g27 "$f DIFFERENT"; done
(shasum -a 256 -c results/gate25/HASHES.txt results/gate26/HASHES.txt results/gate24/HASHES.txt results/gate27/HASHES_DATA.txt 2>&1 | sed 's/^/[P6-hash] /') 
(cd $B/heads/gate27 && shasum -a 256 -c $R/results/gate27/HASHES_HEADS.txt 2>&1 | sed 's/^/[P6-heads] /')
# P7 gate 29 tables
mkdir -p $OUT/p7/results/gate29 $OUT/p7/results/gate23; cp results/gate29/{verdicts_s0.jsonl,verdicts_s1.jsonl,verdicts_s2.jsonl,baselines.json,novelty_hits_s0_v2.json,rerank_scores.npz} $OUT/p7/results/gate29/; cp results/gate23/sample.json $OUT/p7/results/gate23/
(cd $OUT/p7 && python3 -B $R/scripts/gate29/gate29_analyse.py > ../g29.log 2>&1)
diff $OUT/p7/results/gate29/gate29_tables.md results/gate29/gate29_tables.md | grep -c '^[<>]' | sed 's/^/[P7-g29] differing lines in tables: /'
cmp -s $OUT/p7/results/gate29/gate29_summary.json results/gate29/gate29_summary.json && ok P7-g29 "summary identical" || ok P7-g29 "summary differs (see hash-seed note)"
(cd $B/heads/decoderA && for s in 0 1 2; do shasum -a 256 -c HASH_s$s.txt 2>&1 | sed 's/^/[P7-dec] /'; done)
(cd $B/heads/lock_gate19 && for s in 0 1 2; do h=$(sed -n $((s+2))p $R/lock/LOCK_SHA256.txt | cut -d' ' -f1); echo "$h  heads_full_s${s}_e3.pt" | shasum -a 256 -c - 2>&1 | sed 's/^/[Lock-heads] /'; done)
echo done
