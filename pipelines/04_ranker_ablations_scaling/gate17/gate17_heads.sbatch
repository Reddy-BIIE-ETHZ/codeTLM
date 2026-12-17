#!/bin/bash
#SBATCH --job-name=codetlm_g17h
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=03:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus-per-node=4
#SBATCH --cpus-per-task=64
#SBATCH --output=/path/to/codetlm_root/logs/%x_%j.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
# Gate 17, heads: the cells of cells_gate17.json on the features of one encoder, four workers on four GPUs. Environment: TAG (15 or 32), HIDDEN, LAYER, FEATP, FEATQ.
set -euo pipefail
C=/path/to/codetlm_root
export PYTHONPATH=$C/pylibs:${PYTHONPATH:-} NOVAR=1 NORETR=1 SPEC=$C/gate12b STORED_LAYERS=$LAYER
cd $C/gate17; OUT=$C/gate17/heads_$TAG; mkdir -p $OUT
for g in 0 1 2 3; do CUDA_VISIBLE_DEVICES=$g python3 -u gate17_heads.py $OUT $C/gate17/cells_gate17.json $g 4 > $OUT/log_w$g.txt 2>&1 & done
wait
