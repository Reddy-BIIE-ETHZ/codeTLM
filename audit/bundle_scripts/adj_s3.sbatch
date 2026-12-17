#!/bin/bash
#SBATCH --job-name=codetlm_a1_adj_s3
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=01:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=288
#SBATCH --output=/path/to/codetlm_root/logs/%x_%j.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
# Adjudication of the stage 3 variants of gate 5 (arm A and arm D), same procedure and seed as the original adjudication, every pair recorded.
set -euo pipefail
C=/path/to/codetlm_root; A=$C/audit_A1; mkdir -p $A/adj_s3
export PYTHONPATH=$C/pylibs:${PYTHONPATH:-}
cd $A
ONLY_S3=1 python3 -u build_bundle_A1_adjud.py $C/gate3/out/parents.jsonl $C/gate4/dms $C/gate5/verdicts $C/gate1/final/problems_gate1_all.jsonl $A/adj_s3 3000 1500 500
