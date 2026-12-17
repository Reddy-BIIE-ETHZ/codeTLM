#!/bin/bash
#SBATCH --job-name=codetlm_g16
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=04:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus-per-node=4
#SBATCH --cpus-per-task=64
#SBATCH --output=/path/to/codetlm_root/logs/%x_%j.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
# Gate 16 of P4: a smoke run on one GPU (two cells, one seed, a few steps), then the grids on four GPUs (one worker per GPU, 36 cells, three seeds, both modes for the grid cells).
set -euo pipefail
C=/path/to/codetlm_root
export PYTHONPATH=$C/pylibs:${PYTHONPATH:-} NOVAR=1 NORETR=1 SPEC=$C/gate12b
cd $C/gate16; mkdir -p smoke main
SMOKE=1 CELLS_ONLY=A250_K4,endpoint SEEDS_ENV=0 TOTAL_STEPS=20 EVAL_AT=5 CUDA_VISIBLE_DEVICES=0 python3 -u gate16_scaling.py $C/gate16/smoke $C/gate16/cells.json 0 1 > smoke/log.txt 2>&1 || { tail -40 smoke/log.txt; exit 1; }
grep -E "DONE|finished" smoke/log.txt
for g in 0 1 2 3; do CUDA_VISIBLE_DEVICES=$g python3 -u gate16_scaling.py $C/gate16/main $C/gate16/cells.json $g 4 > main/log_w$g.txt 2>&1 & done
wait
