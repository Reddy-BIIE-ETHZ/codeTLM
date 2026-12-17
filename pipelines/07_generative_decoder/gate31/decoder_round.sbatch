#!/bin/bash
#SBATCH --job-name=codetlm_g31_dec
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=04:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus-per-node=4
#SBATCH --cpus-per-task=64
#SBATCH --mem=450G
#SBATCH --output=/path/to/codetlm_root/logs/%x_%j.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
# P8 gate 31: decoder A of one round: tokenizer and data (split v3, EXTRA programs of earlier rounds), three seeds from scratch, 1,000 samples per problem of E for every seed, staged verification.
set -euo pipefail
C=/path/to/codetlm_root; G=$C/gate31; R=${ROUND:-r0}
export HF_HOME=$C/hf_cache HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONPATH=$C/pylibs:${PYTHONPATH:-} EXTRA=${EXTRA:-}
cd $G; mkdir -p $R
python3 -u p8_prep.py $G/$R/prep
for s in 0 1 2; do CUDA_VISIBLE_DEVICES=$s python3 -u $C/gate29/gate29_train.py $G/$R/prep $G/feats_stmt $G/$R/dec $s > $C/logs/g31_${R}_dec_s$s.log 2>&1 & done
wait; cat $G/$R/dec/HASH_s*.txt
python3 - <<P
import json; E=json.load(open("$C/gate30/E.json")); json.dump(sorted(u for v in E.values() for u in v), open("$G/E_uids.json","w"))
P
for s in 0 1 2; do
  for g in 0 1 2 3; do CUDA_VISIBLE_DEVICES=$g python3 -u p8_generate.py $G/$R/prep $G/feats_stmt $G/$R/dec/decoderA_s$s.pt $G/$R/genE $g 4 $G/E_uids.json 1000 E > $C/logs/g31_${R}_gen_s${s}_$g.log 2>&1 & done
  wait
  cd $C/gate29; python3 -u gate29_verify.py "$G/$R/genE/gen_decoderA_s${s}_*.jsonl" $G/$R/genE/verdicts_s$s.jsonl 56 > $C/logs/g31_${R}_ver_s$s.log 2>&1; cd $G
done
echo finished
