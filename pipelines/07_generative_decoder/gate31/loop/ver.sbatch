#!/bin/bash
#SBATCH --job-name=l_ver
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=03:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=288
#SBATCH --output=/path/to/codetlm_root/logs/%x_%A_%a.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
set -euo pipefail
C=/path/to/codetlm_root; G=$C/gate31; R=${R:?}; P=$C/gate1/final/problems_gate1_all.jsonl
nd=$(ls $G/queue_r$R/done | wc -l); nt=$(wc -l < $G/queue_r$R/tasks.jsonl); [ "$nd" = "$nt" ] || { echo "generation incomplete: $nd of $nt tasks"; exit 1; }
cd $C/gate2; python3 -u verify_gate2.py $G/queue_r$R $P $G/ver_r$R 8 ${SLURM_ARRAY_TASK_ID} 280
