#!/bin/bash
#SBATCH --job-name=l_gen
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=12:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus-per-node=4
#SBATCH --cpus-per-task=64
#SBATCH --mem=450G
#SBATCH --output=/path/to/codetlm_root/logs/%x_%A_%a.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
set -euo pipefail
C=/path/to/codetlm_root; G=$C/gate31; R=${R:?}; P=$C/gate1/final/problems_gate1_all.jsonl
export HF_HOME=$C/hf_cache HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONPATH=$C/pylibs:${PYTHONPATH:-}
export DRAW_OFFSET=$((100 * R)); ROOT=$G/queue_r$R
cd $G; DEADLINE=$(( $(date +%s) + 40800 ))
for g in 0 1 2 3; do CUDA_VISIBLE_DEVICES=$g python3 -u p8_gen_worker.py $ROOT $DEADLINE > $ROOT/worker_${SLURM_ARRAY_JOB_ID:-0}_${SLURM_ARRAY_TASK_ID:-0}_$g.log 2>&1 & done
wait
