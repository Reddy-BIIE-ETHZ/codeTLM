#!/bin/bash
# P8 gate 31, stage 1: submits rounds FROM..TO of the recursive loop as one chain of Slurm jobs with dependencies (afterok; a failed step cancels everything that depends on it).
# Round 1 starts after generation and verification (done by hand before): it begins at the training assay. Rounds 2 and later begin with the choice of problems.
#     bash submit_loop.sh FROM TO
set -euo pipefail
C=/path/to/codetlm_root; G=$C/gate31; L=$G/loop; FROM=$1; TO=$2; LOG=$G/loop_jobs.log
S() {    # S NAME DEP EXPORTS SCRIPT [extra sbatch args]  -> job id
  local name=$1 dep=$2 exp=$3 script=$4; shift 4; dep=$(echo "$dep" | tr -s ":" | sed "s/^://;s/:\$//")
  local d=""; [ -n "$dep" ] && d="--dependency=afterok:$dep --kill-on-invalid-dep=yes"
  local id; id=$(sbatch --parsable $d --export=ALL,$exp "$@" $L/$script.sbatch); echo "$(date +%F_%T) $name $id dep=[$dep]" >> $LOG; echo $id
}
PREV_POST=""; PREV_LDS=""
for R in $(seq $FROM $TO); do
  e="R=$R"
  if [ $R -eq 1 ]; then
    python3 -c "
import json; u=[json.loads(l)['uid'] for l in open('$G/queue_r1/statements.jsonl')]; json.dump(u, open('$G/queue_r1/uids.json','w')); print(len(u))"
    MK=""; VER=""
    POST=$(S post_r$R "" "$e,MERGE=${RESUME1:-0}" post)
  elif [ $R -eq 2 ] && [ "${RESUME2:-0}" = 1 ]; then   # repair: generation, verification, post step, features and decoder-hit generation of round 2 are done
    MK=""; GEN=""; VER=""; POST=""
  else
    MK=$(S mk_r$R "$PREV_DH" "$e" mk)
    GEN=$(S gen_r$R "$MK" "$e" gen --array=0-15)
    VER=$(S ver_r$R "$GEN" "$e" ver --array=0-7)
    POST=$(S post_r$R "$VER" "$e" post)
  fi
  if [ $R -eq 1 ] && [ "${RESUME1:-0}" = 1 ]; then FEAT=""   # features of the lineage programs of round 1 exist
  elif [ $R -eq 2 ] && [ "${RESUME2:-0}" = 1 ]; then FEAT=""
  elif [ $R -eq 1 ]; then FEAT=$(S feat_r$R "" "$e,INPUT=$G/queue_r$R/out,OUT=$G/feats_r$R,NSHARDS=32,TAGF=r$R" feat --array=0-7)
  else FEAT=$(S feat_r$R "$GEN" "$e,INPUT=$G/queue_r$R/out,OUT=$G/feats_r$R,NSHARDS=32,TAGF=r$R" feat --array=0-7); fi
  DEPG="$MK"; [ -n "$PREV_LDS" ] && DEPG="$MK:$PREV_LDS"; DEPG=${DEPG#:}
  if [ $R -eq 1 ] && [ "${RESUME1:-0}" = 1 ]; then DHGEN=""; elif [ $R -eq 2 ] && [ "${RESUME2:-0}" = 1 ]; then DHGEN=""; else DHGEN=$(S dhgen_r$R "$DEPG" "$e,KDH=200" dhgen --array=0-3); fi
  if [ $R -eq 1 ] && [ "${RESUME1:-0}" = 1 ]; then   # repair of round 1: decoder hits, their verdicts and features are kept
    DH=""; DHF=""; PROP=$(S prop_r$R "$POST" "$e" prop --array=0-7)
  else
    DH=$(S dhver_r$R "$DHGEN:$POST" "$e" dhver)
    DHF=$(S dhfeat_r$R "$DH" "$e,INPUT=$G/dechits_r$R/q/out,OUT=$G/dechits_r$R/feats,NSHARDS=4,TAGF=dh$R" feat --array=0-0)
    PROP=$(S prop_r$R "$DH" "$e" prop --array=0-7)
  fi
  J1=$(S s1_r$R "$PROP" "$e" s1)
  J1V=$(S s1ver_r$R "$J1" "$e" s1ver --array=0-15)
  J2=$(S s2_r$R "$J1V" "$e" s2)
  J2V=$(S s2ver_r$R "$J2" "$e" s2ver --array=0-15)
  CAP=$(S cap_r$R "$J2V" "$e" cap)
  SF=$(S scanfeat_r$R "$CAP" "$e" scanfeat)
  READY="$FEAT:$DHF:$SF"; READY=$(echo "$READY" | tr -s ":" | sed "s/^://;s/:\$//"); ARMJOBS=""
  ARMS="L LS D LD LDS"; [ $R -eq 1 ] && [ "${RESUME1:-0}" = 1 ] && ARMS="L LS LD LDS"   # arm D of round 1 used only the decoder hits and is kept
  for A in $ARMS; do
    T=$(S tlm_r${R}_$A "$READY" "$e,ARM=$A" tlm); Dd=$(S dec_r${R}_$A "$READY" "$e,ARM=$A" dec)
    ARMJOBS="$ARMJOBS:$T:$Dd"; [ $A = LDS ] && PREV_LDS=$Dd
  done
  S an_r$R "${ARMJOBS#:}" "$e" an > /dev/null
  PREV_DH=$DH; [ -z "$DH" ] && PREV_DH=$POST
done
echo submitted rounds $FROM to $TO
