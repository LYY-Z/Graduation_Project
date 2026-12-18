#!/bin/bash
# 12-15 coordinator (user: only certainly-useful runs): seed-2 replications of the decisive three-way comparison, same settings as seed 1.
#   ARM phc : go2w_r18phc_s2,  R18PHC env, --max_iterations 10000, reads 5000 / 9999 (dev+tc), health vs go2w_r18phc_s1.
#   ARM msym: go2w_r18msym_s2, R18MSYM env (GRAM_MIRROR_AVG=1 GRAM_SIGMA_TIE=1), --max_iterations 14500, reads 5000 (all) / 7500 (dev) /
#             10000 (all), same pre-registered stop at 10000 (g29_read.py late), else continue and read 14499; health vs go2w_r18msym_s1.
#   Only difference to the seed-1 run of the arm: --seed 2 and the run name (dry run checks this). No gate (released by the coordinator).
# Functions = g29msym.sh lines 14-154 (status keys G29 -> G30, messages g29msym -> g30seed).
# 12-15 g31phc23.sh = g30seed.sh + ARM phc23 (coordinator item 3): plain network seed 1 uninterrupted to 23500 (go2w_r18phc23_s1, key R18PHCL),
#   R18PHC settings with only --max_iterations 23500 and GRAM_SAVE_EVERY 500; reads 5000/10000/14500/19000/23499 (dev+tc); waits until
#   PANC-23500 (go2w_r18panc23_s1) has finished. Health vs go2w_r18phc_s1.
# 12-15 g32msym23.sh = g31phc23.sh + ARM msym23 (coordinator, referee B2): mirror-symmetric plain network seed 1 uninterrupted to 23500
#   (go2w_r18msym23_s1, key R18MSYML), R18MSYM settings with only --max_iterations 23500 and GRAM_SAVE_EVERY 500; reads
#   5000/10000/14500/19000/23499 (dev+tc, eval prefix GRAM_MIRROR_AVG=1 W_P0_MAVG_DEP=1); no stopping rule; starts when go2w_r18phc_s2
#   has finished. Health vs go2w_r18msym_s1.
# Usage: g32msym23.sh msym23 dry | g32msym23.sh msym23 run
# Usage: g30seed.sh dry | g30seed.sh prep (smoke + eval-line load test, no gate) | g30seed.sh run
set -u
ARM=$1; MODE0=$2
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
      if [ $held = 1 ] && [ $((now - t0)) -ge 300 ]; then rm -f $H; held=0; cool=$now; echo "$(date -Is) g30: P1HOLD released after 5 min without a free GPU slot ($W)" >> $PL
      elif [ $held = 0 ] && [ $((now - cool)) -ge 300 ] && [ ! -f $H ]; then touch $H; held=1; t0=$now; echo "$(date -Is) g30: P1HOLD set (training slot allowed, waiting <= 5 min for a GPU slot for $W)" >> $PL; fi
    elif [ $held = 1 ]; then rm -f $H; held=0; echo "$(date -Is) g30: P1HOLD removed (trainings at cap; $W waits)" >> $PL; fi
    sleep 20; done
  echo "$G $held"; }
launch() {   # launch <tag> <its> <env> <timeout h>
  exec 7>tmp/s3_launch.lock; flock 7
  local T=$1 N=$2 E=$3 TH=$4; read G held <<< "$(handover $T)"
  [ -f $H ] || held=0; [ $held = 0 ] && { touch $H; held=1; }
  ( exec 9>$RD/.slot_gpu$G; flock 9
    ( exec 9>&- 7>&-; export $E; bash scripts/run_wfam.sh $G $T $TH $(args $N) >> $ST )
    for i in $(seq 1 60); do alive $T && break; sleep 5; done
    echo "$(date -Is) g30seed started $T $N it seed $(case $ARM in *23) echo 1;; *) echo 2;; esac) GPU$G from scratch, timeout ${TH} h (alg ${ALG:-contextual_rl}; env: $E); ours on GPU$G now $(ours $G); our trainings $(ntrain)" >> $PL )
  rm -f $H; flock -u 7; exec 7>&-; return 0; }
