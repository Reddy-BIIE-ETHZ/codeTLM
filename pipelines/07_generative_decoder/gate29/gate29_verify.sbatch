#!/bin/bash
#SBATCH --job-name=codetlm_g29_ver
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=04:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=288
#SBATCH --output=/path/to/codetlm_root/logs/%x_%j.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
set -euo pipefail
C=/path/to/codetlm_root; G=$C/gate29; TAG=${TAG:-gen}; SEED=${SEED:-0}
cd $G
python3 -u gate29_verify.py "$G/$TAG/gen_decoderA_s${SEED}_*.jsonl" $G/$TAG/verdicts_s${SEED}.jsonl 280
echo finished
