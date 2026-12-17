#!/bin/bash
#SBATCH --job-name=codetlm_g30_cal
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=00:30:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=64
#SBATCH --output=/path/to/codetlm_root/logs/%x_%j.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
set -euo pipefail
C=/path/to/codetlm_root; G=$C/gate30/calib
cd $C/gate29
for m in claude-haiku-5-5 claude-sonnet-5-5 claude-opus-5-5 claude-fable-5-2; do python3 -u gate29_verify.py "$G/gen_$m.jsonl" $G/verdicts_$m.jsonl 32 > $G/verify_$m.log 2>&1; done
echo finished
