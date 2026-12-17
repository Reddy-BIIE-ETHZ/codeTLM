#!/bin/bash
# Leg 0 of an audit in a Linux container with no network (route (a), approved on 27 November 2026).
# Needs Docker (Docker Desktop or OrbStack) and, once, with network: docker pull python:3.12-slim
# The container sees the repository and the bundle read-only, has no network, 4 CPUs, 4 GB of memory and a 2 GB /tmp, and writes only to OUT_DIR.
#   bash leg0_container.sh REPO_DIR BUNDLE_DIR OUT_DIR [WORKERS] [EVERY]
set -euo pipefail
REPO=$(cd "$1" && pwd); BUNDLE=$(cd "$2" && pwd); mkdir -p "$3"; OUT=$(cd "$3" && pwd); W=${4:-4}; EVERY=${5:-1}
docker run --rm --network none --cpus 4 --memory 4g --pids-limit 4096 --read-only --tmpfs /tmp:rw,size=2g --security-opt no-new-privileges \
  -v "$REPO":/repo:ro -v "$BUNDLE":/bundle:ro -v "$OUT":/out python:3.12-slim \
  python3 -I /repo/scripts/audit/leg0_rerun.py /bundle /out/leg0.csv "$W" 0 "$EVERY" 2>&1 | grep -v SyntaxWarning | tee "$OUT/leg0_log.txt"
