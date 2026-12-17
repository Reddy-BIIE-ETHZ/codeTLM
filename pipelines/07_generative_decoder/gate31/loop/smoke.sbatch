#!/bin/bash
#SBATCH --job-name=l_smoke
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=debug
#SBATCH --time=01:25:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus-per-node=4
#SBATCH --cpus-per-task=64
#SBATCH --mem=450G
#SBATCH --output=/path/to/codetlm_root/logs/%x_%j.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
# Smoke test of the pieces of the loop on a small sample (not part of the chain).
set -euo pipefail
C=/path/to/codetlm_root; G=$C/gate31; P=$C/gate1/final/problems_gate1_all.jsonl; SM=$G/smoke; rm -rf $SM; mkdir -p $SM
export HF_HOME=$C/hf_cache HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONPATH=$C/pylibs:${PYTHONPATH:-} LAYERS=18
cd $G
echo "== scans"
head -40 $G/refs_L_r1.jsonl > $SM/refs.jsonl; mkdir -p $SM/dms
(cd $C/gate4; CUDA_VISIBLE_DEVICES=0 python3 -u dms_propose.py $SM/refs.jsonl $G/queue_r1/statements.jsonl $SM/dms/dms_00.jsonl 0 1)
python3 -u p8_scan.py s1 $SM/refs.jsonl $SM/dms $SM/s1 200
(cd $C/gate2; python3 -u verify_gate2.py $SM/s1 $P $SM/s1_ver 1 0 128)
python3 -u p8_assay.py $SM/s1_ver $P $SM/s1_assay
python3 -u p8_scan.py s2 $SM/refs.jsonl $SM/dms $SM/s2 $SM/s1/meta.jsonl $SM/s1_assay/labels.jsonl 100
(cd $C/gate2; python3 -u verify_gate2.py $SM/s2 $P $SM/s2_ver 1 0 128)
python3 -u p8_assay.py $SM/s2_ver $P $SM/s2_assay
for X in L D; do SCAN_SET=$X python3 -u p8_scan.py cap $SM/capped$X $SM/s1 $SM/s1_assay $SM/s1/meta.jsonl $SM/s2 $SM/s2_assay $SM/s2/meta.jsonl 10 15; done
cd $C/gate8; for X in L D; do CUDA_VISIBLE_DEVICES=0 python3 -u gate8_extract.py programs $SM/capped$X/out $SM/feats$X 0 1; done; cd $G
echo "== decoder hits"
python3 - <<P
import json; u=[]
for l in open("$SM/refs.jsonl"):
    x=json.loads(l)["uid"]
    if x not in u: u.append(x)
json.dump(u[:5], open("$SM/uids.json","w"))
P
CUDA_VISIBLE_DEVICES=0 python3 -u p8_generate.py $G/r0/prep $G/feats_stmt $G/r0/dec/decoderA_s0.pt $SM/dh/gen 0 1 $SM/uids.json 200 train
python3 -u p8_verify_staged.py "$SM/dh/gen/gen_decoderA_s0_*.jsonl" $SM/dh/verdicts_s0.jsonl 64
python3 -u p8_hits_queue.py "$SM/dh/verdicts_s0.jsonl" $SM/dh/q smoke $C/gate2/queue
(cd $C/gate2; python3 -u verify_gate2.py $SM/dh/q $P $SM/dh/ver 1 0 64)
python3 -u p8_assay.py $SM/dh/ver $P $SM/dh/assay
python3 -u p8_refs.py $SM/dh/q $SM/dh/assay $SM/dh/refs.jsonl
echo "== programs, features, arms, decoder data"
mkdir -p $SM/pq/out; head -3000 $(ls $G/queue_r1/out/*.jsonl | head -1) > $SM/pq/out/p.jsonl
python3 - <<P
import json
keys={(json.loads(l)["uid"],json.loads(l)["lineage"],json.loads(l)["draw"]) for l in open("$SM/pq/out/p.jsonl")}
import glob,os; os.makedirs("$SM/pq_assay",exist_ok=True)
with open("$SM/pq_assay/verdicts_00.jsonl","w") as f:
    for fn in glob.glob("$G/assay_r1/verdicts_*.jsonl"):
        for l in open(fn):
            r=json.loads(l)
            if (r["uid"],r["lineage"],r["draw"]) in keys: f.write(l)
print("verdicts", len(keys))
P
cd $C/gate8; CUDA_VISIBLE_DEVICES=0 python3 -u gate8_extract.py programs $SM/pq/out $SM/pfeats 0 1; cd $G
export SPLIT=$C/gate30/split_v3.json POOL_N=32 EP=1 EVAL_EPOCHS=1 SMOKE=1 EXTRA_PROGS=$SM/pfeats:$SM/pq_assay EXTRA_VARIANTS=$SM/cappedL:$SM/featsL
CUDA_VISIBLE_DEVICES=0 python3 -u p8_arms.py $SM/arms full 0 2>&1 | grep -E "extra|variants|features|training problems|RESULT|Error|Traceback" | head -20
unset SMOKE
export EXTRA=$SM/pq:$SM/pq_assay,$SM/cappedL:$SM/cappedL/verdicts_train,$SM/dh/q:$SM/dh/assay
python3 -u p8_prep.py $SM/prep
SMOKE=1 CUDA_VISIBLE_DEVICES=0 python3 -u $C/gate29/gate29_train.py $SM/prep $G/feats_stmt $SM/dec 0 2>&1 | tail -5
echo SMOKE_OK
