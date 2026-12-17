#!/bin/bash
#SBATCH --job-name=codetlm_a5_build
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=03:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=64
#SBATCH --output=/path/to/codetlm_root/audit_A5_parts/logs_build/%x_%j.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
set -uo pipefail
export PYTHONUTF8=1
C=/path/to/codetlm_root; A=$C/audit_A5_parts
cd $A
python3 --version
python3 -u $A/build/a5_build.py
echo finished
