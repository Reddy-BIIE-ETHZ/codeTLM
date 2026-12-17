#!/bin/bash
#SBATCH --job-name=codetlm_a1_bundle
#SBATCH --account=<SLURM_ACCOUNT>
#SBATCH --partition=normal
#SBATCH --time=02:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=288
#SBATCH --output=/path/to/codetlm_root/logs/%x_%j.log
#SBATCH --uenv=pytorch/v2.9.1:v2
#SBATCH --view=default
set -euo pipefail
C=/path/to/codetlm_root
export PYTHONPATH=$C/pylibs:${PYTHONPATH:-}
mkdir -p $C/audit_A1; cd $C/audit_A1
python3 -u build_bundle_A1.py $C/audit_A1/bundle
python3 -u build_bundle_A1_adjud.py $C/gate3/out/parents.jsonl $C/gate4/dms $C/gate5/verdicts $C/gate1/final/problems_gate1_all.jsonl $C/audit_A1/bundle/reexec
cp $C/gate5/out3/report.md $C/audit_A1/bundle/reexec/gate5_report_out3.md
cd $C/audit_A1 && tar -czf A1_bundle.tar.gz bundle && sha256sum A1_bundle.tar.gz > A1_bundle.sha256 && du -sh bundle A1_bundle.tar.gz
