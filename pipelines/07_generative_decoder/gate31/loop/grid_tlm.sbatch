#!/bin/bash
#SBATCH --job-name=g_tlm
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
# P8 titration of the variants, TLM: array 0-12 on the data of round 0, 13-25 on the data of round 0 plus round 1 (arm LDS: lineage draws, decoder hits, S1 and S2 variants around both)
set -euo pipefail
C=/path/to/codetlm_root; G=$C/gate31; NA=13
IDX=${SLURM_ARRAY_TASK_ID}; D=$(( IDX / NA )); A=$(( IDX % NA ))
read NAME MVAR NVAR VK VR <<< "$(sed -n "$((A+1))p" $G/loop/grid_tlm_arms.txt)"
[ "$VK" = "-" ] && VK=""
export HF_HOME=$C/hf_cache HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONPATH=$C/pylibs:${PYTHONPATH:-}
XP=""; XV=""
if [ $D -eq 1 ]; then R=1; ARM=LDS; source $G/loop/lists.sh; fi
export SPLIT=$C/gate30/split_v3.json POOL_N=256 EP=10 EVAL_EPOCHS=3,10 EXTRA_PROGS=$XP EXTRA_VARIANTS=$XV MVAR=$MVAR NVAR=$NVAR VKIND=$VK VRATIO=$VR
cd $G
for s in 0 1 2; do CUDA_VISIBLE_DEVICES=$s python3 -u p8_arms.py $G/rgrid${D}_tlm_${NAME}/s$s full $s > $C/logs/g31_grid${D}_tlm_${NAME}_s$s.log 2>&1 & done
wait
echo finished $NAME data $D
