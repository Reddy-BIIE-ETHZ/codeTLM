#!/bin/bash
#SBATCH --job-name=l_s2ver
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=04:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=288
#SBATCH --output=/path/to/codetlm_root/logs/%x_%A_%a.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
set -euo pipefail
C=/path/to/codetlm_root; G=$C/gate31; R=${R:?}; P=$C/gate1/final/problems_gate1_all.jsonl
cd $C/gate2; python3 -u verify_gate2.py $G/scan_r$R/s2 $P $G/scan_r$R/s2_ver 16 ${SLURM_ARRAY_TASK_ID} 280
