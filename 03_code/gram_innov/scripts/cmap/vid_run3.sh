#!/bin/bash
# vid_run3.sh (12-14 19:3x, coordinator: the eval worker kept re-taking the slot first): as vid_run2.sh, plus while this runner has
#   VID jobs left it sets results/ca/P1HOLD (+ marker results/ca/P1HOLD.vid) so the D1 eval workers claim no new job (they finish the
#   running one); this runner ignores a P1HOLD that carries its own marker; both files are removed at exit (trap), incl. errors.
#   Training launches do not depend on P1HOLD (they only wait for a GPU slot), so trainings are unchanged.
# vid_run2.sh (12-14 19:0x, coordinator: VIDEOS FIRST): as vid_run.sh but VID jobs go AHEAD of pending eval read points (no pending-eval
#   wait; polls the slot every 5 s, the eval workers every 50-70 s). Trainings still first: waits while results/ca/P1HOLD exists, <= 2 of ours per GPU.
#   After each job: its npz is compared with the dev npz of the same devline (results/ca/<devline>.npz); STATUS gets SAME/DIFF.
# v1 header: 12-14 videos (coordinator; user request): runs ca_eval_vid.py jobs ONE AT A TIME in an eval slot, never ahead of read points.
# Why not VID_ lines in ca_jobs_d1c.txt: the eval workers hard-code `-m source.ca_eval` (ca_worker.sh / d1_worker2.sh), and
# ca_eval.py must not be patched; so this runner applies the same rules as d1_worker2.sh itself:
#   before each job: wait while any eval line in ca_jobs_d1c.txt is pending (no results/ca/<id>.json), except the class-9 lines
#   P1TW_*_R18LSC2500 (read points first), while results/ca/P1HOLD exists, and until a GPU has < 2 of our GPU processes
#   (same ours() count and the same per-GPU flock results/ca/.slot_gpu<g> as d1_worker2.sh, released 45 s after start).
# Job file line: id|model(cm_models key)|devline id (env vars + num_envs copied from ca_jobs_d1c.txt)|extra env (space separated)|module
#   module = ca_eval_vid (default) or ca_eval (equality test only). Output results/vid/<id>.json/.npz (+ <id>_frames/), log logs_console/vid/<id>.log.
# Usage: vid_run.sh <jobfile> [dry]
set -u
JOBS=$1; DRY=${2:-}
I=/data3/robotic_dog/lyy_ws/gram_innov; C=/data3/robotic_dog/lyy_ws/gram_compatibility; PY=$C/envs/lyy_gram_smoke_py311/bin/python
JF=$I/scripts/cmap/ca_jobs_d1c.txt; RD=$I/results/vid; LD=$I/logs_console/vid; ST=$RD/STATUS; PL=$I/logs_console/PAUSED_FOR_USER.txt
RUNS=$I/runs/unitree_go2w_custom; mkdir -p $RD $LD
HF=$I/results/ca/P1HOLD; HM=$I/results/ca/P1HOLD.vid
if [ -z "$DRY" ]; then
  if [ -f $HF ] && [ ! -f $HM ]; then echo "$(date -Is) VID: P1HOLD already set by another controller; not taking it over" >> $ST; else
    touch $HM $HF; echo "$(date -Is) executor: vid_run3 set P1HOLD (+P1HOLD.vid) so the D1 eval workers take no new job until the video list is done (videos first; running eval not killed)" >> $PL; fi
  trap '[ -f $HM ] && { rm -f $HM $HF; echo "$(date -Is) executor: vid_run3 removed its P1HOLD (video list finished or runner stopped)" >> $PL; }' EXIT
fi
ours() { local n=0 p; for p in $(ps -u robotic_dog -o pid=,args= | awk '$2 ~ /lyy_gram_smoke_py311\/bin\/python$/ && /source\.train|source\.ca_eval|ca_rl_eval/ {print $1}'); do
    tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -qx "CUDA_VISIBLE_DEVICES=$1" && n=$((n+1)); done; echo $n; }
