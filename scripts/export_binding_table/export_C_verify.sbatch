#!/bin/bash
#SBATCH --job-name=codetlm_pq_C
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=00:40:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=64
#SBATCH --output=logs/%x_%j.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
set -uo pipefail
cd "$SLURM_SUBMIT_DIR/export_parquet"
python3 -u export_05_verify.py
echo "exit code: $?"
