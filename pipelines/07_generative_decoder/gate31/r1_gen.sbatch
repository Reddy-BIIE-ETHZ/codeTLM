#!/bin/bash
#SBATCH --job-name=codetlm_g31_gen
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=12:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus-per-node=4
#SBATCH --cpus-per-task=64
#SBATCH --output=/path/to/codetlm_root/logs/%x_%A_%a.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
# P8 gate 31, stage 1 round 1: open lineages, new draws. One node, four workers, tasks from the shared queue.
set -uo pipefail
C=/path/to/codetlm_root; G=$C/gate31; ROOT=${ROOT:-$G/queue_r1}
export HF_HOME=$C/hf_cache HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONPATH=$C/pylibs:${PYTHONPATH:-} DRAW_OFFSET=${DRAW_OFFSET:-100}
cd $G
DEADLINE=$(( $(date +%s) + 40800 ))
for g in 0 1 2 3; do CUDA_VISIBLE_DEVICES=$g python3 -u p8_gen_worker.py $ROOT $DEADLINE > $ROOT/worker_${SLURM_ARRAY_JOB_ID:-0}_${SLURM_ARRAY_TASK_ID:-0}_$g.log 2>&1 & done
wait
echo finished
