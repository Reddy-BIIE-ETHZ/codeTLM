#!/bin/bash
#SBATCH --job-name=codetlm_calib_c
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=debug
#SBATCH --time=00:30:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=288
#SBATCH --output=/path/to/codetlm_root/logs/%x_%j.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
# Calibration, job C: verification scaling with the number of workers.
set -euo pipefail
C=/path/to/codetlm_root
cd $C/calibration; mkdir -p out
echo "TMPDIR=${TMPDIR:-unset}"; df -h /tmp | tail -1; lscpu | grep -E "Model name|Thread|Core|Socket|NUMA node\(s\)" | head -6
python3 -u verify_scaling.py --problems problems.jsonl --programs 400 --out out/verify_scaling.json
echo finished
