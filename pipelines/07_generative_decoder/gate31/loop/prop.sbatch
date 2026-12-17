#!/bin/bash
#SBATCH --job-name=l_prop
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=03:00:00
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
cd $C/gate4; mkdir -p $G/scan_r$R/dms
for g in 0 1 2 3; do
  S=$(( SLURM_ARRAY_TASK_ID * 4 + g ))
  CUDA_VISIBLE_DEVICES=$g python3 -u dms_propose.py $G/refs_r$R.jsonl $G/queue_r$R/statements.jsonl $G/scan_r$R/dms/dms_$(printf %02d $S).jsonl $S 32 > $G/scan_r$R/dms/log_$S.txt 2>&1 &
done
wait
