#!/bin/bash
#SBATCH --job-name=codetlm_g29_vtest
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=00:20:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=64
#SBATCH --output=/path/to/codetlm_root/logs/%x_%j.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
set -euo pipefail
C=/path/to/codetlm_root; G=$C/gate29; mkdir -p $G/vtest; cd $G
python3 gate29_vtest.py $G/vtest/gen_test_0.jsonl
python3 -u gate29_verify.py "$G/vtest/gen_*.jsonl" $G/vtest/verdicts.jsonl 32
python3 - <<P
import json
for l in open("$G/vtest/verdicts.jsonl"):
    r = json.loads(l); print(r["uid"], "classes", {c: r["cls"].count(c) for c in range(4)}, "unique", r["unique"], "hits", len(r["hits"]))
P
echo finished
