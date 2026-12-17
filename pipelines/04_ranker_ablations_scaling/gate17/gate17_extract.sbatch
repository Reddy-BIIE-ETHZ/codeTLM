#!/bin/bash
#SBATCH --job-name=codetlm_g17x
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=03:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus-per-node=4
#SBATCH --cpus-per-task=64
#SBATCH --output=/path/to/codetlm_root/logs/%x_%A_%a.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
# One array task = one node = four GPU processes; shard = 4 x array index + GPU. Environment: MODEL, LAYER, TAG, KIND (programs|problems), INPUT, OUT, NSHARDS (4 x the number of array tasks), KEYS (programs), TOKBUDGET, LIMIT.
set -euo pipefail
C=/path/to/codetlm_root
export HF_HOME=$C/hf_cache HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONPATH=$C/pylibs:${PYTHONPATH:-}
cd $C/gate17
for g in 0 1 2 3; do
  S=$(( ${SLURM_ARRAY_TASK_ID:-0} * 4 + g ))
  CUDA_VISIBLE_DEVICES=$g python3 -u gate17_extract.py $KIND $INPUT $OUT $S $NSHARDS ${LIMIT:-} > $C/logs/g17_${TAG}_${KIND}_s${S}.log 2>&1 &
done
wait
