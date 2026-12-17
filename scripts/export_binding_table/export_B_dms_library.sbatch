#!/bin/bash
#SBATCH --job-name=codetlm_pq_B
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=02:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=288
#SBATCH --output=logs/%x_%j.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
set -uo pipefail
cd "$SLURM_SUBMIT_DIR/export_parquet"
python3 -u export_03_dms_library.py
echo "exit code: $?"
