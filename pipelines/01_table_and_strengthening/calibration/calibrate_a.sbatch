#!/bin/bash
#SBATCH --job-name=codetlm_calib_a
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=debug
#SBATCH --time=01:25:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus-per-node=4
#SBATCH --cpus-per-task=64
#SBATCH --output=/path/to/codetlm_root/logs/%x_%j.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
# Calibration, job A: four lineages on four GPUs (one each), then the verification benchmark on 48 cores.
set -euo pipefail
C=/path/to/codetlm_root
export HF_HOME=$C/hf_cache HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONPATH=$C/pylibs:${PYTHONPATH:-}
cd $C/calibration; mkdir -p out
run() { CUDA_VISIBLE_DEVICES=$1 python3 -u gen_bench.py --model "$2" --kind "$3" --problems problems.jsonl --batches 32,64,128 --seconds-per-batch 480 --out out/gen_$4.json --samples out/samples_$4.jsonl > out/gen_$4.log 2>&1 & }
run 0 Qwen/Qwen2.5-Coder-1.5B base qwen15b
run 1 Qwen/Qwen2.5-Coder-7B base qwen7b
run 2 deepseek-ai/deepseek-coder-6.7b-instruct chat deepseek67b
run 3 ibm-granite/granite-8b-code-instruct-4k chat granite8b
wait
python3 -u verify_bench.py --problems problems.jsonl --samples out/samples_qwen15b.jsonl out/samples_qwen7b.jsonl out/samples_deepseek67b.jsonl out/samples_granite8b.jsonl --workers 48 --repeat 3 --out out/verify.json > out/verify.log 2>&1
echo finished
