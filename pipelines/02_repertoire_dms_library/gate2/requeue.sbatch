#!/bin/bash
#SBATCH --job-name=codetlm_g2_requeue
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=00:15:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --output=/path/to/codetlm_root/logs/%x_%j.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
set -uo pipefail
cd /path/to/codetlm_root/gate2
python3 requeue.py queue
