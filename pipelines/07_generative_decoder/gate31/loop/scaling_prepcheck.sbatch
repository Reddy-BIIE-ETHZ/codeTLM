#!/bin/bash
#SBATCH --job-name=sc_prepchk
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=01:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=64
#SBATCH --output=/path/to/codetlm_root/logs/%x_%A.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
# P8 scaling, part B: the preparation at the fraction 1 with the tokenizer of round 0 must give the files of round 0 byte for byte; then the preparation at the fraction 1/16, 1/4 and 1/2 (counts only)
set -euo pipefail
C=/path/to/codetlm_root; G=$C/gate31; T=$G/smoke/scaleprep; rm -rf $T; mkdir -p $T; cd $G
export EXTRA="" VAR_SRC="" VRATIO=0 TOKENIZER_FROM=$G/r0/prep/tokenizer.json
SCALE_FRAC=1 python3 -u p8_prep.py $T/f1 | tail -2
for f in prog_ids.npy prog_offsets.npy prog_meta.json val_clusters.json tokenizer.json; do a=$(sha256sum $G/r0/prep/$f | cut -c1-16); b=$(sha256sum $T/f1/$f | cut -c1-16); echo "$f round0 $a new $b $([ $a = $b ] && echo SAME || echo DIFFERENT)"; done
for F in 0.0625 0.25 0.5; do echo "fraction $F"; SCALE_FRAC=$F python3 -u p8_prep.py $T/f$F | grep -E "scale fraction|programs of at most"; done
