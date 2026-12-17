#!/bin/bash
#SBATCH --job-name=codetlm_g5_dry
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=debug
#SBATCH --time=00:40:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=288
#SBATCH --output=/path/to/codetlm_root/logs/%x_%j.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
set -euo pipefail
C=/path/to/codetlm_root
cd $C/gate5
for n in 0 7; do DRYRUN=1 python3 -u gate5_build_verify.py $C/gate3/out/parents.jsonl $C/gate4/dms $C/gate4/dms_verdicts $C/gate1/final/problems_gate1_all.jsonl $C/gate5/dry $n 280; done
