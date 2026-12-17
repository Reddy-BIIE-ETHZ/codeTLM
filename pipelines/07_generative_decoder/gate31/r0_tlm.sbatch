#!/bin/bash
#SBATCH --job-name=codetlm_g31_r0t
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=03:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus-per-node=4
#SBATCH --cpus-per-task=64
#SBATCH --mem=450G
#SBATCH --output=/path/to/codetlm_root/logs/%x_%j.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
set -euo pipefail
C=/path/to/codetlm_root; G=$C/gate31; R=${ROUND:-r0}
export HF_HOME=$C/hf_cache HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONPATH=$C/pylibs:${PYTHONPATH:-}
export SPLIT=$C/gate30/split_v3.json POOL_N=256 EP=10 EVAL_EPOCHS=3 SAVE_HEADS=1
cd $G
for s in 0 1 2; do CUDA_VISIBLE_DEVICES=$s python3 -u p8_arms.py $G/$R/tlm_s$s full $s > $C/logs/g31_${R}_tlm_s$s.log 2>&1 & done
wait
echo finished
