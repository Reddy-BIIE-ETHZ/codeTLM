#!/bin/bash
#SBATCH --job-name=l_scanfeat
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=02:00:00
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
export LAYERS=18; cd $C/gate8; S=$G/scan_r$R
for X in L D; do
  for g in 0 1 2 3; do CUDA_VISIBLE_DEVICES=$g python3 -u gate8_extract.py programs $S/capped$X/out $S/feats$X $g 4 > $C/logs/g31_scanfeat_r${R}${X}_$g.log 2>&1 & done
  wait
done
