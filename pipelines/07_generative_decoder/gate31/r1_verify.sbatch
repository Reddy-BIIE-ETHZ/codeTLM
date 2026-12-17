#!/bin/bash
#SBATCH --job-name=codetlm_g31_r1ver
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=03:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=288
#SBATCH --array=0-7
#SBATCH --output=/path/to/codetlm_root/logs/%x_%A_%a.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
# Gate 31, round 1: per-test verdicts of the 403,424 new programs on the full suite (no short circuit), by the gate 2 verifier.
# Node k of 8 takes the problems whose uid hashes to k. Letters p w r t f, one per test of problems_gate1_all.jsonl, in suite order.
# Labels are derived afterwards from the letters and the src field of each test (training label: non-strengthened tests; audit label: all tests).
set -euo pipefail
C=/path/to/codetlm_root; G=$C/gate31
cd $C/gate2
python3 -u verify_gate2.py $G/queue_r1 $C/gate1/final/problems_gate1_all.jsonl $G/verdicts_r1 8 ${SLURM_ARRAY_TASK_ID} 280
