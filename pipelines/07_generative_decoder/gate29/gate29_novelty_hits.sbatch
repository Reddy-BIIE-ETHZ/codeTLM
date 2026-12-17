#!/bin/bash
#SBATCH --job-name=codetlm_g29_nov
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=01:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=64
#SBATCH --mem=300G
#SBATCH --output=/path/to/codetlm_root/logs/%x_%j.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
set -euo pipefail
C=/path/to/codetlm_root; G=$C/gate29; export PYTHONHASHSEED=0
cd $G && python3 -u gate29_novelty_hits.py "$G/gen/verdicts_s0.jsonl" $G/gen/novelty_hits_s0.json
echo finished
