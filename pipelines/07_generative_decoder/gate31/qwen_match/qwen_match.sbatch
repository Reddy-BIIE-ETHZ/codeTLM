#!/bin/bash
#SBATCH --job-name=qwen_match
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=12:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus-per-node=4
#SBATCH --cpus-per-task=64
#SBATCH --output=/path/to/codetlm_root/logs/%x_%A_%a.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
# P8 internal check: Qwen2.5-Coder-7B on E with the decoder's sampler; four workers, one per GPU, drawing tasks from the shared queue until 11 h 20 min have passed.
set -uo pipefail
C=/path/to/codetlm_root; ROOT=$C/gate31/qwen_match; B=$C/gate31/qwen_match_bin
export HF_HOME=$C/hf_cache HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONPATH=$C/pylibs:${PYTHONPATH:-}
cd $B; DEADLINE=$(( $(date +%s) + 40800 ))
for g in 0 1 2 3; do CUDA_VISIBLE_DEVICES=$g python3 -u qwen_worker.py $ROOT $DEADLINE > $ROOT/worker_${SLURM_JOB_ID}_$g.log 2>&1 & done
wait
echo finished
