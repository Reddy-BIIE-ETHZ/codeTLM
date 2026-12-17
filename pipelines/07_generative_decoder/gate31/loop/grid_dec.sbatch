#!/bin/bash
#SBATCH --job-name=g_dec
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=10:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus-per-node=4
#SBATCH --cpus-per-task=64
#SBATCH --mem=450G
#SBATCH --output=/path/to/codetlm_root/logs/%x_%A_%a.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
# P8 grid 2, decoder A: one arm per array task, the rows of grid_dec_arms.txt (name, data condition, ratio r, share of S1 or -).
# Data condition 0: programs of round 0, variants of gate 11. Data condition 1: programs of round 0 plus the lineage programs and decoder hits of round 1 (arm LD), variants of gate 11 plus the capped scans of round 1.
set -euo pipefail
C=/path/to/codetlm_root; G=$C/gate31
read NAME COND VR SPL <<< "$(sed -n "$((SLURM_ARRAY_TASK_ID+1))p" $G/loop/grid_dec_arms.txt)"
[ "$SPL" = "-" ] && SPL=""
export HF_HOME=$C/hf_cache HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONPATH=$C/pylibs:${PYTHONPATH:-}
XQ=""; VS=$C/gate11/variants_code:$C/gate11/variants
if [ $COND -eq 1 ]; then R=1; ARM=LD; source $G/loop/lists.sh; VS="$VS,$G/scan_r1/cappedL/out:$G/scan_r1/cappedL,$G/scan_r1/cappedD/out:$G/scan_r1/cappedD"; fi
export EXTRA=$XQ VAR_SRC=$VS VRATIO=$VR VSPLIT=$SPL
D=rgrid2_${NAME}
cd $G; mkdir -p $D
python3 -u p8_prep.py $G/$D/prep
for s in 0 1 2; do CUDA_VISIBLE_DEVICES=$s python3 -u $C/gate29/gate29_train.py $G/$D/prep $G/feats_stmt $G/$D/dec $s > $C/logs/g31_${D}_train_s$s.log 2>&1 & done
wait; cat $G/$D/dec/HASH_s*.txt
for s in 0 1 2; do
  for g in 0 1 2 3; do CUDA_VISIBLE_DEVICES=$g python3 -u p8_generate.py $G/$D/prep $G/feats_stmt $G/$D/dec/decoderA_s$s.pt $G/$D/genE $g 4 $G/E_uids.json 1000 E > $C/logs/g31_${D}_gen_s${s}_$g.log 2>&1 & done
  wait
  cd $C/gate29; python3 -u gate29_verify.py "$G/$D/genE/gen_decoderA_s${s}_*.jsonl" $G/$D/genE/verdicts_s$s.jsonl 56 > $C/logs/g31_${D}_ver_s$s.log 2>&1; cd $G
done
echo finished $NAME
