#!/bin/bash
#SBATCH --job-name=l_dhgen
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=04:00:00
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
cd $G; mkdir -p $G/dechits_r$R/gen
if [ "$R" = 1 ]; then PT=$G/r0/dec/decoderA_s0.pt; PREP=$G/r0/prep; else PT=$G/r$((R-1))_dec_LDS/dec/decoderA_s0.pt; PREP=$G/r$((R-1))_dec_LDS/prep; fi
for g in 0 1 2 3; do
  S=$(( SLURM_ARRAY_TASK_ID * 4 + g ))
  CUDA_VISIBLE_DEVICES=$g python3 -u p8_generate.py $PREP $G/feats_stmt $PT $G/dechits_r$R/gen $S 16 $G/queue_r$R/uids.json ${KDH:-200} train > $C/logs/g31_dhgen_r${R}_$S.log 2>&1 &
done
wait
