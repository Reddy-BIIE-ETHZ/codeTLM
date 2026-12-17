#!/bin/bash
#SBATCH --job-name=l_tlm
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=04:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus-per-node=4
#SBATCH --cpus-per-task=64
#SBATCH --mem=450G
#SBATCH --output=/path/to/codetlm_root/logs/%x_%A_%a.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
set -euo pipefail
C=/path/to/codetlm_root; G=$C/gate31; R=${R:?}; ARM=${ARM:?}
export HF_HOME=$C/hf_cache HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONPATH=$C/pylibs:${PYTHONPATH:-}
source $G/loop/lists.sh
export SPLIT=$C/gate30/split_v3.json POOL_N=256 EP=10 EVAL_EPOCHS=3 SAVE_HEADS=1 EXTRA_PROGS=$XP EXTRA_VARIANTS=$XV
cd $G
for s in 0 1 2; do CUDA_VISIBLE_DEVICES=$s python3 -u p8_arms.py $G/r${R}_tlm_${ARM}/s$s full $s > $C/logs/g31_r${R}_tlm_${ARM}_s$s.log 2>&1 & done
wait
echo finished
