#!/bin/bash
#SBATCH --job-name=codetlm_g1_normalise
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=debug
#SBATCH --time=01:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=288
#SBATCH --output=/path/to/codetlm_root/logs/%x_%j.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
set -euo pipefail
C=/path/to/codetlm_root
export PYTHONPATH=$C/pylibs:${PYTHONPATH:-}
mkdir -p $C/gate1; cd $C/gate1
python3 -u normalise.py $C/data/raw $C/gate1/norm 53
echo finished
