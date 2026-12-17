#!/bin/bash
#SBATCH --job-name=codetlm_g13
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=04:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus-per-node=4
#SBATCH --cpus-per-task=64
#SBATCH --output=/path/to/codetlm_root/logs/%x_%j.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
# One process per GPU. ARMGROUPS: groups of arms separated by ':' (group g runs on GPU g); SEEDS; OUTSUB; other settings (SMOKE, NOVAR, EP, EVAL_EPOCHS) are passed through the environment.
set -euo pipefail
C=/path/to/codetlm_root
export PYTHONPATH=$C/pylibs:${PYTHONPATH:-}
OUT=$C/gate13/${OUTSUB:-out}; mkdir -p $OUT; cd $C/gate13
IFS=':' read -ra GRP <<< "$ARMGROUPS"
for g in "${!GRP[@]}"; do
  CUDA_VISIBLE_DEVICES=$g python3 -u gate13_arms.py $OUT/p$g "${GRP[$g]}" ${SEEDS:-0,1,2} > $OUT/log_p$g.txt 2>&1 &
done
wait
