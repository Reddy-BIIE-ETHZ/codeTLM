#!/bin/bash
#SBATCH --job-name=codetlm_g12b_prep
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=01:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=288
#SBATCH --output=/path/to/codetlm_root/logs/%x_%j.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
set -euo pipefail
C=/path/to/codetlm_root; mkdir -p $C/gate12b; cd $C/gate12b
python3 -u gate12b_prep.py $C/gate6/out_v2/split_v2.json $C/gate2/verdicts $C/gate2/queue/out $C/gate7/verdicts $C/gate1/final/problems_gate1_all.jsonl $C/gate12b/cand
