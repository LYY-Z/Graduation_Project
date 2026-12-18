#!/bin/bash
# 12-15 R18MSYM (coordinator PART B; referee T1 "M-a"): plain network made exactly left-right equivariant by frame averaging of the actor
#   mean (GRAM_MIRROR_AVG=1, existing switch, 12-09 S7.23) with the sigma of each mirrored joint pair tied (GRAM_SIGMA_TIE=1, existing,
#   12-11 S7.47 E3, ReLimb); critic not averaged (as ReLimb). Env = R18PHC's env exactly + these two switches; same trainer, CLIP_FIX,
#   seed 1, from scratch, run name go2w_r18msym_s1, --max_iterations 14500 (only difference in args; nothing in training depends on
#   max_iterations except the adversary scale, and adversary_prob = 0 -> no effect; R18LSC itself ran with 14500 and is read at 10000).
#   Read points 5000 (dev+tc), 7500 (dev only, for the late-start rule), 10000 (dev+tc); pre-registered stop at 10000 unless the
#   last-2500 gain (10000 - 7500) on k2 or k3 > 0.02, then continue uninterrupted to 14500 and read model_14499 (no further extension).
# Health (referenced to R18PHC): 500: reward(500) >= reward(100) + 10, no Traceback / NaN; 1000: reward(1000) >= reward(500) - 2, no
#   "[MAVG] no raw context" during training; STOP if the episode length is below half of R18PHC's at BOTH 1000 and 2500.
# Gate tmp/G29MSYM_GO (coordinator). Priority file tmp/G27_PRIO_msym (set by the coordinator; g27panc_v2.sh counts it, g28plrk_v3.sh
#   does not); this controller removes it at launch.
# Functions from "set -u" to "dirof" = g28plrk_v3.sh lines 13-107 (status keys G28 -> G29, messages g28 -> g29msym).
# Usage: g29msym.sh dry | g29msym.sh prep (smoke + eval-line load test, no gate) | g29msym.sh run
set -u
MODE0=$1
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; SC=$I/scripts/cmap; RD=$I/results/ca; JF=$SC/ca_jobs_d1c.txt
QS=results/p0/QUEUE_STATUS.txt; PL=logs_console/PAUSED_FOR_USER.txt; ST=logs_console/sp_status.log; H=$RD/P1HOLD
RUNS=runs/unitree_go2w_custom; PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
CF="GRAM_CLIP_FIX=1 GRAM_GRADNORM_LOG=1"
NB="GRAM_DEP_TRAIN=1 GRAM_PASSIVE_RAND=0.2,0.5 GRAM_PASSIVE_CORNER=0.30 GRAM_NORM_RESUME_COUNT=1"
FB="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1"
E_LSC="$FB GRAM_LEGSHARE=1 GRAM_SAVE_EVERY=500 $NB $CF"   # = g18e.sh E_LSC (reference for the dry diff only)
E_AUG="$FB GRAM_SYM_AUG=1 GRAM_SAVE_EVERY=2500 $NB $CF"
E_MML="$FB GRAM_MIRROR_LOSS=4.0 GRAM_SAVE_EVERY=2500 $NB $CF"
E_YU="$FB GRAM_MIRROR_LOSS=4.0 GRAM_MIRROR_LOSS_NODETACH=1 GRAM_YU_ASSIST=1 GRAM_SAVE_EVERY=2500 $NB $CF"
E_PANC="$FB GRAM_LEGSHARE=1 GRAM_PAN=1 GRAM_PAN_LN=0 GRAM_PAN_OFFICIAL=1 GRAM_SAVE_EVERY=2500 $NB $CF"
E_RJM="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_FF_RJM=1 GRAM_RJM_STAGE0=3 GRAM_FF_MASK_ACTION=1 GRAM_FF_ONSET0=1 GRAM_HEAD_PEN=1 GRAM_SAVE_EVERY=2500 $NB $CF"
E_PLRC="$FB GRAM_FF_PLR=1 GRAM_PLR_LOGDIST=1 GRAM_LEGSHARE=1 GRAM_SAVE_EVERY=2500 $NB $CF"
# smoke lines: common to all arms, then per arm "required|forbidden" (grep -E patterns, ';'-separated)
SMK_ALL='\[CLIPFIX\] GRAM_CLIP_FIX=1: every minibatch, each group clipped separately to max norm 1 ;\[GRADNORM\] update 0 .*clip_fix True;\[D1\] actor input;\[PASSIVE\] GRAM_PASSIVE_RAND;\[HEADPEN\] GRAM_HEAD_PEN=1;\[FF\] mode kdead'
SMK_AUG='\[SYM\] GRAM_SYM_AUG=1;\[SYM\] mirror twice = identity check|\[MLOSS\];\[SYM-MLOSS\];\[SYM-ISFIX\];\[SYM\] GRAM_SYM_AUG_GROUP;\[LS\] GRAM_LEGSHARE'
SMK_MML='\[MLOSS\] GRAM_MIRROR_LOSS=4.0: loss \+= coeff \* MSE\(mean\(M o, M c\), M mean\(o, c\).detach\(\)\)|\[SYM\] GRAM_SYM_AUG=1;GRAM_MIRROR_LOSS_NODETACH=1;\[YU\];\[LS\] GRAM_LEGSHARE'
SMK_YU='\[MLOSS\] GRAM_MIRROR_LOSS=4.0;\[MLOSS\] GRAM_MIRROR_LOSS_NODETACH=1;\[YU\] GRAM_YU_ASSIST=1|\[SYM\] GRAM_SYM_AUG=1;\[LS\] GRAM_LEGSHARE'
SMK_PANC='\[LS\] GRAM_LEGSHARE=1;\[PAN\] GRAM_PAN=1;\[PANO\] GRAM_PAN_OFFICIAL=1|\[SYM\];\[MLOSS\];\[PLR\]'
SMK_RJM='\[RJM\] GRAM_RJM_STAGE0=3;\[RJM\] GRAM_FF_RJM=1;\[FF-MASK\] GRAM_FF_MASK_ACTION=1|\[LS\] GRAM_LEGSHARE;\[SYM\];\[MLOSS\];\[PLR\]'
SMK_PLRC='\[PLR\] GRAM_FF_PLR=1;\[PLR\] it 0:;\[LS\] GRAM_LEGSHARE=1|\[RJM\];\[FF-MASK\];\[SYM\];\[MLOSS\];\[PAN\]'
st() { echo "$(date -Is) $1 ${2:-} ${3:-}" >> $QS; }
ours() { D1_OURS_ONLY=1 bash $SC/d1_worker.sh $1 count /dev/null; }
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
cap() { ls tmp/G15_CAP2_* > /dev/null 2>&1 && echo 2 || echo 3; }
nwant() { ls tmp/G26_WANT_* 2>/dev/null | wc -l; }   # slots reserved by g26x.sh
ntrain() { ps -u robotic_dog -o args= | grep -v grep | grep "source.train" | grep -v "timeout" | grep -c "run_name"; }
args() { sed "s/--max_iterations 10000/--max_iterations $1/" tmp/pp_args.txt | sed "s/--alg_name contextual_rl/--alg_name ${ALG:-contextual_rl}/; s/$/ ${XA:-}/"; }   # from scratch; ALG / XA for RJMm
evq() { ( flock 8; grep -v -F -f <(cut -d"|" -f1 $JF | sed 's/$/|/') $1 > $1.new; [ -s $1.new ] && cat $1.new >> $JF ) 8>$JF.vrlock; }
reg() { grep -q "^$1|" $SC/cm_models.txt || echo "$1|$2|${ALG:-contextual_rl}|full|$3" >> $SC/cm_models.txt; }
gpu_slot() { for g in 0 1; do [ $(ours $g) -lt 2 ] && { echo $g; return; }; done; }
handover() {   # as g18e.sh / g15.sh (14:47 hard rule): P1HOLD only while a training slot is allowed and we wait for a GPU slot, <= 5 min, then cool-down
  local W=$1 G="" held=0 t0=0 cool=0
  while true; do
    if [ $(ntrain) -lt $(( $(cap) - $(nwant) - $(nprio) )) ]; then
      G=$(gpu_slot); [ -n "$G" ] && break
      local now=$(date +%s)
      if [ $held = 1 ] && [ $((now - t0)) -ge 300 ]; then rm -f $H; held=0; cool=$now; echo "$(date -Is) g29: P1HOLD released after 5 min without a free GPU slot ($W)" >> $PL
      elif [ $held = 0 ] && [ $((now - cool)) -ge 300 ] && [ ! -f $H ]; then touch $H; held=1; t0=$now; echo "$(date -Is) g29: P1HOLD set (training slot allowed, waiting <= 5 min for a GPU slot for $W)" >> $PL; fi
    elif [ $held = 1 ]; then rm -f $H; held=0; echo "$(date -Is) g29: P1HOLD removed (trainings at cap; $W waits)" >> $PL; fi
    sleep 20; done
  echo "$G $held"; }
