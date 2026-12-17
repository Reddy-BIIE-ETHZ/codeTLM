#!/bin/bash
#SBATCH --job-name=codetlm_calib_e
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=debug
#SBATCH --time=00:25:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=288
#SBATCH --output=/path/to/codetlm_root/logs/%x_%j.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
# Calibration, job E: agreement at low concurrency, positive control and throughput of: the fork-based verifier, agreement with the subprocess verifier and scaling.
set -euo pipefail
C=/path/to/codetlm_root
cd $C/calibration; mkdir -p out
python3 -u verify_fast_bench2.py --problems problems.jsonl --samples out/samples_qwen7b.jsonl out/samples_deepseek67b.jsonl out/samples_granite8b.jsonl out/samples_qwen15b.jsonl --out out/verify_fast2.json
echo finished
