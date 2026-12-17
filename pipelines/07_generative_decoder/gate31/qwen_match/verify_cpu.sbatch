#!/bin/bash
#SBATCH --job-name=p8_verify
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=03:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=64
#SBATCH --output=/path/to/codetlm_root/logs/%x_%j.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
# P8 internal check: staged verification (gate 29 rule) of a generation directory. Usage: sbatch verify_cpu.sbatch DIR GLOB OUT   (DIR under gate31, GLOB of the generation files in it, OUT the verdict file)
set -uo pipefail
C=/path/to/codetlm_root; cd $C/gate29
python3 -u gate29_verify.py "$1/$2" "$1/$3" 56
echo finished
