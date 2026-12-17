#!/bin/bash
#SBATCH --job-name=codetlm_g4_analyse
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=03:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=288
#SBATCH --output=/path/to/codetlm_root/logs/%x_%j.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
set -euo pipefail
C=/path/to/codetlm_root
cd $C/gate4
python3 -u scan_analyse.py $C/gate3/out/parents.jsonl $C/gate4/variants $C/gate4/verdicts $C/gate1/final/problems_gate1_all.jsonl $C/gate4/out
echo finished
