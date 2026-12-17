#!/bin/bash
#SBATCH --job-name=l_s2
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=01:30:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=288
#SBATCH --output=/path/to/codetlm_root/logs/%x_%A_%a.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
set -euo pipefail
C=/path/to/codetlm_root; G=$C/gate31; R=${R:?}; P=$C/gate1/final/problems_gate1_all.jsonl
cd $G; S=$G/scan_r$R
python3 -u p8_assay.py $S/s1_ver $P $S/s1_assay
python3 -u p8_scan.py s2 $G/refs_r$R.jsonl $S/dms $S/s2 $S/s1/meta.jsonl $S/s1_assay/labels.jsonl 100
