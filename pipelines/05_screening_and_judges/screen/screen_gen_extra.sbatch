#!/bin/bash
#SBATCH --job-name=codetlm_screen_extra
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=debug
#SBATCH --time=01:30:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus-per-node=4
#SBATCH --cpus-per-task=64
#SBATCH --output=/path/to/codetlm_root/logs/%x_%j.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
# Two candidate lineages whose generation stopped in the main screen job: Mistral's tokenizer needed sentencepiece (0.2.0, installed in pylibs), and the chain ended with it.
set -uo pipefail
C=/path/to/codetlm_root
export HF_HOME=$C/hf_cache HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONPATH=$C/pylibs:${PYTHONPATH:-}
cd $C/screen; mkdir -p out
one() { python3 -u gen_screen.py --lineage "$1" --model "$2" --kind "$3" --problems $C/calibration/problems.jsonl --k 8 --problems-per-batch "$4" --out out/samples_$1.jsonl --summary out/summary_$1.json > out/gen_$1.log 2>&1; }
CUDA_VISIBLE_DEVICES=0 one mistral7b mistralai/Mistral-7B-Instruct-v0.3 chat 8 &
CUDA_VISIBLE_DEVICES=1 one yicoder9b 01-ai/Yi-Coder-9B-Chat chat 4 &
wait
echo finished