launch() {   # launch <tag> <its> <env> <timeout h>
  exec 7>tmp/s3_launch.lock; flock 7
  local T=$1 N=$2 E=$3 TH=$4; read G held <<< "$(handover $T)"
  [ -f $H ] || held=0; [ $held = 0 ] && { touch $H; held=1; }
  ( exec 9>$RD/.slot_gpu$G; flock 9
    ( exec 9>&- 7>&-; export $E; bash scripts/run_wfam.sh $G $T $TH $(args $N) >> $ST )
    for i in $(seq 1 60); do alive $T && break; sleep 5; done
    echo "$(date -Is) g29msym started $T $N it seed 1 GPU$G from scratch, timeout ${TH} h (alg ${ALG:-contextual_rl}; env: $E); ours on GPU$G now $(ours $G); our trainings $(ntrain)" >> $PL )
  rm -f $H; flock -u 7; exec 7>&-; return 0; }
hv() { awk -v c=$2 -v k="$3" '/Learning iteration/ {split($0, a, "iteration "); split(a[2], b, "/"); it = b[1] + 0}
  index($0, k) && it >= c - 5 && it <= c + 5 {split($0, x, ": "); s += x[2]; n++} END {if (n) printf "%.2f", s / n; else print "nan"}' runs/_console/$1.log; }
itnow() { grep -a "Learning iteration" runs/_console/$1.log | tail -1 | sed 's/.*iteration \([0-9]*\)\/.*/\1/'; }
waitit() { until [ "$(itnow $1)" -ge $2 ] 2>/dev/null || ! alive $1; do sleep 60; done; }
hstop() { local p=$(ps -u robotic_dog -o pid=,args= | grep -v grep | grep "source.train" | grep -- "--run_name $1 " | awk '{print $1}')
  [ -n "$p" ] && kill -INT $p; echo "$(date -Is) g29msym: SIGINT $1 pid $p (own, ps -u checked): health check failed: $3" >> $PL; st "FAILED G29 $2 health" "$3; stopped"; }
nanchk() { [ $(grep -a -c Traceback runs/_console/$1.log) -eq 0 ] && ! grep -a -i -q "nan\b" <(grep -a "Mean reward\|Mean episode length\|Mean action noise" runs/_console/$1.log); }
# health, kind "rew <EL>": reward(500) >= reward(100) + 10, reward(1000) >= reward(500) - 2, episode length(1000) >= EL (g18e health / g18c health_rjm)
# kind "len <it:floor ...>": no Traceback / NaN, episode length at each it >= floor (g18c / g18d health_yu)
health() { local T=$1 K=$2 KIND=$3; shift 3
  if [ $KIND = rew ]; then local EL=$1; waitit $T 506
    local r1=$(hv $T 100 "Mean reward") r5=$(hv $T 500 "Mean reward")
    awk -v a=$r1 -v b=$r5 'BEGIN {exit !(a == a + 0 && b == b + 0 && b >= a + 10)}' || { hstop $T $K "it 500: reward(100) $r1, reward(500) $r5 (need >= +10)"; return 1; }
    st "HEALTH G29 $K 500" "ok: reward(100) $r1 -> reward(500) $r5"; waitit $T 1006
    local r10=$(hv $T 1000 "Mean reward") e10=$(hv $T 1000 "Mean episode length")
    awk -v b=$r5 -v c=$r10 -v e=$e10 -v m=$EL 'BEGIN {exit !(c == c + 0 && e == e + 0 && c >= b - 2 && e >= m)}' || { hstop $T $K "it 1000: reward $r10 (500: $r5, need >= -2), episode length $e10 (need >= $EL)"; return 1; }
    st "HEALTH G29 $K 1000" "ok: reward(1000) $r10, episode length(1000) $e10 (>= $EL)"
  else for c in "$@"; do waitit $T $((${c%%:*} + 6))
      local e=$(hv $T ${c%%:*} "Mean episode length")
      nanchk $T || { hstop $T $K "it ${c%%:*}: Traceback or NaN"; return 1; }
      awk -v e=$e -v m=${c#*:} 'BEGIN {exit !(e == e + 0 && e >= m)}' || { hstop $T $K "it ${c%%:*}: episode length $e < ${c#*:}"; return 1; }
      st "HEALTH G29 $K ${c%%:*}" "ok: no Traceback / NaN; episode length $e (>= ${c#*:})"; done
    st "HEALTH G29 $K 1000" "ok (all floors)"; fi; }
waitend() { sleep 90; while alive $1; do sleep 60; done; sleep 20; }
# smkchk <log> <arm spec>: prints the missing required / present forbidden patterns; returns 0 if none
smkchk() { local L=$1 req=${2%%|*} forb=${2#*|} bad="" p
  IFS=';' read -ra R <<< "$SMK_ALL;$req"; for p in "${R[@]}"; do grep -a -q -E "$p" $L || bad="$bad missing:[$p]"; done
  IFS=';' read -ra F <<< "$forb"; for p in "${F[@]}"; do grep -a -q -E "$p" $L && bad="$bad forbidden:[$p]"; done
  [ $(grep -a -c Traceback $L) -eq 0 ] || bad="$bad traceback"; grep -a -q "Learning iteration" $L || bad="$bad no-iteration"
  echo "$bad"; [ -z "$bad" ]; }
smoke() { local T=${1}_qsmoke E=$2 K=$3 SPEC=$4
  grep -q "SMOKE_DONE G29 $K " $QS && return 0
  launch $T 20 "$E" 1; waitend $T; local L=runs/_console/$T.log
  local it=$(grep -a "Iteration time" $L | tail -10 | grep -o "[0-9.]*s" | tr -d s | awk '{s+=$1; n++} END {if (n) printf "%.2f", s / n}')
  local bad; bad=$(smkchk $L "$SPEC") || { st "FAILED G29 $K smoke" "$L:$bad"; return 1; }
  rm -rf $RUNS/*_$T; echo "$(date -Is) g29msym: deleted smoke run dir $T" >> $PL
  st "SMOKE_DONE G29 $K " "20 it ok, mean of last 10 iteration times ${it}s; $(grep -a -m1 '\[GRADNORM\]' $L | cut -c1-200)"; }
# eval lines: plain net -> LEGSHARE removed; MASK=1 -> GRAM_FF_MASK_ACTION=1 added (as training); EPRE -> extra prefix in field 5 (PANC critic)
evlines() { local K=$1 ck=$2; { $PY $SC/p1b_jobs.py dev $K $ck; $PY $SC/p1b_jobs.py tc $K $ck; } |
  if [ "${KEEPLS:-0}" = 1 ]; then cat; else sed "s/GRAM_LEGSHARE=1 //"; fi |
  awk -F'|' -v m="${MASK:-0}" -v e="${EPRE:-}" 'BEGIN {OFS="|"} {if (m == "1") $5 = "GRAM_FF_MASK_ACTION=1 " $5; if (e != "") $5 = e " " $5; print}'; }
dirof() { local d=""; until d=$(ls -d $RUNS/*_$1 2>/dev/null | tail -1); [ -n "$d" ] || ! alive $1; do sleep 30; done; echo $d; }   # 12-15 fix: was missing (g24lit3.sh line 114)
# ---------- g29msym ----------
T=go2w_r18msym_s1; K=R18MSYM; PF=tmp/G27_PRIO_msym; N=14500
E_PHC="$FB GRAM_SAVE_EVERY=2500 $NB $CF"                 # = g18e.sh E_PHC (R18PHC's env)
E_MSYM="$E_PHC GRAM_MIRROR_AVG=1 GRAM_SIGMA_TIE=1"       # + exact left-right frame averaging of the actor mean, tied sigma per mirrored pair
# eval: GRAM_MIRROR_AVG=1 (without it the eval builds the plain mean from the same weights, silently) and W_P0_MAVG_DEP=1 (the averaged actor
# reads the deployable context in dep mode; without it ca_eval asserts). Plain net -> GRAM_LEGSHARE removed (KEEPLS unset).
export EPRE="GRAM_MIRROR_AVG=1 W_P0_MAVG_DEP=1"
SMK_MSYM='\[MAVG\] GRAM_MIRROR_AVG=1;\[STIE\] GRAM_SIGMA_TIE=1|\[LS\] GRAM_LEGSHARE;\[SYM\];\[MLOSS\];\[PLR\];\[PAN\];\[RJM\];\[FF-MASK\]'
notall() { local x; for x in "$@"; do grep -q "RUNNING G25 $x \|ADOPTED G25 $x\|FAILED G25 $x" $QS || return 0; done; return 1; }
g25ready() { if [ -f tmp/G25DX_GO ] && grep -q "TRAINED G26 R18LSCX" $QS && grep -q "QUEUED G26 R18LSCX23499 " $QS && notall DXT_bFL DXT_aFL DXT_g DXT_m DXT_f DXC; then echo 1
  elif [ -f tmp/G25DXM_GO ] && grep -q "DXQUAL G25" $QS && notall DXM DXM1 DXU; then echo 1; else echo 0; fi; }
nprio() { local n=0   # as g28plrk nprio(), without this controller's own priority file
  if [ -f tmp/G26X_GO ] && grep -q "VERIFIED G26 R18LSCV\|ACCEPTED G26 R18LSCV" $QS && ! grep -q "RUNNING G26 R18LSCX \|ADOPTED G26 R18LSCX\|FAILED G26 R18LSCX\|STOPPED G26 R18LSCX\|TRAINED G26 R18LSCX" $QS && [ ! -f tmp/G26_WANT_x ]; then n=$((n + 1)); fi
  n=$((n + $(g25ready) + $(ls tmp/G27_PRIO_* 2>/dev/null | grep -v -c -F "$PF"))); echo $n; }
pstop() { local p=$(ps -u robotic_dog -o pid=,args= | grep -v grep | grep "source.train" | grep -- "--run_name $T " | awk '{print $1}')
  [ -n "$p" ] && kill -INT $p; echo "$(date -Is) g29msym: SIGINT $T pid ${p:-none (not running)} (own, ps -u checked): $1: $2" >> $PL; st "$1" "$2; stopped"; }
# "[MAVG] no raw context" means the plain mean was used: allowed only after the last training iteration (post-training validation, history latent)
rawok() { local L=$1 a b; a=$(grep -a -n "\[MAVG\] no raw context" $L | head -1 | cut -d: -f1); b=$(grep -a -n "Learning iteration" $L | tail -1 | cut -d: -f1)
  [ -z "$a" ] || [ "$a" -gt "${b:-0}" ]; }
# evtest <run tag> <ckpt> <out id>: one dev eval line (fa0 block, 512 robots, EPRE) on the given run, as d1_worker.sh runs ca_eval
evtest() { local RT=$1 CK=$2 ID=$3 G; local RUN=$(ls $RUNS | grep "_$RT$" | tail -1)
  until G=$(gpu_slot); [ -n "$G" ]; do sleep 30; done
  local l=$($PY $SC/p1b_jobs.py dev X $CK | grep "_fa0|" | sed "s/GRAM_LEGSHARE=1 //"); local envs="$EPRE $(echo "$l" | cut -d'|' -f5)" args=$(echo "$l" | cut -d'|' -f6)
  local KD=$I/cache/kit/g29ev; mkdir -p $KD; local LOG=logs_console/ca/$ID.log C=/data3/robotic_dog/lyy_ws/gram_compatibility
  local KIT="--/app/userConfigPath=$KD/u.json --/app/userDataPath=$KD/d --/app/userCachePath=$C/cache/kit/cache --/log/file=$KD/kit.log"
  echo "$(date -Is) g29msym: eval-line load test $ID on GPU$G (run $RUN $CK; env $envs)" >> $PL
  ( export CONDA_PKGS_DIRS=$C/cache/conda XDG_CACHE_HOME=$C/cache/xdg CUDA_CACHE_PATH=$C/cache/cuda __GL_SHADER_DISK_CACHE_PATH=$C/cache/shaders
    export TMPDIR=$I/tmp PYTHONNOUSERSITE=1 PYTHONPYCACHEPREFIX=$C/cache/pycache ISAACSIM_ACCEPT_EULA=Y OMNI_KIT_ACCEPT_EULA=YES WANDB_MODE=disabled OMP_NUM_THREADS=8 CUDA_VISIBLE_DEVICES=$G
    unset PYTHONPATH PYTHONHOME; cd $I/code/gram_w; for e in $envs; do export "$e"; done; export W_OUT=$RD/$ID W_MODES=dep
    timeout --signal=INT --kill-after=60 30m $PY -u -m source.ca_eval --task Isaac-Velocity-Custom-Unitree-Go2W-v0 --alg_name contextual_rl \
      --id_context default --load_run "$RUN" --run_name ca_g29 --logger tensorboard --device cuda:0 --headless --seed 1 \
      --num_envs 512 $args --kit_args "$KIT" > $I/$LOG 2>&1 < /dev/null )
  local bad=""
  [ -f $RD/$ID.json ] || bad="$bad no-json"; grep -a -q Traceback $LOG && bad="$bad traceback"
  grep -a -q "\[MAVG\] GRAM_MIRROR_AVG=1" $LOG || bad="$bad missing:[MAVG]"; grep -a -q "W_P0_MAVG_DEP t=249" $LOG || bad="$bad missing:[MAVG_DEP t=249]"
  grep -a -q "\[MAVG\] no raw context" $LOG && bad="$bad plain-mean-used"
  [ -f $RD/$ID.json ] && { grep -q "$RUN/$CK\|$CK" $RD/$ID.json || bad="$bad wrong-checkpoint"; }
  echo "$bad"; [ -z "$bad" ]; }
waitck() { while [ ! -f $1/$2 ] && alive $T; do sleep 60; done; sleep 20; [ -f $1/$2 ]; }
queue() { local n=$1 what=$2; grep -q "QUEUED G29 $K$n " $QS && return 0
  reg $K$n $T model_$n.pt
  if [ $what = dev ]; then evlines $K$n model_$n.pt | grep "^G1W_" > tmp/g29_ev_$K$n.txt; else evlines $K$n model_$n.pt > tmp/g29_ev_$K$n.txt; fi
  evq tmp/g29_ev_$K$n.txt; st "QUEUED G29 $K$n " "$T model_$n.pt: $(wc -l < tmp/g29_ev_$K$n.txt) eval lines ($what)"; }
done_ids() { local f; for f in $(cut -d'|' -f1 $1); do [ -f $RD/$f.json ] || return 1; done; return 0; }
failed_ids() { local f; for f in $(cut -d'|' -f1 $1); do [ "$(cat $RD/.fail/$f 2>/dev/null || echo 0)" -ge 2 ] && return 0; done; return 1; }
if [ "$MODE0" = dry ]; then
  envof() { ( export $1; env | grep "^GRAM_" | sort ); }; oldenv() { sed -n 1,80p runs/_console/$1.log | grep -a "^GRAM_" | sort; }
  oldargs() { grep -a -m1 "^cmd:" runs/_console/$1.log | sed "s/^cmd: //; s/.* -m source.train --run_name [^ ]* --logger tensorboard --device cuda:0 --headless //; s/ --kit_args.*//" | tr " " "\n"; }
  echo "== env vs R18PHC log (< R18PHC, > new):"; diff <(oldenv go2w_r18phc_s1) <(envof "$E_MSYM")
  echo "== args vs R18PHC cmd (< R18PHC, > new):"; diff <(oldargs go2w_r18phc_s1) <(args $N | tr " " "\n" | grep .) && echo "   (identical)"
  echo "== run name $T; exists already: $(ls -d $RUNS/*_$T 2>/dev/null | wc -l) run dir(s), $(ls runs/_console/$T.log 2>/dev/null | wc -l) log(s)"
  echo "== eval lines: dev+tc $(evlines ${K}10000 model_10000.pt | wc -l), dev only $(evlines ${K}7500 model_7500.pt | grep -c '^G1W_')"
  echo "   field 5 == EPRE + R18PHC9999's field 5, line by line? $(diff <(evlines ${K}10000 x | cut -d'|' -f5) <(grep "^G1W_R18PHC9999_\|^P1TW_[a-zA-Z]*_R18PHC9999|" $JF | cut -d'|' -f5 | sed "s/^/$EPRE /") > /dev/null && echo yes || echo NO)"
  echo "   fields 1-4/6-7 vs R18PHC9999 (ids/keys/ckpt renamed): $(diff <(evlines ${K}10000 model_10000.pt | cut -d'|' -f1-4,6,7 | sed "s/${K}10000/KEY/g; s/model_10000.pt/CK/") <(grep "^G1W_R18PHC9999_\|^P1TW_[a-zA-Z]*_R18PHC9999|" $JF | cut -d'|' -f1-4,6,7 | sed "s/R18PHC9999/KEY/g; s/model_9999.pt/CK/") > /dev/null && echo identical || echo DIFFER)"
  for c in 1000 2500; do echo "== R18PHC at $c: reward $(hv go2w_r18phc_s1 $c 'Mean reward'), episode length $(hv go2w_r18phc_s1 $c 'Mean episode length')"; done
  echo "   R18PHC reward 100 $(hv go2w_r18phc_s1 100 'Mean reward'), 500 $(hv go2w_r18phc_s1 500 'Mean reward')"
  echo "== slot rule now: our trainings $(ntrain), cap $(cap), reserved by g26 $(nwant), priority runs waiting (excl. own) $(nprio) -> may launch: $( [ $(ntrain) -lt $(( $(cap) - $(nwant) - $(nprio) )) ] && echo yes || echo no)"
  echo "== gate tmp/G29MSYM_GO: $(ls tmp/G29MSYM_GO 2>/dev/null || echo 'not set'); priority file $PF: $(ls $PF 2>/dev/null || echo absent)"
  $PY $SC/g29_read.py selftest; exit 0; fi
if [ "$MODE0" = prep ]; then   # smoke (20 it, in the slot reserved by $PF) + eval-line load test on the smoke checkpoint; no gate needed
  grep -q "PREP_DONE G29 $K " $QS && { echo "prep already done"; exit 0; }
  [ -f $PF ] || { st "FAILED G29 $K prep" "$PF absent: slot not reserved"; exit 1; }
  until [ $(nprio) -eq 0 ]; do sleep 60; done
  TS=${T}_qsmoke; launch $TS 20 "$E_MSYM" 1; waitend $TS; L=runs/_console/$TS.log
  it=$(grep -a "Iteration time" $L | tail -10 | grep -o "[0-9.]*s" | tr -d s | awk '{s+=$1; n++} END {if (n) printf "%.2f", s / n}')
  lt=$(grep -a "collection: .*learning" $L | tail -10 | sed 's/.*learning \([0-9.]*\)s.*/\1/' | awk '{s+=$1; n++} END {if (n) printf "%.3f", s / n}')
  bad=$(smkchk $L "$SMK_MSYM"); rawok $L || bad="$bad plain-mean-used-in-training"
  [ -z "$bad" ] || { st "FAILED G29 $K smoke" "$L:$bad"; exit 1; }
  st "SMOKE_DONE G29 $K " "20 it ok, mean of last 10 iteration times ${it}s, learning part ${lt}s; $(grep -a -m1 '\[STIE\]' $L | cut -c1-120)"
  D=$(ls -d $RUNS/*_$TS | tail -1); CK=$(ls $D | grep "^model_[0-9]*\.pt$" | sed 's/model_\([0-9]*\)\.pt/\1/' | sort -n | tail -1); CK=model_$CK.pt
  bad=$(evtest $TS $CK G29T_${K}SMK_fa0) || { st "FAILED G29 $K evtest" "logs_console/ca/G29T_${K}SMK_fa0.log:$bad (smoke run dir kept: $D)"; exit 1; }
  st "PREP_DONE G29 $K " "smoke ok; eval-line load test ok on $CK ($(grep -a "\[W\] dep return" logs_console/ca/G29T_${K}SMK_fa0.log | head -1 | cut -c1-80))"
  rm -rf $D; echo "$(date -Is) g29msym: deleted smoke run dir $TS (load test done)" >> $PL; exit 0; fi
# ---------- run ----------
grep -q "PREP_DONE G29 $K " $QS || { st "FAILED G29 $K" "run before prep"; exit 1; }
st "G29MSYM_START" "R18MSYM waits for tmp/G29MSYM_GO"
until [ -f tmp/G29MSYM_GO ]; do sleep 60; done
until [ $(nprio) -eq 0 ]; do sleep 60; done
if alive $T; then st "ADOPTED G29 $K" "$T"; elif ! grep -q "RUNNING G29 $K " $QS; then launch $T $N "$E_MSYM" 48; st "RUNNING G29 $K " "$T $N it from scratch seed 1 (R18PHC env + GRAM_MIRROR_AVG=1 GRAM_SIGMA_TIE=1)"; fi
rm -f $PF; echo "$(date -Is) g29msym: $PF removed (R18MSYM launched)" >> $PL
d=$(dirof $T)
if ! grep -q "HEALTH G29 $K 2500" $QS; then
  waitit $T 506; r1=$(hv $T 100 "Mean reward"); r5=$(hv $T 500 "Mean reward")
  awk -v a=$r1 -v b=$r5 'BEGIN {exit !(a == a + 0 && b == b + 0 && b >= a + 10)}' && nanchk $T || { pstop "FAILED G29 $K health" "it 500: reward(100) $r1, reward(500) $r5 (need >= +10) or Traceback / NaN"; exit 1; }
  st "HEALTH G29 $K 500" "ok: reward(100) $r1 -> reward(500) $r5"; waitit $T 1006
  r10=$(hv $T 1000 "Mean reward"); e10=$(hv $T 1000 "Mean episode length"); b10=$(hv go2w_r18phc_s1 1000 "Mean episode length")
  awk -v b=$r5 -v c=$r10 'BEGIN {exit !(c == c + 0 && c >= b - 2)}' && nanchk $T || { pstop "FAILED G29 $K health" "it 1000: reward $r10 (500: $r5, need >= -2) or Traceback / NaN"; exit 1; }
  rawok runs/_console/$T.log || { pstop "FAILED G29 $K health" "[MAVG] no raw context during training: plain mean used"; exit 1; }
  st "HEALTH G29 $K 1000" "ok: reward(1000) $r10; episode length(1000) $e10 (R18PHC $b10, half $(awk -v b=$b10 'BEGIN {print b / 2}'))"; waitit $T 2506
  e25=$(hv $T 2500 "Mean episode length"); b25=$(hv go2w_r18phc_s1 2500 "Mean episode length")
  if awk -v e=$e10 -v b=$b10 -v f=$e25 -v c=$b25 'BEGIN {exit !(e < b / 2 && f < c / 2)}'; then
    pstop "STOPPED G29 $K length" "episode length below half of R18PHC at both 1000 ($e10 < $b10 / 2) and 2500 ($e25 < $b25 / 2): stop and report"; exit 1; fi
  nanchk $T || { pstop "FAILED G29 $K health" "it 2500: Traceback / NaN"; exit 1; }
  st "HEALTH G29 $K 2500" "ok: episode length 1000 $e10 (R18PHC $b10), 2500 $e25 (R18PHC $b25); not both below half"; fi
for a in 5000:all 7500:dev 10000:all; do n=${a%%:*}
  grep -q "QUEUED G29 $K$n " $QS && continue
  waitck $d model_$n.pt || { st "FAILED G29 $K" "model_$n.pt not written; tb $(grep -a -c Traceback runs/_console/$T.log)"; exit 1; }
  queue $n ${a#*:}; done
# pre-registered late-start rule (review_synthesis_B.md Round 3 item 5): stop at 10000 unless the last-2500 gain on k2 or k3 > 0.02
if ! grep -q "LATE G29 $K" $QS; then
  until done_ids tmp/g29_ev_${K}7500.txt && done_ids tmp/g29_ev_${K}10000.txt; do
    if failed_ids tmp/g29_ev_${K}7500.txt || failed_ids tmp/g29_ev_${K}10000.txt; then st "FAILED G29 $K late-rule" "an eval line of 7500 / 10000 failed twice; run NOT stopped, decide by hand"; exit 1; fi
    alive $T || { st "FAILED G29 $K late-rule" "run ended before the 10000 reading"; exit 1; }; sleep 300; done
  msg=$($PY $SC/g29_read.py late ${K}7500 ${K}10000); rc=$?
  if [ $rc = 0 ]; then st "LATE G29 $K" "$msg"; pstop "STOPPED G29 $K prereg" "pre-registered stop at 10000 (late-start condition not met); model_10000.pt is the read point"; exit 0
  elif [ $rc = 10 ]; then st "LATE G29 $K" "$msg"
  else st "FAILED G29 $K late-rule" "g29_read.py exit $rc: $msg; run NOT stopped"; exit 1; fi; fi
waitck $d model_14499.pt || { st "FAILED G29 $K" "model_14499.pt not written"; exit 1; }
queue 14499 all; waitend $T; st "TRAINED G29 $K" "$T"
