#!/bin/bash
#SBATCH --job-name=g_prepchk
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=01:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=64
#SBATCH --output=/path/to/codetlm_root/logs/%x_%A.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
# P8 grid 2: the decoder preparation with no variants must give the files of round 0 byte for byte; then a preparation with variants as a test of the new code
set -euo pipefail
C=/path/to/codetlm_root; G=$C/gate31; T=$G/smoke/prepcheck; rm -rf $T; mkdir -p $T
cd $G
EXTRA="" python3 -u p8_prep.py $T/r0check | tail -3
for f in prog_ids.npy prog_offsets.npy prog_meta.json val_clusters.json tokenizer.json; do
  a=$(sha256sum $G/r0/prep/$f | cut -c1-16); b=$(sha256sum $T/r0check/$f | cut -c1-16); echo "$f round0 $a new $b $([ $a = $b ] && echo SAME || echo DIFFERENT)"
done
EXTRA="" VAR_SRC=$C/gate11/variants_code:$C/gate11/variants VRATIO=0.5 python3 -u p8_prep.py $T/c0_r05 | tail -8
python3 - <<PY
import numpy as np, json
for n in ("r0check","c0_r05"):
    off=np.load("$T/%s/prog_offsets.npy"%n); m=json.load(open("$T/%s/prog_meta.json"%n)); print(n,"programs",len(off)-1,"tokens",int(off[-1]),"validation",sum(m["is_val"]))
PY
