#!/bin/bash
# run_all.sh <tag> <seeds e.g. 1,2>   one-click video pipeline: select classes/models -> trajectory jobs (through the backlog eval
# runner evalq, one eval slot) -> pick episodes -> replay/render jobs (evalq) -> overlay, 3-panel videos, key-frame sheets.
# Start: setsid nohup bash tmp/g35/video/run_all.sh <tag> <seeds> > /dev/null 2>&1 < /dev/null &    Log: tmp/g35/video/<tag>/run.log
# STYLE=v2 (defence spec DESIGN_v2: rule 07_thesis/media/SELECTION_RULE.md, light grid floor, 2960x640 3-panel, CSV, stills) uses the
# stages plan|traj|pick2|replay2|post2 and writes <tag>/picks2.json, <tag>/final2/.   Example: STYLE=v2 bash run_all.sh b3 "phc:1,2,4;msym:1,2,3,4;lsc:1,2,3,4"
# Use a NEW tag for every re-run (job ids contain the tag; finished ids are never run again). STAGE=plan|traj|pick|replay|post runs one stage.
set -u; TAG=$1; SEEDS=$2; STAGE=${STAGE:-all}
I=/path/to/ws/gram_innov; V=$I/tmp/g35/video; Q=$I/tmp/g35/evalq; PY=/path/to/ws/gram_compatibility/envs/gram_py311_env/bin/python
D=$V/$TAG; mkdir -p $D; cd $I
log() { echo "$(date -Is) $*" >> $D/run.log; }
waitjobs() { local f=$1 left bad id; while true; do left=0; bad=0
    for id in $(cut -d'|' -f1 $f); do [ -f $Q/out/$id.json ] && continue; [ "$(cat $Q/fail/$id 2>/dev/null || echo 0)" -ge 2 ] && { bad=$((bad+1)); continue; }; left=$((left+1)); done
    [ $left = 0 ] && break; sleep 30; done; [ $bad = 0 ]; }
py() { OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 PYTHONNOUSERSITE=1 nice -n 19 $PY -u $V/vidpipe.py "$@" >> $D/run.log 2>&1; }
STYLE=${STYLE:-v1}; X=""; [ $STYLE = v2 ] && X=2
st() { [ $STAGE = all ] || [ $STAGE = $1 ]; }
if st plan; then log "plan (seeds $SEEDS)"; py plan $TAG $SEEDS || { log "plan FAILED"; exit 1; }; fi
if st traj; then log "add trajectory jobs: $(bash $Q/evalq.sh add $D/jobs_traj.txt | tr '\n' ' ')"; waitjobs $D/jobs_traj.txt || { log "a trajectory job failed twice"; exit 2; }; log "trajectory jobs done"; fi
if st pick$X; then py pick$X $TAG || { log "pick FAILED"; exit 3; }; log "pick done"; fi
if st replay$X; then log "add replay jobs: $(bash $Q/evalq.sh add $D/jobs_replay$X.txt | tr '\n' ' ')"; waitjobs $D/jobs_replay$X.txt || { log "a replay job failed twice"; exit 4; }; log "replay jobs done"; fi
if st post$X; then py post$X $TAG || { log "post FAILED"; exit 5; }; log "post done: $D/final$X"; fi
