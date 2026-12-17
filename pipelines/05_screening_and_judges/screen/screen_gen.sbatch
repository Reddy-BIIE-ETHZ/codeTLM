#!/bin/bash
#SBATCH --job-name=codetlm_screen
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=08:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus-per-node=4
#SBATCH --cpus-per-task=64
#SBATCH --output=/path/to/codetlm_root/logs/%x_%j.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
# Lineage screen: 8 samples per problem for nine lineages (five existing, four candidates) on one node, four chains of lineages, one GPU each.
set -euo pipefail
C=/path/to/codetlm_root
export HF_HOME=$C/hf_cache HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONPATH=$C/pylibs:${PYTHONPATH:-}
cd $C/screen; mkdir -p out
one() { python3 -u gen_screen.py --lineage "$1" --model "$2" --kind "$3" --problems $C/calibration/problems.jsonl --k 8 --problems-per-batch "$4" --out out/samples_$1.jsonl --summary out/summary_$1.json > out/gen_$1.log 2>&1; }
chain0() { one qwen32b Qwen/Qwen2.5-Coder-32B base 2; }
chain1() { one qwen7b Qwen/Qwen2.5-Coder-7B base 8; one qwen15b Qwen/Qwen2.5-Coder-1.5B base 16; one deepseek67b deepseek-ai/deepseek-coder-6.7b-instruct chat 4; }
chain2() { one starcoder2_7b bigcode/starcoder2-7b base 8; one mistral7b mistralai/Mistral-7B-Instruct-v0.3 chat 8; one yicoder9b 01-ai/Yi-Coder-9B-Chat chat 4; }
chain3() { one phi4 microsoft/phi-4 chat 4; one granite8b ibm-granite/granite-8b-code-instruct-4k chat 4; }
for g in 0 1 2 3; do CUDA_VISIBLE_DEVICES=$g chain$g & done
wait
echo finished
