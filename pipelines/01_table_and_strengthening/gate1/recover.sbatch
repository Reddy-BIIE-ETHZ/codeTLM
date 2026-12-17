#!/bin/bash
#SBATCH --job-name=codetlm_g1_recover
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
C=/path/to/codetlm_root
export PYTHONPATH=$C/pylibs:${PYTHONPATH:-}
cd $C/gate1; mkdir -p recover
python3 -u recover.py norm final/problems_gate1.jsonl recover/raw.jsonl
python3 -u controls.py recover/raw.jsonl recover/controls.jsonl 280
python3 -u recover_apply.py recover/raw.jsonl recover/controls.jsonl recover/accepted.jsonl recover/recover_report.md
python3 -u strengthen.py recover/accepted.jsonl recover/controls.jsonl recover/strengthen.jsonl 280
python3 -u strengthen_report.py recover/accepted.jsonl recover/strengthen.jsonl recover
echo finished
