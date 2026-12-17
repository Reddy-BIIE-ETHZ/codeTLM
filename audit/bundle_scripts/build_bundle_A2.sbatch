#!/bin/bash
#SBATCH --job-name=codetlm_a2_bundle
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=03:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus-per-node=4
#SBATCH --cpus-per-task=288
#SBATCH --output=/path/to/codetlm_root/logs/%x_%j.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
# Builds the new parts of the A2 bundle (build_bundle_A2.py), then the second runs of gates 8, 12 and 12b on the samples (author_checks).
# A smoke run of the builder (two files per reader) comes first; the job stops if it fails.
set -euo pipefail
C=/path/to/codetlm_root; A=$C/audit_A2
export HF_HOME=$C/hf_cache HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONPATH=$C/pylibs:${PYTHONPATH:-}
cd $A; rm -rf $A/smoke $A/bundle
SMOKE=1 python3 -u build_bundle_A2.py $A/smoke > $A/smoke.log 2>&1 || { tail -40 $A/smoke.log; exit 1; }
tail -5 $A/smoke.log; rm -rf $A/smoke
python3 -u build_bundle_A2.py $A/bundle
B=$A/bundle/author_checks
cd $C/gate8;  CUDA_VISIBLE_DEVICES=0 python3 -u gate8_extract.py programs $B/in_g8 $B/g8_out 0 1
cd $C/gate12; CUDA_VISIBLE_DEVICES=0 python3 -u gate12_score.py $B/in_g12 $B/g12_out 0 1
cd $C/gate12; SKIP_UNC=1 CUDA_VISIBLE_DEVICES=0 python3 -u gate12_score.py $B/in_g12b $B/g12b_out 0 1
rm -rf $B/in_g8 $B/in_g12 $B/in_g12b
python3 -u $A/build_bundle_A2_author_checks.py $A/bundle
cd $A && du -sh bundle && du -sh bundle/* | sort -h | tail -20
echo done
