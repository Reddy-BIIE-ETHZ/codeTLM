#!/bin/bash
#SBATCH --job-name=s_tlm
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=03:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus-per-node=4
#SBATCH --cpus-per-task=64
#SBATCH --mem=450G
#SBATCH --output=/path/to/codetlm_root/logs/%x_%A_%a.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
# P8 staged negatives, TLM, data of round 0: array 0-4 = mixed, st1, st3, st5, inb
set -euo pipefail
C=/path/to/codetlm_root; G=$C/gate31
NAMES=(mixed st1 st3 st5 inb); HF=(1 2 4 6 999); I=${SLURM_ARRAY_TASK_ID}; NAME=${NAMES[$I]}
export HF_HOME=$C/hf_cache HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONPATH=$C/pylibs:${PYTHONPATH:-}
export SPLIT=$C/gate30/split_v3.json POOL_N=256 EP=10 EVAL_EPOCHS=1,2,3,5,10 EXTRA_PROGS="" EXTRA_VARIANTS="" HARD_FROM=${HF[$I]}
cd $G
for s in 0 1 2; do CUDA_VISIBLE_DEVICES=$s python3 -u p8_arms.py $G/rstage0_tlm_${NAME}/s$s full $s > $C/logs/g31_stage0_tlm_${NAME}_s$s.log 2>&1 & done
wait
echo finished $NAME
