#!/bin/bash
#SBATCH --job-name=codetlm_g34_addenda
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=03:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=288
#SBATCH --output=/path/to/codetlm_root/logs/%x_%j.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
set -euo pipefail
C=/path/to/codetlm_root
export PYTHONPATH=$C/pylibs:${PYTHONPATH:-}
cd $C/gate3; python3 -u clonotype_levels.py $C/gate2/queue $C/gate2/verdicts $C/gate3/levels
cd $C/gate4; python3 -u verifier_error_strata.py $C/gate3/out/parents.jsonl $C/gate4/variants $C/gate4/verdicts $C/gate1/final/problems_gate1_all.jsonl $C/gate4/strata 6000
echo finished
