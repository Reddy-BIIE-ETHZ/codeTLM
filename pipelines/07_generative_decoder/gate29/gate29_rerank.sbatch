#!/bin/bash
#SBATCH --job-name=codetlm_g29_rr
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=02:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus-per-node=4
#SBATCH --cpus-per-task=64
#SBATCH --mem=300G
#SBATCH --output=/path/to/codetlm_root/logs/%x_%j.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
set -euo pipefail
C=/path/to/codetlm_root; G=$C/gate29; R=$G/rerank
export HF_HOME=$C/hf_cache HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONPATH=$C/pylibs:${PYTHONPATH:-}
cd $G
python3 -u gate29_rerank_prep.py "$G/gen/gen_decoderA_s0_*.jsonl" $G/sample_gate23.json $R
for g in 0 1 2 3; do LAYERS=18 CUDA_VISIBLE_DEVICES=$g python3 -u $C/gate8/gate8_extract.py programs $R/records $R/feats $g 4 > $C/logs/g29_rr_s${g}.log 2>&1 & done
wait
CUDA_VISIBLE_DEVICES=0 python3 -u gate29_rerank_score.py $R/feats $R/sample_to_unique.json $C/gate19/lock_heads $R/rerank_scores.npz
echo finished
