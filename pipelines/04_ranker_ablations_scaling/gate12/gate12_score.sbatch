#!/bin/bash
#SBATCH --job-name=codetlm_g12
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=02:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus-per-node=4
#SBATCH --cpus-per-task=64
#SBATCH --output=/path/to/codetlm_root/logs/%x_%A_%a.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
# One array task = one node = four GPU processes; shard = 4 x array index + GPU. Environment: NSHARDS (default 16), LIMIT (optional, smoke test).
set -euo pipefail
C=/path/to/codetlm_root
export HF_HOME=$C/hf_cache HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONPATH=$C/pylibs:${PYTHONPATH:-}
NSHARDS=${NSHARDS:-16}; OUTD=${OUTD:-$C/gate12/scores}
cd $C/gate12
for g in 0 1 2 3; do
  S=$(( ${SLURM_ARRAY_TASK_ID:-0} * 4 + g ))
  CUDA_VISIBLE_DEVICES=$g python3 -u gate12_score.py $C/gate12/cand $OUTD $S $NSHARDS ${LIMIT:-} > $C/logs/g12_s${S}.log 2>&1 &
done
wait