pend() { local n=0 id; for id in $(cut -d'|' -f1 $JF); do [ -f $I/results/ca/$id.json ] && continue; case "$id" in P1TW_*_R18LSC2500) continue;; esac; n=$((n+1)); done; echo $n; }
while IFS='|' read -r id model dl extra mod; do
  [ -z "$id" ] && continue; case "$id" in \#*) continue;; esac
  mod=${mod:-ca_eval_vid}; out=$RD/$id
  [ -f $out.json ] && { echo "SKIP $id (done)"; continue; }
  L=$(grep "^$dl|" $JF); [ -z "$L" ] && { echo "NO DEVLINE $dl"; exit 1; }
  IFS='|' read -r _i _k _m ne envs args modes <<< "$L"
  l=$(grep "^$model|" $I/scripts/cmap/cm_models.txt); IFS='|' read -r _k suf ALG _mm ck <<< "$l"; RUN=$(ls $RUNS | grep "_${suf}$" | tail -1)
  [ "$args" = "--checkpoint $ck" ] || { echo "checkpoint mismatch: devline '$args' vs model $ck"; exit 1; }
  CA=""; case "$extra" in *W_FRAME_ENVS=*) CA="--enable_cameras";; esac
  if [ -n "$DRY" ]; then echo "DRY $id: module $mod run $RUN $args num_envs $ne modes $modes"; echo "    env: $envs $extra"; echo "    extra cli: $CA"; continue; fi
  w=0; while true; do
    G=""; if [ ! -f $HF ] || [ -f $HM ]; then
      for g in 1 0; do exec 9>$I/results/ca/.slot_gpu$g; flock 9; [ $(ours $g) -lt 2 ] && { G=$g; break; }; flock -u 9; exec 9>&-; done; fi
    [ -n "$G" ] && break
    [ $w = 0 ] && echo "$(date -Is) VID waits before $id (pending read-point evals $(pend), ours gpu0 $(ours 0) gpu1 $(ours 1))" >> $ST; w=1; sleep 5; done
  KD=$I/cache/kit/vid; mkdir -p $KD; LOG=$LD/$id.log; t0=$(date +%s)
  echo "$(date -Is) executor: VID start $id on GPU $G (module $mod; eval slot; read points first) -- user-requested group-meeting videos" >> $PL
  echo "$(date -Is) START $id gpu$G" >> $ST
  ( sleep 45; flock -u 9 ) &
  ( exec 9>&-; export CONDA_PKGS_DIRS=$C/cache/conda XDG_CACHE_HOME=$C/cache/xdg CUDA_CACHE_PATH=$C/cache/cuda __GL_SHADER_DISK_CACHE_PATH=$C/cache/shaders
    export TMPDIR=$I/tmp PYTHONNOUSERSITE=1 PYTHONPYCACHEPREFIX=$C/cache/pycache ISAACSIM_ACCEPT_EULA=Y OMNI_KIT_ACCEPT_EULA=YES WANDB_MODE=disabled OMP_NUM_THREADS=8 CUDA_VISIBLE_DEVICES=$G
    unset PYTHONPATH PYTHONHOME
    cd $I/code/gram_w; for e in $envs $extra; do export "$e"; done; export W_OUT=$out W_MODES=$modes W_FRAME_DIR=${out}_frames
    KIT="--/app/userConfigPath=$KD/u.json --/app/userDataPath=$KD/d --/app/userCachePath=$C/cache/kit/cache --/log/file=$KD/kit.log"
    timeout --signal=INT --kill-after=60 100m nice -n 5 $PY -u -m source.$mod --task Isaac-Velocity-Custom-Unitree-Go2W-v0 --alg_name $ALG \
      --id_context default --load_run "$RUN" --run_name vid --logger tensorboard --device cuda:0 --headless --seed 1 \
      --num_envs $ne $args $CA --kit_args "$KIT" > $LOG 2>&1 < /dev/null )
  ex=$?; exec 9>&-; dt=$(( $(date +%s) - t0 ))
  r=$([ -f $out.json ] && echo OK || echo FAILED)
  echo "$(date -Is) $r $id exit=$ex ${dt}s gpu$G frames=$(ls ${out}_frames 2>/dev/null | grep -c '^dep_e') tb=$(grep -c Traceback $LOG)" >> $ST
  echo "$(date -Is) executor: VID end $id ($r, ${dt}s)" >> $PL
  [ $r = OK ] && echo "$(date -Is) CMP $id vs $dl: $(cd $I; $PY scripts/cmap/vid_cmp.py $out.npz results/ca/$dl.npz 2>&1 | tail -1)" >> $ST
  [ $r = FAILED ] && exit 1
done < $JOBS
echo "$(date -Is) VID_DONE $JOBS" >> $ST
