#!/bin/bash
#SBATCH --job-name=codetlm_g11_var
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=02:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=288
#SBATCH --output=/path/to/codetlm_root/logs/%x_%j.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
set -euo pipefail
C=/path/to/codetlm_root; mkdir -p $C/gate11
cd $C/gate11
python3 -u gate11_variants.py $C/gate3/out/parents.jsonl $C/gate4/dms $C/gate4/dms_verdicts $C/gate5/verdicts $C/gate6/out_v2/split_v2.json $C/gate11/variants ${LIB_CAP:-30} ${SCAN_CAP:-10}
