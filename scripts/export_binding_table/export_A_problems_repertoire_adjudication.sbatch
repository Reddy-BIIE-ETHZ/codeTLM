#!/bin/bash
#SBATCH --job-name=codetlm_pq_A
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=02:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=288
#SBATCH --output=logs/%x_%j.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
# Submit from the release_parquet directory (the one that holds export_parquet/ and logs/).
set -uo pipefail
cd "$SLURM_SUBMIT_DIR/export_parquet"
python3 -u export_01_problems_splits.py > ../logs/export_01_$SLURM_JOB_ID.log 2>&1 &
P1=$!
python3 -u export_04_adjudication_neighbours.py > ../logs/export_04_$SLURM_JOB_ID.log 2>&1 &
P4=$!
python3 -u export_02_repertoire.py > ../logs/export_02_$SLURM_JOB_ID.log 2>&1
R2=$?
wait $P1; R1=$?
wait $P4; R4=$?
echo "exit codes: problems=$R1 repertoire=$R2 adjudication=$R4"
