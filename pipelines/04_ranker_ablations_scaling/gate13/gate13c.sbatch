#!/bin/bash
#SBATCH --job-name=codetlm_g13c
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=04:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus-per-node=4
#SBATCH --cpus-per-task=64
#SBATCH --output=/path/to/codetlm_root/logs/%x_%j.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
# Gate 13c (decision 12 of P3_PACKAGE.md): the token kind of every single-token variant, then the arms of gate 13 again (same groups of arms and seeds as gate 13b, no specification test, no heads saved)
# with the statistic l4_scan_kind (level 4 matched by token kind) added. Results in gate13/main5/.
set -euo pipefail
C=/path/to/codetlm_root
export PYTHONPATH=$C/pylibs:${PYTHONPATH:-}
cd $C/gate13
python3 -u gate13c_prep.py $C/gate13/l4kind.json > $C/gate13/gate13c_prep.log 2>&1
tail -n 40 $C/gate13/gate13c_prep.log
export L4KIND=$C/gate13/l4kind.json
OUT=$C/gate13/main5; mkdir -p $OUT
GRP=("clip_like,full,minus7_one_direction,minus_variants" "clm_like,jepa_like,minus5_pointwise_pair,minus8_fixed_temperature" "ebt_like,minus6_no_competitors,minus9_no_basin,program_only" "minus10_no_verifier,minus11_uncertified_pool,ref_ar_cond,ref_ar_llr,ref_ar_pertoken,ref_frozen")
for g in 0 1 2 3; do
  CUDA_VISIBLE_DEVICES=$g python3 -u gate13_arms.py $OUT/p$g "${GRP[$g]}" 0,1,2 > $OUT/log_p$g.txt 2>&1 &
done
wait
