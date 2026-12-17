#!/bin/bash
#SBATCH --job-name=sc_size
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=12:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus-per-node=4
#SBATCH --cpus-per-task=64
#SBATCH --mem=450G
#SBATCH --output=/path/to/codetlm_root/logs/%x_%A_%a.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
# P8 scaling, part B, size axis: decoder A of other sizes on 1/4 and all of the training data (prep of the fraction arms and of round 0 are reused), array 0-3 = small 1/4, large 1/4, small all, large all; three seeds; evaluated on E as the rounds.
# small: 2 layers, model dimension 256, 4 heads, feed-forward 1,024 (about 7.5 million parameters); large: 8 layers, 768, 12 heads, 3,072 (about 92 million). The decoder of P7 (4, 512, 8, 2,048; 27.6 million) is the middle size, already trained at both fractions.
set -euo pipefail
C=/path/to/codetlm_root; G=$C/gate31
NM=(small_f0.25 large_f0.25 small_f1 large_f1); PREP=(rscale_f0.25 rscale_f0.25 r0 r0); I=${SLURM_ARRAY_TASK_ID}; NAME=${NM[$I]}; PD=$G/${PREP[$I]}/prep
case $NAME in small*) export DEC_NL=2 DEC_D=256 DEC_NH=4 DEC_FF=1024;; large*) export DEC_NL=8 DEC_D=768 DEC_NH=12 DEC_FF=3072;; esac
export DEC_SIZE=1 HF_HOME=$C/hf_cache HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONPATH=$C/pylibs:${PYTHONPATH:-}
D=rscale_size_$NAME; cd $G; mkdir -p $D
for s in 0 1 2; do CUDA_VISIBLE_DEVICES=$s python3 -u $G/p8_dec_train.py $PD $G/feats_stmt $G/$D/dec $s > $C/logs/g31_${D}_train_s$s.log 2>&1 & done
wait; cat $G/$D/dec/HASH_s*.txt
for s in 0 1 2; do
  for g in 0 1 2 3; do CUDA_VISIBLE_DEVICES=$g python3 -u p8_generate.py $PD $G/feats_stmt $G/$D/dec/decoderA_s$s.pt $G/$D/genE $g 4 $G/E_uids.json 1000 E > $C/logs/g31_${D}_gen_s${s}_$g.log 2>&1 & done
  wait
  cd $C/gate29; python3 -u gate29_verify.py "$G/$D/genE/gen_decoderA_s${s}_*.jsonl" $G/$D/genE/verdicts_s$s.jsonl 56 > $C/logs/g31_${D}_ver_s$s.log 2>&1; cd $G
done
echo finished $NAME