hv() { awk -v c=$2 -v k="$3" '/Learning iteration/ {split($0, a, "iteration "); split(a[2], b, "/"); it = b[1] + 0}
  index($0, k) && it >= c - 5 && it <= c + 5 {split($0, x, ": "); s += x[2]; n++} END {if (n) printf "%.2f", s / n; else print "nan"}' runs/_console/$1.log; }
itnow() { grep -a "Learning iteration" runs/_console/$1.log | tail -1 | sed 's/.*iteration \([0-9]*\)\/.*/\1/'; }
waitit() { until [ "$(itnow $1)" -ge $2 ] 2>/dev/null || ! alive $1; do sleep 60; done; }
hstop() { local p=$(ps -u robotic_dog -o pid=,args= | grep -v grep | grep "source.train" | grep -- "--run_name $1 " | awk '{print $1}')
  [ -n "$p" ] && kill -INT $p; echo "$(date -Is) g30seed: SIGINT $1 pid $p (own, ps -u checked): health check failed: $3" >> $PL; st "FAILED G30 $2 health" "$3; stopped"; }
nanchk() { [ $(grep -a -c Traceback runs/_console/$1.log) -eq 0 ] && ! grep -a -i -q "nan\b" <(grep -a "Mean reward\|Mean episode length\|Mean action noise" runs/_console/$1.log); }
# health, kind "rew <EL>": reward(500) >= reward(100) + 10, reward(1000) >= reward(500) - 2, episode length(1000) >= EL (g18e health / g18c health_rjm)
# kind "len <it:floor ...>": no Traceback / NaN, episode length at each it >= floor (g18c / g18d health_yu)
health() { local T=$1 K=$2 KIND=$3; shift 3
  if [ $KIND = rew ]; then local EL=$1; waitit $T 506
    local r1=$(hv $T 100 "Mean reward") r5=$(hv $T 500 "Mean reward")
    awk -v a=$r1 -v b=$r5 'BEGIN {exit !(a == a + 0 && b == b + 0 && b >= a + 10)}' || { hstop $T $K "it 500: reward(100) $r1, reward(500) $r5 (need >= +10)"; return 1; }
    st "HEALTH G30 $K 500" "ok: reward(100) $r1 -> reward(500) $r5"; waitit $T 1006
    local r10=$(hv $T 1000 "Mean reward") e10=$(hv $T 1000 "Mean episode length")
    awk -v b=$r5 -v c=$r10 -v e=$e10 -v m=$EL 'BEGIN {exit !(c == c + 0 && e == e + 0 && c >= b - 2 && e >= m)}' || { hstop $T $K "it 1000: reward $r10 (500: $r5, need >= -2), episode length $e10 (need >= $EL)"; return 1; }
    st "HEALTH G30 $K 1000" "ok: reward(1000) $r10, episode length(1000) $e10 (>= $EL)"
  else for c in "$@"; do waitit $T $((${c%%:*} + 6))
      local e=$(hv $T ${c%%:*} "Mean episode length")
      nanchk $T || { hstop $T $K "it ${c%%:*}: Traceback or NaN"; return 1; }
      awk -v e=$e -v m=${c#*:} 'BEGIN {exit !(e == e + 0 && e >= m)}' || { hstop $T $K "it ${c%%:*}: episode length $e < ${c#*:}"; return 1; }
      st "HEALTH G30 $K ${c%%:*}" "ok: no Traceback / NaN; episode length $e (>= ${c#*:})"; done
    st "HEALTH G30 $K 1000" "ok (all floors)"; fi; }
waitend() { sleep 90; while alive $1; do sleep 60; done; sleep 20; }
# smkchk <log> <arm spec>: prints the missing required / present forbidden patterns; returns 0 if none
smkchk() { local L=$1 req=${2%%|*} forb=${2#*|} bad="" p
  IFS=';' read -ra R <<< "$SMK_ALL;$req"; for p in "${R[@]}"; do grep -a -q -E "$p" $L || bad="$bad missing:[$p]"; done
  IFS=';' read -ra F <<< "$forb"; for p in "${F[@]}"; do grep -a -q -E "$p" $L && bad="$bad forbidden:[$p]"; done
  [ $(grep -a -c Traceback $L) -eq 0 ] || bad="$bad traceback"; grep -a -q "Learning iteration" $L || bad="$bad no-iteration"
  echo "$bad"; [ -z "$bad" ]; }
smoke() { local T=${1}_qsmoke E=$2 K=$3 SPEC=$4
  grep -q "SMOKE_DONE G30 $K " $QS && return 0
  launch $T 20 "$E" 1; waitend $T; local L=runs/_console/$T.log
  local it=$(grep -a "Iteration time" $L | tail -10 | grep -o "[0-9.]*s" | tr -d s | awk '{s+=$1; n++} END {if (n) printf "%.2f", s / n}')
  local bad; bad=$(smkchk $L "$SPEC") || { st "FAILED G30 $K smoke" "$L:$bad"; return 1; }
  rm -rf $RUNS/*_$T; echo "$(date -Is) g30seed: deleted smoke run dir $T" >> $PL
  st "SMOKE_DONE G30 $K " "20 it ok, mean of last 10 iteration times ${it}s; $(grep -a -m1 '\[GRADNORM\]' $L | cut -c1-200)"; }
# eval lines: plain net -> LEGSHARE removed; MASK=1 -> GRAM_FF_MASK_ACTION=1 added (as training); EPRE -> extra prefix in field 5 (PANC critic)
evlines() { local K=$1 ck=$2; { $PY $SC/p1b_jobs.py dev $K $ck; $PY $SC/p1b_jobs.py tc $K $ck; } |
  if [ "${KEEPLS:-0}" = 1 ]; then cat; else sed "s/GRAM_LEGSHARE=1 //"; fi |
  awk -F'|' -v m="${MASK:-0}" -v e="${EPRE:-}" 'BEGIN {OFS="|"} {if (m == "1") $5 = "GRAM_FF_MASK_ACTION=1 " $5; if (e != "") $5 = e " " $5; print}'; }
dirof() { local d=""; until d=$(ls -d $RUNS/*_$1 2>/dev/null | tail -1); [ -n "$d" ] || ! alive $1; do sleep 30; done; echo $d; }   # 12-15 fix: was missing (g24lit3.sh line 114)
# ---------- g30seed ----------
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
  [ -n "$p" ] && kill -INT $p; echo "$(date -Is) g30seed: SIGINT $T pid ${p:-none (not running)} (own, ps -u checked): $1: $2" >> $PL; st "$1" "$2; stopped"; }
# "[MAVG] no raw context" means the plain mean was used: allowed only after the last training iteration (post-training validation, history latent)
rawok() { local L=$1 a b; a=$(grep -a -n "\[MAVG\] no raw context" $L | head -1 | cut -d: -f1); b=$(grep -a -n "Learning iteration" $L | tail -1 | cut -d: -f1)
  [ -z "$a" ] || [ "$a" -gt "${b:-0}" ]; }
# evtest <run tag> <ckpt> <out id>: one dev eval line (fa0 block, 512 robots, EPRE) on the given run, as d1_worker.sh runs ca_eval
evtest() { local RT=$1 CK=$2 ID=$3 G; local RUN=$(ls $RUNS | grep "_$RT$" | tail -1)
  until G=$(gpu_slot); [ -n "$G" ]; do sleep 30; done
  local l=$($PY $SC/p1b_jobs.py dev X $CK | grep "_fa0|" | sed "s/GRAM_LEGSHARE=1 //"); local envs="$EPRE $(echo "$l" | cut -d'|' -f5)" args=$(echo "$l" | cut -d'|' -f6)
  local KD=$I/cache/kit/g29ev; mkdir -p $KD; local LOG=logs_console/ca/$ID.log C=/data3/robotic_dog/lyy_ws/gram_compatibility
  local KIT="--/app/userConfigPath=$KD/u.json --/app/userDataPath=$KD/d --/app/userCachePath=$C/cache/kit/cache --/log/file=$KD/kit.log"
  echo "$(date -Is) g30seed: eval-line load test $ID on GPU$G (run $RUN $CK; env $envs)" >> $PL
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
queue() { local n=$1 what=$2; grep -q "QUEUED G30 $K$n " $QS && return 0
  reg $K$n $T model_$n.pt
  if [ $what = dev ]; then evlines $K$n model_$n.pt | grep "^G1W_" > tmp/g29_ev_$K$n.txt; else evlines $K$n model_$n.pt > tmp/g29_ev_$K$n.txt; fi
  evq tmp/g29_ev_$K$n.txt; st "QUEUED G30 $K$n " "$T model_$n.pt: $(wc -l < tmp/g29_ev_$K$n.txt) eval lines ($what)"; }
done_ids() { local f; for f in $(cut -d'|' -f1 $1); do [ -f $RD/$f.json ] || return 1; done; return 0; }
failed_ids() { local f; for f in $(cut -d'|' -f1 $1); do [ "$(cat $RD/.fail/$f 2>/dev/null || echo 0)" -ge 2 ] && return 0; done; return 1; }
# ---------- g30seed ----------
args() { sed "s/--max_iterations 10000/--max_iterations $1/; s/--seed 1 /--seed 2 /" tmp/pp_args.txt; }   # from scratch, seed 2
PF=tmp/G27_PRIO_none_g30   # never exists: count every priority file
case $ARM in
  phc)  T=go2w_r18phc_s2;  REF=go2w_r18phc_s1;  K=R18PHCS2;  N=10000; E="$E_PHC";  export EPRE=""; READS="5000:all 9999:all";;
  msym) T=go2w_r18msym_s2; REF=go2w_r18msym_s1; K=R18MSYMS2; N=14500; E="$E_MSYM"; READS="5000:all 7500:dev 10000:all";;
  phc23) T=go2w_r18phc23_s1; REF=go2w_r18phc_s1; K=R18PHCL; N=23500; E="${E_PHC/GRAM_SAVE_EVERY=2500/GRAM_SAVE_EVERY=500}"; export EPRE=""; READS="5000:all 10000:all 14500:all 19000:all 23499:all"
        args() { sed "s/--max_iterations 10000/--max_iterations $1/" tmp/pp_args.txt; };;   # seed 1
  msym23) T=go2w_r18msym23_s1; REF=go2w_r18msym_s1; K=R18MSYML; N=23500; E="${E_MSYM/GRAM_SAVE_EVERY=2500/GRAM_SAVE_EVERY=500}"; READS="5000:all 10000:all 14500:all 19000:all 23499:all"
        args() { sed "s/--max_iterations 10000/--max_iterations $1/" tmp/pp_args.txt; };;   # seed 1, EPRE kept (exported above)
  *) echo "arm?"; exit 1;;
esac
REFK=$(case $ARM in msym*) echo R18MSYM10000;; *) echo R18PHC9999;; esac); REFN=$(case $ARM in msym*) echo 10000;; *) echo 9999;; esac)
if [ "$MODE0" = dry ]; then
  envof() { ( export $1; env | grep "^GRAM_" | sort ); }; oldenv() { sed -n 1,80p runs/_console/$1.log | grep -a "^GRAM_" | sort; }
  oldargs() { grep -a -m1 "^cmd:" runs/_console/$1.log | sed "s/^cmd: //; s/.* -m source.train --run_name [^ ]* --logger tensorboard --device cuda:0 --headless //; s/ --kit_args.*//" | tr " " "\n"; }
  echo "== env vs $REF log (< seed 1, > new):"; diff <(oldenv $REF) <(envof "$E") && echo "   (identical)"
  echo "== args vs $REF cmd (< seed 1, > new):"; diff <(oldargs $REF) <(args $N | tr " " "\n" | grep .) && echo "   (identical)"
  echo "== run name $REF -> $T; exists already: $(ls -d $RUNS/*_$T 2>/dev/null | wc -l) run dir(s), $(ls runs/_console/$T.log 2>/dev/null | wc -l) log(s)"
  echo "== eval lines vs $REFK (all 7 fields, ids/keys/ckpt renamed): $(diff <(evlines ${K}$REFN model_$REFN.pt | sed "s/${K}$REFN/KEY/g") <(grep "^G1W_${REFK}_\|^P1TW_[a-zA-Z]*_${REFK}|" $JF | sed "s/$REFK/KEY/g") > /dev/null && echo identical || echo DIFFER) ($(evlines ${K}$REFN model_$REFN.pt | wc -l) lines)"
  for c in 100 500 1000 2500; do echo "   $REF at $c: reward $(hv $REF $c 'Mean reward'), episode length $(hv $REF $c 'Mean episode length')"; done
  echo "== slot rule now: our trainings $(ntrain), cap $(cap), reserved by g26 $(nwant), priority $(nprio) -> may launch: $( [ $(ntrain) -lt $(( $(cap) - $(nwant) - $(nprio) )) ] && echo yes || echo no)"
  exit 0; fi
if [ $ARM = msym23 ] && ! alive $T && ! grep -q "RUNNING G30 $K " $QS; then
  st "G32_START $K" "waits until go2w_r18phc_s2 has finished"
  until grep -q "TRAINED G30 R18PHCS2" $QS || ! alive go2w_r18phc_s2; do sleep 120; done; sleep 60; fi
if [ $ARM = phc23 ] && ! alive $T && ! grep -q "RUNNING G30 $K " $QS; then
  st "G31_START $K" "waits until go2w_r18panc23_s1 has finished"
  until grep -q "TRAINED G27 R18PANCL" $QS || ! alive go2w_r18panc23_s1; do sleep 120; done; sleep 60; fi
if alive $T; then st "ADOPTED G30 $K" "$T"; elif ! grep -q "RUNNING G30 $K " $QS; then launch $T $N "$E" 48; st "RUNNING G30 $K " "$T $N it from scratch seed $(case $ARM in *23) echo 1;; *) echo 2;; esac) ($REF settings; env $E)"; fi
d=$(dirof $T)
if ! grep -q "HEALTH G30 $K 2500" $QS; then
  waitit $T 506; r1=$(hv $T 100 "Mean reward"); r5=$(hv $T 500 "Mean reward")
  awk -v a=$r1 -v b=$r5 'BEGIN {exit !(a == a + 0 && b == b + 0 && b >= a + 10)}' && nanchk $T || { pstop "FAILED G30 $K health" "it 500: reward(100) $r1, reward(500) $r5 (need >= +10) or Traceback / NaN"; exit 1; }
  st "HEALTH G30 $K 500" "ok: reward(100) $r1 -> reward(500) $r5"; waitit $T 1006
  r10=$(hv $T 1000 "Mean reward"); e10=$(hv $T 1000 "Mean episode length"); b10=$(hv $REF 1000 "Mean episode length")
  awk -v b=$r5 -v c=$r10 'BEGIN {exit !(c == c + 0 && c >= b - 2)}' && nanchk $T || { pstop "FAILED G30 $K health" "it 1000: reward $r10 (500: $r5, need >= -2) or Traceback / NaN"; exit 1; }
  [ $ARM != phc ] && [ $ARM != phc23 ] && { rawok runs/_console/$T.log || { pstop "FAILED G30 $K health" "[MAVG] no raw context during training"; exit 1; }; }
  st "HEALTH G30 $K 1000" "ok: reward(1000) $r10; episode length(1000) $e10 ($REF $b10)"; waitit $T 2506
  e25=$(hv $T 2500 "Mean episode length"); b25=$(hv $REF 2500 "Mean episode length")
  if awk -v e=$e10 -v b=$b10 -v f=$e25 -v c=$b25 'BEGIN {exit !(e < b / 2 && f < c / 2)}'; then
    pstop "STOPPED G30 $K length" "episode length below half of $REF at both 1000 ($e10 < $b10 / 2) and 2500 ($e25 < $b25 / 2): stop and report"; exit 1; fi
  nanchk $T || { pstop "FAILED G30 $K health" "it 2500: Traceback / NaN"; exit 1; }
  st "HEALTH G30 $K 2500" "ok: episode length 1000 $e10 ($REF $b10), 2500 $e25 ($REF $b25)"; fi
for a in $READS; do n=${a%%:*}; grep -q "QUEUED G30 $K$n " $QS && continue
  waitck $d model_$n.pt || { st "FAILED G30 $K" "model_$n.pt not written; tb $(grep -a -c Traceback runs/_console/$T.log)"; exit 1; }
  queue $n ${a#*:}; done
if [ $ARM != msym ]; then waitend $T; st "TRAINED G30 $K" "$T"; exit 0; fi
if ! grep -q "LATE G30 $K" $QS; then
  until done_ids tmp/g29_ev_${K}7500.txt && done_ids tmp/g29_ev_${K}10000.txt; do
    if failed_ids tmp/g29_ev_${K}7500.txt || failed_ids tmp/g29_ev_${K}10000.txt; then st "FAILED G30 $K late-rule" "an eval line of 7500 / 10000 failed twice; run NOT stopped"; exit 1; fi
    alive $T || { st "FAILED G30 $K late-rule" "run ended before the 10000 reading"; exit 1; }; sleep 300; done
  msg=$($PY $SC/g29_read.py late ${K}7500 ${K}10000); rc=$?
  if [ $rc = 0 ]; then st "LATE G30 $K" "$msg"; pstop "STOPPED G30 $K prereg" "pre-registered stop at 10000 (late-start condition not met); model_10000.pt is the read point"; exit 0
  elif [ $rc = 10 ]; then st "LATE G30 $K" "$msg"
  else st "FAILED G30 $K late-rule" "g29_read.py exit $rc: $msg; run NOT stopped"; exit 1; fi; fi
waitck $d model_14499.pt || { st "FAILED G30 $K" "model_14499.pt not written"; exit 1; }
queue 14499 all; waitend $T; st "TRAINED G30 $K" "$T"
