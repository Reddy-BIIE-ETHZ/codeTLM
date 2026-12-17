#!/bin/bash
#SBATCH --job-name=codetlm_g17s
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=01:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus-per-node=4
#SBATCH --cpus-per-task=64
#SBATCH --output=/path/to/codetlm_root/logs/%x_%j.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
# Smoke run of gate 17: the 7B encoder with the truncated model (TRUNC=1) on the first 300 programs of shard 0 of gate 8 must reproduce the features of gate 8 (layer 18, mean pooling); the 32B and 1.5B encoders are timed on the same programs.
set -euo pipefail
C=/path/to/codetlm_root
export HF_HOME=$C/hf_cache HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONPATH=$C/pylibs:${PYTHONPATH:-}
cd $C/gate17; mkdir -p smoke
IN=$C/gate2/queue/out
CUDA_VISIBLE_DEVICES=0 MODEL=Qwen/Qwen2.5-Coder-7B LAYER=18 TRUNC=1 python3 -u gate17_extract.py programs $IN smoke/f7b 0 64 300 > smoke/log_7b.txt 2>&1 &
CUDA_VISIBLE_DEVICES=1 MODEL=Qwen/Qwen2.5-Coder-1.5B LAYER=18 TRUNC=1 python3 -u gate17_extract.py programs $IN smoke/f15 0 64 300 > smoke/log_15.txt 2>&1 &
CUDA_VISIBLE_DEVICES=2 MODEL=Qwen/Qwen2.5-Coder-32B LAYER=41 TRUNC=1 TOKBUDGET=12000 python3 -u gate17_extract.py programs $IN smoke/f32 0 64 300 > smoke/log_32.txt 2>&1 &
wait
tail -n 2 smoke/log_7b.txt smoke/log_15.txt smoke/log_32.txt
python3 - <<PY
import json, numpy as np
a = np.load("smoke/f7b/feats_000.npy")[:, 0, 0].astype(np.float32); ka = json.load(open("smoke/f7b/keys_000.json"))
g = np.load("$C/gate8/feats_programs/feats_000.npy", mmap_mode="r"); kg = json.load(open("$C/gate8/feats_programs/keys_000.json"))
assert kg[:len(ka)] == ka, "key order differs"
b = np.asarray(g[:len(ka), 0, 2]).astype(np.float32)
cs = (a * b).sum(1) / np.linalg.norm(a, axis=1) / np.linalg.norm(b, axis=1)
print("7B truncated against gate 8 (layer 18, mean): programs", len(ka), "cosine min %.6f mean %.6f max abs diff %.4f" % (cs.min(), cs.mean(), np.abs(a - b).max()))
for n in ("f15", "f32"): x = np.load("smoke/%s/feats_000.npy" % n); print(n, x.shape, "finite", bool(np.isfinite(x.astype(np.float32)).all()), "max abs %.1f" % np.abs(x.astype(np.float32)).max())
PY
