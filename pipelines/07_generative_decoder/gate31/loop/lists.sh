# sourced: builds the EXTRA lists of the arms of round R (cumulative over rounds 1..R). Needs G and R.
FL=""; FD=""; VL=""; VD=""; QL=""; QD=""; QSL=""; QSD=""
for r in $(seq 1 $R); do
  FL="$FL,$G/feats_r$r:$G/assay_r$r";            QL="$QL,$G/queue_r$r:$G/assay_r$r"
  FD="$FD,$G/dechits_r$r/feats:$G/dechits_r$r/assay"; QD="$QD,$G/dechits_r$r/q:$G/dechits_r$r/assay"
  VL="$VL,$G/scan_r$r/cappedL:$G/scan_r$r/featsL"; QSL="$QSL,$G/scan_r$r/cappedL:$G/scan_r$r/cappedL/verdicts_train"
  VD="$VD,$G/scan_r$r/cappedD:$G/scan_r$r/featsD"; QSD="$QSD,$G/scan_r$r/cappedD:$G/scan_r$r/cappedD/verdicts_train"
done
FL=${FL#,}; FD=${FD#,}; VL=${VL#,}; VD=${VD#,}; QL=${QL#,}; QD=${QD#,}; QSL=${QSL#,}; QSD=${QSD#,}
case $ARM in
  L)   XP=$FL;        XV="";          XQ=$QL ;;
  LS)  XP=$FL;        XV=$VL;         XQ="$QL,$QSL" ;;
  D)   XP=$FD;        XV="";          XQ=$QD ;;
  LD)  XP="$FL,$FD";  XV="";          XQ="$QL,$QD" ;;
  LDS) XP="$FL,$FD";  XV="$VL,$VD";   XQ="$QL,$QD,$QSL,$QSD" ;;
  *) echo "unknown arm $ARM"; exit 1 ;;
esac
