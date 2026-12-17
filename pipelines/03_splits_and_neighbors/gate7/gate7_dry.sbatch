#!/bin/bash
#SBATCH --job-name=codetlm_g7_dry
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=debug
#SBATCH --time=00:30:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=288
#SBATCH --output=/path/to/codetlm_root/logs/%x_%j.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
set -euo pipefail
C=/path/to/codetlm_root
export PYTHONPATH=$C/pylibs:${PYTHONPATH:-}
cd $C/gate7
DRYRUN=1 python3 -u gate7_run.py $C/gate3/out/parents.jsonl $C/gate1/final/problems_gate1_all.jsonl $C/gate6/out $C/gate7/dry 32 0 280
