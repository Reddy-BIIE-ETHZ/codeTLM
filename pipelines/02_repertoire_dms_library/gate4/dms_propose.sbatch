#!/bin/bash
#SBATCH --job-name=codetlm_g4b_propose
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=06:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus-per-node=4
#SBATCH --cpus-per-task=64
#SBATCH --output=/path/to/codetlm_root/logs/%x_%A_%a.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
# Gate 4b, proposals of the full scan. Eight nodes, four GPUs each: thirty-two shards of the parents.
set -uo pipefail
C=/path/to/codetlm_root
export HF_HOME=$C/hf_cache HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONPATH=$C/pylibs:${PYTHONPATH:-}
cd $C/gate4; mkdir -p dms
for g in 0 1 2 3; do
  S=$(( SLURM_ARRAY_TASK_ID * 4 + g ))
  CUDA_VISIBLE_DEVICES=$g python3 -u dms_propose.py ${PARENTS:-$C/gate3/out/parents.jsonl} $C/gate2/queue/statements.jsonl ${OUTDIR:-dms}/dms_$(printf %02d $S).jsonl $S 32 > ${OUTDIR:-dms}/log_$S.txt 2>&1 &
done
wait
echo finished
