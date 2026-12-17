#!/bin/bash
#SBATCH --job-name=codetlm_g29_gen
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=04:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus-per-node=4
#SBATCH --cpus-per-task=64
#SBATCH --mem=400G
#SBATCH --output=/path/to/codetlm_root/logs/%x_%j.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
set -euo pipefail
C=/path/to/codetlm_root; G=$C/gate29; SEED=${SEED:-0}; POPS=${POPS:-held,id,ctrl}; TAG=${TAG:-gen}
export HF_HOME=$C/hf_cache HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONPATH=$C/pylibs:${PYTHONPATH:-}
cd $G
for g in 0 1 2 3; do CUDA_VISIBLE_DEVICES=$g python3 -u gate29_generate.py $G/prep $G/feats $G/heads/decoderA_s$SEED.pt $G/$TAG $g 4 $POPS 1000 $G/sample_gate23.json > $C/logs/g29_gen_${TAG}_s${g}.log 2>&1 & done
wait
echo finished
