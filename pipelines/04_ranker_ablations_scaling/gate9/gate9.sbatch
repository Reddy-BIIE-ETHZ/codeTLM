#!/bin/bash
#SBATCH --job-name=codetlm_g9
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=03:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus-per-node=4
#SBATCH --cpus-per-task=64
#SBATCH --output=/path/to/codetlm_root/logs/%x_%j.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
# MODE=retest, retest2 (gate 9b: environment LAYERS2, LRS, SEEDS, DEFAULT, EPOCHS, OUTSUB) or final (PRIMARY_EPOCH, SENS_EPOCHS, OUTSUB); for final: LAYER POOL EPOCHS as environment variables.
set -euo pipefail
C=/path/to/codetlm_root
export PYTHONPATH=$C/pylibs:${PYTHONPATH:-}
mkdir -p $C/gate9; cd $C/gate9
if [ "${MODE}" = "retest" ]; then python3 -u gate9_heads.py retest x $C/gate9/retest ${EPOCHS:-40}
elif [ "${MODE}" = "retest2" ]; then python3 -u gate9_heads.py retest2 x $C/gate9/${OUTSUB:-retest2} ${EPOCHS:-10}
else python3 -u gate9_heads.py final x $C/gate9/${OUTSUB:-final} ${LAYER} ${POOL} ${EPOCHS}; fi
