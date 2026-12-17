#!/bin/bash
#SBATCH --job-name=codetlm_g9c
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
# Gate 9c (decision 20 of P2_PACKAGE.md): gate 9b again, rounds 1 and 2 side by side on two GPUs, with the programs withheld by gate 10 left out of the inner training masks (EXCL_HELDPROG=1).
set -euo pipefail
C=/path/to/codetlm_root
export PYTHONPATH=$C/pylibs:${PYTHONPATH:-} EXCL_HELDPROG=1
mkdir -p $C/gate9/retest3 $C/gate9/retest3b; cd $C/gate9
CUDA_VISIBLE_DEVICES=0 LAYERS2=14,18,22 LRS=5e-4,1e-4 SEEDS=0,1 DEFAULT=14,5e-4 python3 -u gate9_heads.py retest2 x $C/gate9/retest3 10 > $C/gate9/retest3/log.txt 2>&1 &
CUDA_VISIBLE_DEVICES=1 LAYERS2=18 LRS=5e-4,1e-3,2e-3 SEEDS=0,1 DEFAULT=18,5e-4 python3 -u gate9_heads.py retest2 x $C/gate9/retest3b 10 > $C/gate9/retest3b/log.txt 2>&1 &
wait
