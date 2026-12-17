#!/bin/bash
#SBATCH --job-name=codetlm_g24
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=01:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=64
#SBATCH --output=/path/to/codetlm_root/logs/%x_%j.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
set -euo pipefail
C=/path/to/codetlm_root
mkdir -p $C/gate24; cd $C/gate24
python3 -u gate24_inventory.py g7 $C/gate24/inventory_g7.json
python3 -u gate24_inventory.py dms $C/gate24/inventory_dms.json
echo finished
