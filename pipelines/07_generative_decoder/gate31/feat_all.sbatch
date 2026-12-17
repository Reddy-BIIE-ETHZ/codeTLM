#!/bin/bash
#SBATCH --job-name=codetlm_g31_feat
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=01:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus-per-node=4
#SBATCH --cpus-per-task=64
#SBATCH --output=/path/to/codetlm_root/logs/%x_%j.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
set -euo pipefail
C=/path/to/codetlm_root; G=$C/gate31
export HF_HOME=$C/hf_cache HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONPATH=$C/pylibs:${PYTHONPATH:-}
cd $G; python3 stmts_all.py $G/stmts_all
for g in 0 1 2 3; do CUDA_VISIBLE_DEVICES=$g python3 -u $C/gate29/gate29_featurize.py $G/stmts_all $G/feats_stmt $g > $C/logs/g31_featall_s${g}.log 2>&1 & done
wait
echo finished
