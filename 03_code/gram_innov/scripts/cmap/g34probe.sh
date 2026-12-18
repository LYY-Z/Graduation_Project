#!/bin/bash
# 12-18 G34 probe "generalisation to unseen fault combinations" (coordinator 12-18; plan 04_research/method_design/probe_unseen_combos_2026-12-18.CN.md).
# v2 12-18 (referee review B1/B2): arm = <ali|fix|msym><A|B>, the letter = the fold trained on (the other fold held out, GRAM_FF_HOLDOUT, which
# since B2 also excludes the 4-sets that contain a held-out triple). Seed 1, 10000 it, from scratch, base recipe identical to R18LSC / R18MSYM:
#   ali : shared network as R18LSC (front-rear aligned = current legshare)        go2w_p34ali_<a|b>_s1   key P34ALI<A|B>
#   fix : + GRAM_LS_FIXED=1 (shared-fixed: rear legs read the front-first order) go2w_p34fix_<a|b>_s1   key P34FIX<A|B>
#   msym: R18MSYM as is (mirror-averaged plain, 8-dim encoded context)          go2w_p34msym_<a|b>_s1  key P34MSYM<A|B>
# First batch (gate tmp/G34_GO): aliA, aliB, msymA. Second batch (gate tmp/G34B2_GO, only if the first batch reads "go"): fixA, fixB (msymB if undetermined).
# Read point model_9999.pt only: 9 dev lines + 4 fold lines (256 triples x 100 robots) per arm (p34_jobs.py); reading p34_read.py.
# Usage: g34probe.sh <arm> dry | prep (60-it smoke + eval-line load test on the smoke checkpoint; no gate) | run (waits for the batch gate)
# Functions = g30seed.sh lines 33-99 / 125-149 (status keys G30 -> G34, messages g30seed -> g34probe).
set -u
ARMF=$1; MODE0=$2; ARM=${ARMF%[AB]}; TF=${ARMF: -1}; HF=$([ "$TF" = A ] && echo B || echo A)
case "$ARM$TF" in aliA|aliB|msymA|msymB|fixA|fixB) ;; *) echo "arm? (aliA aliB msymA msymB fixA fixB)"; exit 1;; esac
GATE=$([ "$ARMF" = aliA ] || [ "$ARMF" = aliB ] || [ "$ARMF" = msymA ] && echo tmp/G34_GO || echo tmp/G34B2_GO)
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; SC=$I/scripts/cmap; RD=$I/results/ca; JF=$SC/ca_jobs_d1c.txt
QS=results/p0/QUEUE_STATUS.txt; PL=logs_console/PAUSED_FOR_USER.txt; ST=logs_console/sp_status.log; H=$RD/P1HOLD
RUNS=runs/unitree_go2w_custom; PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
CF="GRAM_CLIP_FIX=1 GRAM_GRADNORM_LOG=1"
NB="GRAM_DEP_TRAIN=1 GRAM_PASSIVE_RAND=0.2,0.5 GRAM_PASSIVE_CORNER=0.30 GRAM_NORM_RESUME_COUNT=1"
FB="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1"
HO="GRAM_FF_HOLDOUT=$I/tmp/p34/p34_fold$HF.txt"   # fold trained on = $TF
E_ALI="$FB GRAM_LEGSHARE=1 GRAM_SAVE_EVERY=2500 $NB $CF $HO"                          # = R18LSC env (SAVE_EVERY 500 -> 2500) + hold-out
E_FIX="$FB GRAM_LEGSHARE=1 GRAM_LS_FIXED=1 GRAM_SAVE_EVERY=2500 $NB $CF $HO"          # + shared-fixed
E_MSYM="$FB GRAM_SAVE_EVERY=2500 $NB $CF GRAM_MIRROR_AVG=1 GRAM_SIGMA_TIE=1 $HO"      # = R18MSYM env + hold-out
SMK_ALL='\[CLIPFIX\] GRAM_CLIP_FIX=1: every minibatch, each group clipped separately to max norm 1 ;\[GRADNORM\] update 0 .*clip_fix True;\[D1\] actor input;\[PASSIVE\] GRAM_PASSIVE_RAND;\[HEADPEN\] GRAM_HEAD_PEN=1;\[FF\] mode kdead;\[HOLD\] GRAM_FF_HOLDOUT=.*: 128 held-out triples \(mirror-closed\); three-leg triples left for training 128; held-out triples redrawn uniformly among the allowed 3-sets; 4-sets containing a held-out triple 1200 of 1820, redrawn uniformly among the other 620;\[HOLD\] it~10: .*held-out: draws 0 onsets 0 \| supersets: draws 0 onsets 0'
SMK_ALI='\[LS\] GRAM_LEGSHARE=1|\[LSFIX\];\[MAVG\];\[STIE\];\[SYM\];\[MLOSS\];\[PLR\];\[PAN\];\[RJM\];\[FF-MASK\];\[UPW\];\[H2E\];\[FFBAL\]'
SMK_FIX='\[LS\] GRAM_LEGSHARE=1;\[LSFIX\] GRAM_LS_FIXED=1|\[MAVG\];\[STIE\];\[SYM\];\[MLOSS\];\[PLR\];\[PAN\];\[RJM\];\[FF-MASK\];\[UPW\];\[H2E\];\[FFBAL\]'
SMK_MSYM='\[MAVG\] GRAM_MIRROR_AVG=1;\[STIE\] GRAM_SIGMA_TIE=1|\[LS\] GRAM_LEGSHARE;\[LSFIX\];\[SYM\];\[MLOSS\];\[PLR\];\[PAN\];\[RJM\];\[FF-MASK\];\[UPW\];\[H2E\];\[FFBAL\]'
st() { echo "$(date -Is) $1 ${2:-} ${3:-}" >> $QS; }
ours() { D1_OURS_ONLY=1 bash $SC/d1_worker.sh $1 count /dev/null; }
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
cap() { ls tmp/G15_CAP2_* > /dev/null 2>&1 && echo 2 || echo 3; }
ntrain() { ps -u robotic_dog -o args= | grep -v grep | grep "source.train" | grep -v "timeout" | grep -c "run_name"; }
args() { sed "s/--max_iterations 10000/--max_iterations $1/" tmp/pp_args.txt; }   # from scratch, seed 1 (pp_args.txt)
evq() { ( flock 8; grep -v -F -f <(cut -d"|" -f1 $JF | sed 's/$/|/') $1 > $1.new; [ -s $1.new ] && cat $1.new >> $JF ) 8>$JF.vrlock; }
reg() { grep -q "^$1|" $SC/cm_models.txt || echo "$1|$2|contextual_rl|full|$3" >> $SC/cm_models.txt; }
gpu_slot() { for g in 0 1; do [ $(ours $g) -lt 2 ] && { echo $g; return; }; done; }
handover() {   # as g30seed.sh: P1HOLD only while a training slot is allowed and we wait for a GPU slot, <= 5 min, then cool-down
  local W=$1 G="" held=0 t0=0 cool=0
  while true; do
    if [ $(ntrain) -lt $(cap) ]; then
      G=$(gpu_slot); [ -n "$G" ] && break
      local now=$(date +%s)
      if [ $held = 1 ] && [ $((now - t0)) -ge 300 ]; then rm -f $H; held=0; cool=$now; echo "$(date -Is) g34: P1HOLD released after 5 min without a free GPU slot ($W)" >> $PL
      elif [ $held = 0 ] && [ $((now - cool)) -ge 300 ] && [ ! -f $H ]; then touch $H; held=1; t0=$now; echo "$(date -Is) g34: P1HOLD set (training slot allowed, waiting <= 5 min for a GPU slot for $W)" >> $PL; fi
    elif [ $held = 1 ]; then rm -f $H; held=0; echo "$(date -Is) g34: P1HOLD removed (trainings at cap; $W waits)" >> $PL; fi
    sleep 20; done
  echo "$G $held"; }
