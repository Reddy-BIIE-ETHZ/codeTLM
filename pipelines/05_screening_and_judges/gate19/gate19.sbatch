#!/bin/bash
#SBATCH --job-name=codetlm_g19
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=02:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus-per-node=4
#SBATCH --cpus-per-task=64
#SBATCH --output=/path/to/codetlm_root/logs/%x_%j.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
set -euo pipefail
C=/path/to/codetlm_root; G=$C/gate19
export HF_HOME=$C/hf_cache HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONPATH=$C/pylibs:${PYTHONPATH:-}
cd $G
# 1. features of the shuffled decoys (layer 18, mean pooling, the 7B encoder cut after layer 18 as in gate 17)
MODEL=Qwen/Qwen2.5-Coder-7B LAYER=18 TRUNC=1 CUDA_VISIBLE_DEVICES=0 python3 -u $C/gate17/gate17_extract.py programs $G/shuffled $G/feats_shuf 0 1 > $C/logs/g19_shuf.log 2>&1
# 2. the one-body reference for the programs gate 12 did not score, the decoys and the shuffled decoys (four processes, one per GPU)
for g in 0 1 2 3; do
  CUDA_VISIBLE_DEVICES=$g python3 -u $C/gate12/gate12_score.py $G/cand $G/onebody $g 4 > $C/logs/g19_ob_s${g}.log 2>&1 &
done
wait
# 3. the TLM scores with the three heads of the Lock
CUDA_VISIBLE_DEVICES=0 python3 -u $G/gate19_score_tlm.py $G $G/lock_heads $G/scores_tlm.npz
echo finished
