#!/bin/bash
#SBATCH --job-name=l_post
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=00:40:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=288
#SBATCH --output=/path/to/codetlm_root/logs/%x_%A_%a.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
set -euo pipefail
C=/path/to/codetlm_root; G=$C/gate31; R=${R:?}; P=$C/gate1/final/problems_gate1_all.jsonl
cd $G
python3 -u p8_assay.py $G/ver_r$R $P $G/assay_r$R
python3 -u p8_refs.py $G/queue_r$R $G/assay_r$R $G/refs_L_r$R.jsonl
if [ "${MERGE:-0}" = 1 ]; then cat $G/refs_L_r$R.jsonl $G/refs_D_r$R.jsonl > $G/refs_r$R.jsonl; fi