launch() {   # launch <tag> <its> <env> <timeout h>
  exec 7>tmp/s3_launch.lock; flock 7
  local T=$1 N=$2 E=$3 TH=$4; read G held <<< "$(handover $T)"
  [ -f $H ] || held=0; [ $held = 0 ] && { touch $H; held=1; }
  ( exec 9>$RD/.slot_gpu$G; flock 9
    ( exec 9>&- 7>&-; export $E; bash scripts/run_wfam.sh $G $T $TH $(args $N) >> $ST )
    for i in $(seq 1 60); do alive $T && break; sleep 5; done
    echo "$(date -Is) g34probe started $T $N it seed 1 GPU$G from scratch, timeout ${TH} h (env: $E); ours on GPU$G now $(ours $G); our trainings $(ntrain)" >> $PL )
  rm -f $H; flock -u 7; exec 7>&-; return 0; }
hv() { awk -v c=$2 -v k="$3" '/Learning iteration/ {split($0, a, "iteration "); split(a[2], b, "/"); it = b[1] + 0}
  index($0, k) && it >= c - 5 && it <= c + 5 {split($0, x, ": "); s += x[2]; n++} END {if (n) printf "%.2f", s / n; else print "nan"}' runs/_console/$1.log; }
itnow() { grep -a "Learning iteration" runs/_console/$1.log | tail -1 | sed 's/.*iteration \([0-9]*\)\/.*/\1/'; }
waitit() { until [ "$(itnow $1)" -ge $2 ] 2>/dev/null || ! alive $1; do sleep 60; done; }
nanchk() { [ $(grep -a -c Traceback runs/_console/$1.log) -eq 0 ] && ! grep -a -i -q "nan\b" <(grep -a "Mean reward\|Mean episode length\|Mean action noise" runs/_console/$1.log); }
waitend() { sleep 90; while alive $1; do sleep 60; done; sleep 20; }
smkchk() { local L=$1 req=${2%%|*} forb=${2#*|} bad="" p
  IFS=';' read -ra R <<< "$SMK_ALL;$req"; for p in "${R[@]}"; do grep -a -q -E "$p" $L || bad="$bad missing:[$p]"; done
  IFS=';' read -ra F <<< "$forb"; for p in "${F[@]}"; do grep -a -q -E "$p" $L && bad="$bad forbidden:[$p]"; done
  [ $(grep -a -c Traceback $L) -eq 0 ] || bad="$bad traceback"; grep -a -q "Learning iteration" $L || bad="$bad no-iteration"
  echo "$bad"; [ -z "$bad" ]; }
rawok() { local L=$1 a b; a=$(grep -a -n "\[MAVG\] no raw context" $L | head -1 | cut -d: -f1); b=$(grep -a -n "Learning iteration" $L | tail -1 | cut -d: -f1)
  [ -z "$a" ] || [ "$a" -gt "${b:-0}" ]; }
pstop() { local p=$(ps -u robotic_dog -o pid=,args= | grep -v grep | grep "source.train" | grep -- "--run_name $T " | awk '{print $1}')
  [ -n "$p" ] && kill -INT $p; echo "$(date -Is) g34probe: SIGINT $T pid ${p:-none (not running)} (own, ps -u checked): $1: $2" >> $PL; st "$1" "$2; stopped"; }
dirof() { local d=""; until d=$(ls -d $RUNS/*_$1 2>/dev/null | tail -1); [ -n "$d" ] || ! alive $1; do sleep 30; done; echo $d; }
waitck() { while [ ! -f $1/$2 ] && alive $T; do sleep 60; done; sleep 20; [ -f $1/$2 ]; }
# evtest <run tag> <ckpt> <out id>: fold line P34F_B0 at 8 robots per class (512), as d1_worker2.sh runs ca_eval; checks the npz groups
evtest() { local RT=$1 CK=$2 ID=$3 G; local RUN=$(ls $RUNS | grep "_$RT$" | tail -1)
  until G=$(gpu_slot); [ -n "$G" ]; do sleep 30; done
  local l=$($PY $SC/p34_jobs.py X $CK $ARM 8 | grep "^P34F_B0_X|"); local envs=$(echo "$l" | cut -d'|' -f5) args=$(echo "$l" | cut -d'|' -f6) ne=$(echo "$l" | cut -d'|' -f4)
  local KD=$I/cache/kit/g34ev; mkdir -p $KD; local LOG=logs_console/ca/$ID.log C=/data3/robotic_dog/lyy_ws/gram_compatibility
  local KIT="--/app/userConfigPath=$KD/u.json --/app/userDataPath=$KD/d --/app/userCachePath=$C/cache/kit/cache --/log/file=$KD/kit.log"
  echo "$(date -Is) g34probe: eval-line load test $ID on GPU$G (run $RUN $CK; $ne robots; env $envs)" >> $PL
  ( export CONDA_PKGS_DIRS=$C/cache/conda XDG_CACHE_HOME=$C/cache/xdg CUDA_CACHE_PATH=$C/cache/cuda __GL_SHADER_DISK_CACHE_PATH=$C/cache/shaders
    export TMPDIR=$I/tmp PYTHONNOUSERSITE=1 PYTHONPYCACHEPREFIX=$C/cache/pycache ISAACSIM_ACCEPT_EULA=Y OMNI_KIT_ACCEPT_EULA=YES WANDB_MODE=disabled OMP_NUM_THREADS=8 CUDA_VISIBLE_DEVICES=$G
    unset PYTHONPATH PYTHONHOME; cd $I/code/gram_w; for e in $envs; do export "$e"; done; export W_OUT=$RD/$ID W_MODES=dep
    timeout --signal=INT --kill-after=60 30m $PY -u -m source.ca_eval --task Isaac-Velocity-Custom-Unitree-Go2W-v0 --alg_name contextual_rl \
      --id_context default --load_run "$RUN" --run_name ca_g34 --logger tensorboard --device cuda:0 --headless --seed 1 \
      --num_envs $ne $args --kit_args "$KIT" > $I/$LOG 2>&1 < /dev/null )
  local bad=""
  [ -f $RD/$ID.json ] || bad="$bad no-json"; grep -a -q Traceback $LOG && bad="$bad traceback"
  case $ARM in
    ali)  grep -a -q "\[LS\] GRAM_LEGSHARE=1" $LOG || bad="$bad missing:[LS]"; grep -a -q "\[LSFIX\]" $LOG && bad="$bad forbidden:[LSFIX]";;
    fix)  grep -a -q "\[LS\] GRAM_LEGSHARE=1" $LOG || bad="$bad missing:[LS]"; grep -a -q "\[LSFIX\] GRAM_LS_FIXED=1" $LOG || bad="$bad missing:[LSFIX]";;
    msym) grep -a -q "\[MAVG\] GRAM_MIRROR_AVG=1" $LOG || bad="$bad missing:[MAVG]"; grep -a -q "W_P0_MAVG_DEP t=249" $LOG || bad="$bad missing:[MAVG_DEP t=249]"
          grep -a -q "\[MAVG\] no raw context" $LOG && bad="$bad plain-mean-used";;
  esac
  [ -f $RD/$ID.json ] && { grep -q "$CK" $RD/$ID.json || bad="$bad wrong-checkpoint"; }
  [ -f $RD/$ID.npz ] && { $PY - $RD/$ID.npz <<'EOF' || bad="$bad npz-groups"
import sys, numpy as np
z = np.load(sys.argv[1]); fm, g = z["fmask"].astype(bool), np.asarray(z["fgrp"])
tri = [tuple(map(int, l.split("+"))) for l in open("tmp/p34/p34_foldB.txt") if l.strip()][:64]
ok = len(np.unique(g)) == 64 and all(sorted(np.nonzero(fm[i])[0].tolist()) == list(tri[g[i]]) for i in range(len(g)))
print("npz groups", "ok" if ok else "MISMATCH"); sys.exit(0 if ok else 1)
EOF
  }
  echo "$bad"; [ -z "$bad" ]; }
case $ARM in
  ali)  REF=go2w_r18lsc_s1;  E="$E_ALI";  SPEC="$SMK_ALI";;
  fix)  REF=go2w_r18lsc_s1;  E="$E_FIX";  SPEC="$SMK_FIX";;
  msym) REF=go2w_r18msym_s1; E="$E_MSYM"; SPEC="$SMK_MSYM";;
  *) echo "arm?"; exit 1;;
esac
T=go2w_p34${ARM}_$(echo $TF | tr AB ab)_s1; K=P34$(echo $ARM | tr a-z A-Z)$TF
N=10000; CKR=model_9999.pt
evlines() { $PY $SC/p34_jobs.py $1 $2 $ARM; }
if [ "$MODE0" = dry ]; then
  envof() { ( export $1; env | grep "^GRAM_" | sort ); }; oldenv() { sed -n 1,80p runs/_console/$1.log | grep -a "^GRAM_" | sort; }
  oldargs() { grep -a -m1 "^cmd:" runs/_console/$1.log | sed "s/^cmd: //; s/.* -m source.train --run_name [^ ]* --logger tensorboard --device cuda:0 --headless //; s/ --kit_args.*//" | tr " " "\n"; }
  echo "== [$ARM] env vs $REF log (< $REF, > new):"; diff <(oldenv $REF) <(envof "$E") && echo "   (identical)"
  echo "== [$ARM] args vs $REF cmd (< $REF, > new):"; diff <(oldargs $REF) <(args $N | tr " " "\n" | grep .) && echo "   (identical)"
  echo "== run name $T; exists already: $(ls -d $RUNS/*_$T 2>/dev/null | wc -l) run dir(s), $(ls runs/_console/$T.log 2>/dev/null | wc -l) log(s)"
  RK=$([ $ARM = msym ] && echo R18MSYM10000 || echo R18LSC10000)
  echo "== eval lines: $(evlines ${K}9999 $CKR | wc -l) (dev $(evlines ${K}9999 $CKR | grep -c '^G1W_'), fold $(evlines ${K}9999 $CKR | grep -c '^P34F_'), robots per fold line $(evlines ${K}9999 $CKR | grep '^P34F_' | cut -d'|' -f4 | sort -u))"
  echo "   dev lines vs $RK in the job file (ids/keys/ckpt renamed; fix: GRAM_LS_FIXED=1 removed): $(diff <(evlines ${K}9999 $CKR | grep '^G1W_' | sed "s/${K}9999/KEY/g; s/GRAM_LS_FIXED=1 //; s/$CKR/CK/") <(grep "^G1W_${RK}_" $JF | sed "s/$RK/KEY/g; s/model_10000.pt/CK/") > /dev/null && echo identical || echo DIFFER)"
  echo "   fold line env vs dev main0 env (W_DMASK removed): $(diff <(evlines ${K}9999 $CKR | grep '^P34F_' | cut -d'|' -f5 | sed 's/W_DMASK=grp:[^ ]*//' | sort -u) <(evlines ${K}9999 $CKR | grep "^G1W_${K}9999_main0|" | cut -d'|' -f5 | sed 's/W_DMASK=grp:[^ ]*//') > /dev/null && echo identical || echo DIFFER)"
  echo "   fold lines cover: $(evlines ${K}9999 $CKR | grep '^P34F_' | cut -d'|' -f5 | grep -o 'W_DMASK=grp:[^ ]*' | sed 's/W_DMASK=grp://' | tr ';' '\n' | sort -u | wc -l) distinct triples"
  for c in 100 500 1000 2500; do echo "   $REF at $c: reward $(hv $REF $c 'Mean reward'), episode length $(hv $REF $c 'Mean episode length')"; done
  echo "== slot rule now: our trainings $(ntrain), cap $(cap); trained on fold $TF, hold-out file tmp/p34/p34_fold$HF.txt; gate $GATE: $(ls $GATE 2>/dev/null || echo 'not set')"
  exit 0; fi
if [ "$MODE0" = prep ]; then   # 60-it smoke + eval-line load test on the smoke checkpoint; no gate
  grep -q "PREP2_DONE G34 $K " $QS && { echo "prep already done"; exit 0; }
  TS=${T}_qsmoke; launch $TS 60 "$E" 1; waitend $TS; L=runs/_console/$TS.log
  it=$(grep -a "Iteration time" $L | tail -10 | grep -o "[0-9.]*s" | tr -d s | awk '{s+=$1; n++} END {if (n) printf "%.2f", s / n}')
  bad=$(smkchk $L "$SPEC"); [ $ARM = msym ] && { rawok $L || bad="$bad plain-mean-used-in-training"; }
  [ -z "$bad" ] || { st "FAILED G34 $K smoke" "$L:$bad"; exit 1; }
  st "SMOKE2_DONE G34 $K " "60 it ok, mean of last 10 iteration times ${it}s; $(grep -a '\[HOLD\] it~' $L | tail -1 | cut -c1-260)"
  D=$(ls -d $RUNS/*_$TS | tail -1); CK=$(ls $D | grep "^model_[0-9]*\.pt$" | sed 's/model_\([0-9]*\)\.pt/\1/' | sort -n | tail -1); CK=model_$CK.pt
  bad=$(evtest $TS $CK G34T_${K}SMK_B0) || { st "FAILED G34 $K evtest" "logs_console/ca/G34T_${K}SMK_B0.log:$bad (smoke run dir kept: $D)"; exit 1; }
  st "PREP2_DONE G34 $K " "smoke ok; eval-line load test ok on $CK ($(grep -a "\[W\] dep return" logs_console/ca/G34T_${K}SMK_B0.log | head -1 | cut -c1-80))"
  rm -rf $D; echo "$(date -Is) g34probe: deleted smoke run dir $TS (load test done)" >> $PL; exit 0; fi
# ---------- run ----------
[ "$MODE0" = run ] || { echo "mode?"; exit 1; }
grep -q "PREP2_DONE G34 $K " $QS || { st "FAILED G34 $K" "run before prep"; exit 1; }
st "G34_START $K" "$T waits for $GATE"
until [ -f $GATE ]; do sleep 60; done
if alive $T; then st "ADOPTED G34 $K" "$T"; elif ! grep -q "RUNNING G34 $K " $QS; then launch $T $N "$E" 48; st "RUNNING G34 $K " "$T $N it from scratch seed 1 (trained on fold $TF only; env: $E)"; fi
d=$(dirof $T)
if ! grep -q "HEALTH G34 $K 2500" $QS; then
  waitit $T 506; r1=$(hv $T 100 "Mean reward"); r5=$(hv $T 500 "Mean reward")
  awk -v a=$r1 -v b=$r5 'BEGIN {exit !(a == a + 0 && b == b + 0 && b >= a + 10)}' && nanchk $T || { pstop "FAILED G34 $K health" "it 500: reward(100) $r1, reward(500) $r5 (need >= +10) or Traceback / NaN"; exit 1; }
  st "HEALTH G34 $K 500" "ok: reward(100) $r1 -> reward(500) $r5"; waitit $T 1006
  r10=$(hv $T 1000 "Mean reward"); e10=$(hv $T 1000 "Mean episode length"); b10=$(hv $REF 1000 "Mean episode length")
  awk -v b=$r5 -v c=$r10 'BEGIN {exit !(c == c + 0 && c >= b - 2)}' && nanchk $T || { pstop "FAILED G34 $K health" "it 1000: reward $r10 (500: $r5, need >= -2) or Traceback / NaN"; exit 1; }
  [ $ARM = msym ] && { rawok runs/_console/$T.log || { pstop "FAILED G34 $K health" "[MAVG] no raw context during training"; exit 1; }; }
  grep -a "\[HOLD\] it~" runs/_console/$T.log | tail -1 | grep -q "held-out: draws 0 onsets 0 | supersets: draws 0 onsets 0" || { pstop "FAILED G34 $K leak" "held-out triple drawn: $(grep -a '\[HOLD\] it~' runs/_console/$T.log | tail -1)"; exit 1; }
  st "HEALTH G34 $K 1000" "ok: reward(1000) $r10; episode length(1000) $e10 ($REF $b10)"; waitit $T 2506
  e25=$(hv $T 2500 "Mean episode length"); b25=$(hv $REF 2500 "Mean episode length")
  if awk -v e=$e10 -v b=$b10 -v f=$e25 -v c=$b25 'BEGIN {exit !(e < b / 2 && f < c / 2)}'; then
    pstop "STOPPED G34 $K length" "episode length below half of $REF at both 1000 ($e10 < $b10 / 2) and 2500 ($e25 < $b25 / 2): stop and report"; exit 1; fi
  nanchk $T || { pstop "FAILED G34 $K health" "it 2500: Traceback / NaN"; exit 1; }
  st "HEALTH G34 $K 2500" "ok: episode length 1000 $e10 ($REF $b10), 2500 $e25 ($REF $b25)"; fi
waitck $d $CKR || { st "FAILED G34 $K" "$CKR not written; tb $(grep -a -c Traceback runs/_console/$T.log)"; exit 1; }
waitend $T
hl=$(grep -a "\[HOLD\] it~" runs/_console/$T.log | tail -1)
if echo "$hl" | grep -q "held-out: draws 0 onsets 0 | supersets: draws 0 onsets 0" && echo "$hl" | grep -q "onset 128,"; then st "EXPOSURE G34 $K" "ok: $hl"
else st "FAILED G34 $K exposure" "last [HOLD] line: $hl (eval lines NOT queued)"; exit 1; fi
if ! grep -q "QUEUED G34 ${K}9999 " $QS; then
  reg ${K}9999 $T $CKR; evlines ${K}9999 $CKR > tmp/g34_ev_${K}9999.txt; evq tmp/g34_ev_${K}9999.txt
  st "QUEUED G34 ${K}9999 " "$T $CKR: $(wc -l < tmp/g34_ev_${K}9999.txt) eval lines (9 dev + 4 fold)"; fi
st "TRAINED G34 $K" "$T"
