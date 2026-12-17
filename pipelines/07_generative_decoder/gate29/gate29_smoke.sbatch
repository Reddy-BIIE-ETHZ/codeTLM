#!/bin/bash
#SBATCH --job-name=codetlm_g29_smoke
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=00:40:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus-per-node=4
#SBATCH --cpus-per-task=64
#SBATCH --mem=300G
#SBATCH --output=/path/to/codetlm_root/logs/%x_%j.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
set -euo pipefail
C=/path/to/codetlm_root; G=$C/gate29
export HF_HOME=$C/hf_cache HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONPATH=$C/pylibs:${PYTHONPATH:-}
cd $G
SMOKE=1 CUDA_VISIBLE_DEVICES=0 python3 -u gate29_train.py $G/prep $G/feats $G/smoke 0
LIMIT=3 CUDA_VISIBLE_DEVICES=0 python3 -u gate29_generate.py $G/prep $G/feats $G/smoke/decoderA_s0.pt $G/smoke_gen 0 1 held 50 $G/sample_gate23.json
python3 -u gate29_verify.py "$G/smoke_gen/gen_*.jsonl" $G/smoke_gen/verdicts.jsonl 32
echo finished
