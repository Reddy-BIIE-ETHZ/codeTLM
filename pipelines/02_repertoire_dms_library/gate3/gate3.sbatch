#!/bin/bash
#SBATCH --job-name=codetlm_g3
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=05:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=288
#SBATCH --output=/path/to/codetlm_root/logs/%x_%j.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
set -euo pipefail
C=/path/to/codetlm_root
cd $C/gate3
python3 -u gate3.py $C/gate2/queue $C/gate2/verdicts $C/gate1/final/problems_gate1_all.jsonl $C/gate3/out
echo finished
