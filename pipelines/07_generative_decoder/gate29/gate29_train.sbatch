#!/bin/bash
#SBATCH --job-name=codetlm_g29_train
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=02:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus-per-node=4
#SBATCH --cpus-per-task=64
#SBATCH --mem=400G
#SBATCH --output=/path/to/codetlm_root/logs/%x_%j.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
set -euo pipefail
C=/path/to/codetlm_root; G=$C/gate29
export HF_HOME=$C/hf_cache HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONPATH=$C/pylibs:${PYTHONPATH:-}
cd $G
for s in 0 1 2; do CUDA_VISIBLE_DEVICES=$s python3 -u gate29_train.py $G/prep $G/feats $G/heads $s > $C/logs/g29_train_s${s}.log 2>&1 & done
wait
cat $G/heads/HASH_s*.txt > $G/HASHES_DECODER_A.txt; cat $G/HASHES_DECODER_A.txt
echo finished
