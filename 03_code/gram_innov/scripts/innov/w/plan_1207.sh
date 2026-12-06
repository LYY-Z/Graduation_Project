#!/bin/bash
# plan_1207.sh  (12-07 ~01:00; coordinator decisions: GPU1 = slow lane because of another user's CARLA, GPU0 = critical lane)
# Runs unattended (setsid nohup). Steps:
#  1. wait until M0 s2 (go2w_dr_nofault_s2, GPU0) is no longer running (or 07:30 at the latest; M0 s3's own 16 h timeout is ~07:59)
#  2. GPU0 policy for the guard: at most 1 cm eval worker, no robot_lab eval (recording is paused by the guard while a GPU is hot)
#  3. K1 s2b: restart the GRAM adaptation phase of K1 s2 from its model_10000.pt on GPU0 (run go2w_gram_nofault_s2b; only if the
#     12-07 smoke flag scripts/cmap/plan1207_s2b_ok exists); the original K1 s2 keeps running on GPU1
#  4. M0 s3: end the paused original (its training slot first, so nothing restarts it from scratch), resume from model_5000.pt on GPU0
#     under the same run name (workers take the newest *_go2w_dr_nofault_s3 directory)
#  5. loop every 5 min until done:
#     - GPU1 slow lane: low-priority items (rl_rough_s2 training, robot_lab eval worker r1) run only while the original K1 s2 is
#       <= 2.5x its baseline (4.1 s) for 3 checks; paused again if > 3x for 2 checks (>= 30 min between toggles)
#     - whichever of K1 s2 / K1 s2b reaches model_14999.pt first is used for P2: cm_models.txt line M1s2 switched to s2b if s2b wins;
#       the loser is ended (its slot first) and its cm_train.txt line commented out so no slot restarts it
# Every signal goes to logs_console/PAUSED_FOR_USER.txt; progress to logs_console/plan_1207.log; TRAIN_* lines to cmap_status.log.
# Stop: touch results/cmap/STOP_PLAN1207 (already started trainings keep running).
set -u
I=/data3/robotic_dog/lyy_ws/gram_innov; C=/data3/robotic_dog/lyy_ws/gram_compatibility; PY=$C/envs/lyy_gram_smoke_py311/bin/python
L=$I/logs_console/PAUSED_FOR_USER.txt; ST=$I/logs_console/cmap_status.log; PL=$I/logs_console/plan_1207.log
RUNS=$I/runs/unitree_go2w_custom; TL=$I/scripts/cmap/cm_train.txt; POL=$I/logs_console/gpu_guard_policy.txt
MOD=$I/scripts/cmap/cm_models.txt; LK=$I/results/cmap/.tlock; STOPF=$I/results/cmap/STOP_PLAN1207
S2DIR=2026-12-06_11-59-27_go2w_gram_nofault_s2; S3DIR=2026-12-06_15-59-34_go2w_dr_nofault_s3
BASE=4.1
export CONDA_PKGS_DIRS=$C/cache/conda PIP_CACHE_DIR=$C/cache/pip XDG_CACHE_HOME=$C/cache/xdg
export CUDA_CACHE_PATH=$C/cache/cuda __GL_SHADER_DISK_CACHE_PATH=$C/cache/shaders
export TMPDIR=$I/tmp PYTHONNOUSERSITE=1 PYTHONPYCACHEPREFIX=$C/cache/pycache
export ISAACSIM_ACCEPT_EULA=Y OMNI_KIT_ACCEPT_EULA=YES WANDB_MODE=disabled
export OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 OPENBLAS_NUM_THREADS=8
unset PYTHONPATH PYTHONHOME
log(){ echo "$(date +%F_%T) $*" >> $PL; }
cmdof(){ tr '\0' ' ' < /proc/$1/cmdline 2>/dev/null | cut -c1-110; }
ours(){ [ "$(ps -o user= -p $1 2>/dev/null)" = robotic_dog ] || return 1
        case "$(cmdof $1)" in *lyy_ws*|*scripts/cmap/*) return 0;; esac; return 1; }
sigp(){ local s=$1 why=$2; shift 2; for p in "$@"; do
          if ours $p; then local c; c=$(cmdof $p); kill -$s $p 2>/dev/null && echo "$(date +%F_%T) SIG$s $p [plan_1207: $why] $c" >> $L; fi; done; }
pids_args(){ ps -u robotic_dog -o pid=,args= | grep -v grep | grep -F -- "$1" | awk '{print $1}'; }
running(){ ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
itcur(){ grep -a "Iteration time" $I/runs/_console/$1.log 2>/dev/null | tail -5 | awk '{s+=$3} END{if(NR) printf "%.1f", s/NR; else print 0}'; }
fge(){ awk -v a="$1" -v b="$2" 'BEGIN{exit !(a>=b)}'; }

end_training(){ # $1 = run name, $2 = why. Ends its cm_train slot first (lock pid + children), then the trainer (INT, CONT, KILL after 180 s)
  local tag=$1 why=$2 sp kids tp
  sed -i "s/^$tag|/#plan1207 $tag|/" $TL
  sp=$(cat $LK/$tag/pid 2>/dev/null || echo)
  if [ -n "$sp" ] && ours $sp; then
    kids=$(ps -o pid=,args= --ppid $sp | grep cm_train.sh | awk '{print $1}')
    sigp TERM "$why: its cm_train slot, so it is not restarted" $sp $kids
  fi
  mkdir -p $LK/$tag; echo $$ > $LK/$tag/pid
  for tp in $(pids_args "--run_name $tag "); do
    case "$(cmdof $tp)" in *python*source.train*) sigp INT "$why" $tp; kill -CONT $tp 2>/dev/null;; esac
  done
  for k in $(seq 36); do running $tag || break; sleep 5; done
  if running $tag; then for tp in $(pids_args "--run_name $tag "); do sigp KILL "$why (INT did not end it in 180 s)" $tp; done; fi
  echo "NOTE $(date +%m-%d_%H:%M) plan_1207 ended $tag ($why)" >> $ST; log "ended $tag ($why)"
}

launch(){ # $1 tag  $2 timeout h  $3 gpu  $4 args
  local tag=$1 hours=$2 gpu=$3 args=$4 KD LOG
  KD=$I/cache/kit/${tag}_r; mkdir -p $KD $LK/$tag; echo $$ > $LK/$tag/pid
  KIT="--/app/userConfigPath=$KD/user.config.json --/app/userDataPath=$KD/data --/app/userCachePath=$C/cache/kit/cache --/log/file=$KD/kit.log"
  LOG=$I/runs/_console/$tag.log
  echo "start: $(date -Is) gpu: $gpu plan_1207 cmd: source.train --run_name $tag $args" >> $LOG
  echo "TRAIN_START $tag gpu$gpu plan_1207 $(date +%m-%d_%H:%M) timeout=${hours}h ($args)" >> $ST
  ( cd $I/code/gram_go2w; export CUDA_VISIBLE_DEVICES=$gpu
    timeout --signal=INT --kill-after=120 ${hours}h $PY -u -m source.train --run_name $tag --logger tensorboard --device cuda:0 \
      --headless --task Isaac-Velocity-Custom-Unitree-Go2W-v0 --id_context default --num_envs 4096 $args --kit_args "$KIT" >> $LOG 2>&1 < /dev/null
    echo "TRAIN_END $tag gpu$gpu plan_1207 $(date +%m-%d_%H:%M) exit=$?" >> $ST ) &
  log "launched $tag on gpu$gpu: $args"
}

lowprio_pids(){ # GPU1 low-priority process trees: rl_rough_s2 training slot + robot_lab eval worker r1 (loops and their current job)
  local r
  r="$(pids_args 'rl_train.sh 1 rt1') $(pids_args '--run_name rl_rough_s2 ') $(pids_args 'rl_worker.sh 1 r1')"
  for p in $(pids_args 'rl_worker.sh 1 r1'); do r="$r $(ps -o pid= --ppid $p) $(for q in $(ps -o pid= --ppid $p); do ps -o pid= --ppid $q; done)"; done
  echo $r
}

log "start pid=$$"
# ---- 1. wait for M0 s2
while running go2w_dr_nofault_s2; do
  [ -f $STOPF ] && { log "stop file"; exit 0; }
  [ "$(date +%H%M)" -ge 0730 ] && [ "$(date +%H%M)" -lt 1200 ] && { log "07:30 reached, M0 s2 still running: proceeding anyway"; break; }
  sleep 60
done
log "M0 s2 no longer running (or 07:30): switching GPU0 plan"
# ---- 2. GPU0 policy
grep -q "^maxcm 0 " $POL 2>/dev/null || echo "maxcm 0 1" >> $POL
grep -q "^norl 0" $POL 2>/dev/null || echo "norl 0" >> $POL
log "guard policy: $(tr '\n' ';' < $POL)"
# ---- 3. K1 s2b
S2B=0
if [ -f $I/scripts/cmap/plan1207_s2b_ok ] && [ -f $RUNS/$S2DIR/model_10000.pt ] && [ ! -f $RUNS/$S2DIR/model_14999.pt ]; then
  launch go2w_gram_nofault_s2b 20 0 "--alg_name gram --seed 2 --load_run $S2DIR --checkpoint model_10000.pt --max_iterations 0"; S2B=1
  sleep 120
else log "K1 s2b not started (smoke flag missing, or no model_10000, or s2 already finished)"; fi
# ---- 4. M0 s3
if [ ! -f "$(ls -d $RUNS/*_go2w_dr_nofault_s3 | tail -1)/model_9999.pt" ]; then
  end_training go2w_dr_nofault_s3 "M0 s3 paused on slow GPU1; resume from model_5000.pt on GPU0"
  if [ -f $RUNS/$S3DIR/model_5000.pt ]; then
    launch go2w_dr_nofault_s3 16 0 "--alg_name domain_rand --seed 3 --load_run $S3DIR --checkpoint model_5000.pt --max_iterations 5000"
  else log "FAILED: no model_5000.pt for M0 s3"; echo "TRAIN_FAILED go2w_dr_nofault_s3 plan_1207 no model_5000.pt" >> $ST; fi
fi
# ---- 5. loop
LP=paused; ok=0; bad=0; last=0; DEC=""
while true; do
  [ -f $STOPF ] && { log "stop file"; exit 0; }
  now=$(date +%s)
  # GPU1 slow lane
  if running go2w_gram_nofault_s2; then cur=$(itcur go2w_gram_nofault_s2); else cur=0; fi
  if fge "$(awk -v b=$BASE 'BEGIN{print 2.5*b}')" "$cur"; then ok=$((ok+1)); bad=0; else ok=0; fi
  if fge "$cur" "$(awk -v b=$BASE 'BEGIN{print 3*b}')"; then bad=$((bad+1)); fi
  if [ $LP = paused ] && [ $ok -ge 3 ] && [ $((now-last)) -ge 1800 ]; then
    sigp CONT "GPU1 K1 s2 at ${cur}s <= 2.5x ${BASE}s: low-priority items may run" $(lowprio_pids); LP=running; last=$now; bad=0
  elif [ $LP = running ] && [ $bad -ge 2 ] && [ $((now-last)) -ge 1800 ]; then
    sigp STOP "GPU1 K1 s2 at ${cur}s > 3x ${BASE}s: pause low-priority items" $(lowprio_pids); LP=paused; last=$now; ok=0
  fi
  # K1 s2 winner
  B=$(ls -d $RUNS/*_go2w_gram_nofault_s2b 2>/dev/null | tail -1)
  if [ -z "$DEC" ]; then
    if [ -f $RUNS/$S2DIR/model_14999.pt ]; then
      DEC=orig; log "K1 s2 original finished first: P2 uses $S2DIR"
      echo "NOTE $(date +%m-%d_%H:%M) P2 M1s2 = original go2w_gram_nofault_s2" >> $ST
      [ $S2B = 1 ] && running go2w_gram_nofault_s2b && { for tp in $(pids_args "--run_name go2w_gram_nofault_s2b "); do case "$(cmdof $tp)" in *python*) sigp INT "original K1 s2 finished first; s2b not needed" $tp;; esac; done; }
    elif [ -n "$B" ] && [ -f $B/model_14999.pt ]; then
      DEC=s2b; cp $MOD $MOD.bak_plan1207
      sed -i 's/^M1s2|go2w_gram_nofault_s2|/M1s2|go2w_gram_nofault_s2b|/' $MOD
      log "K1 s2b finished first: cm_models.txt M1s2 -> go2w_gram_nofault_s2b ($(basename $B))"
      echo "NOTE $(date +%m-%d_%H:%M) P2 M1s2 = go2w_gram_nofault_s2b (adaptation phase restarted from s2 model_10000.pt on GPU0)" >> $ST
      end_training go2w_gram_nofault_s2 "K1 s2b finished first; original no longer needed"
    fi
  fi
  if [ -n "$DEC" ] && ! running go2w_dr_nofault_s3 && ! running go2w_gram_nofault_s2b; then
    if [ $LP = paused ]; then sigp CONT "plan_1207 done: GPU1 low-priority items released" $(lowprio_pids); fi
    log "done (P2 K1 s2 = $DEC)"; exit 0
  fi
  sleep 300
done
