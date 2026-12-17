#!/bin/bash
#SBATCH --job-name=codetlm_calib_b
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=debug
#SBATCH --time=01:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus-per-node=1
#SBATCH --cpus-per-task=16
#SBATCH --output=/path/to/codetlm_root/logs/%x_%j.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
# Calibration, job B: the 32B lineage on one GPU.
set -euo pipefail
C=/path/to/codetlm_root
export HF_HOME=$C/hf_cache HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONPATH=$C/pylibs:${PYTHONPATH:-}
cd $C/calibration; mkdir -p out
python3 -u gen_bench.py --model Qwen/Qwen2.5-Coder-32B --kind base --problems problems.jsonl --batches 16,32,64 --seconds-per-batch 400 --out out/gen_qwen32b.json --samples out/samples_qwen32b.jsonl > out/gen_qwen32b.log 2>&1
echo finished
