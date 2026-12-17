#!/bin/bash
#SBATCH --job-name=l_dhver
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=03:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=288
#SBATCH --output=/path/to/codetlm_root/logs/%x_%A_%a.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
set -euo pipefail
C=/path/to/codetlm_root; G=$C/gate31; R=${R:?}; P=$C/gate1/final/problems_gate1_all.jsonl
cd $G; D=$G/dechits_r$R
python3 -u p8_verify_staged.py "$D/gen/gen_decoderA_s0_*.jsonl" $D/verdicts_s0.jsonl 280
EX=""; for r in $(seq 1 $R); do EX="$EX $G/queue_r$r"; done
python3 -u p8_hits_queue.py "$D/verdicts_s0.jsonl" $D/q r$R $C/gate2/queue $EX $(for r in $(seq 1 $((R-1))); do echo $G/dechits_r$r/q; done)
cd $C/gate2; python3 -u verify_gate2.py $D/q $P $D/ver 1 0 280
cd $G; python3 -u p8_assay.py $D/ver $P $D/assay
python3 -u p8_refs.py $D/q $D/assay $G/refs_D_r$R.jsonl
cat $G/refs_L_r$R.jsonl $G/refs_D_r$R.jsonl > $G/refs_r$R.jsonl
