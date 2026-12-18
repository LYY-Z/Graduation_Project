#!/bin/bash
# 12-14 coordinator step B: remove the 8 h timeout wrapper of ONE running training, two-step (SIGSTOP -> 3 min check -> SIGKILL -> 5 min check).
# Usage: wrap_op.sh <run tag e.g. go2w_r18lsc_s1> <ckpt step, 500 or 2500>. Signals go only to the wrapper pid (never to a group).
# Rule: SIGCONT only inside the 3-min observation window (anomaly), never later.
set -u
cd /data3/robotic_dog/lyy_ws/gram_innov; T=$1; STEP=$2; PL=logs_console/PAUSED_FOR_USER.txt; L=runs/_console/$T.log
log() { echo "$(date -Is) wrap_op $T: $*" | tee -a $PL; }
itn() { grep -a "Learning iteration" $L | tail -1 | sed 's/.*iteration \([0-9]*\)\/.*/\1/'; }
gpu_has() { nvidia-smi --query-compute-apps=pid --format=csv,noheader 2>/dev/null | grep -qw $1 && echo yes || echo no; }
WP=$(ps -u robotic_dog -o pid=,args= | grep -v grep | grep "^ *[0-9]* timeout --signal=INT --kill-after=120 [0-9]*h .*--run_name $T " | awk '{print $1}')
[ $(echo "$WP" | grep -c .) = 1 ] || { log "ABORT: wrapper pid not unique: '$WP'"; exit 1; }
KIDS=$(ps -u robotic_dog -o pid=,ppid= | awk -v w=$WP '$2 == w {print $1}')
[ $(echo "$KIDS" | grep -c .) = 1 ] || { log "ABORT: wrapper $WP children not exactly one: '$KIDS'"; exit 1; }
PP=$KIDS; PA=$(ps -o args= -p $PP)
echo "$PA" | grep -q "lyy_gram_smoke_py311/bin/python -u -m source.train --run_name $T " || { log "ABORT: child $PP is not the training: $PA"; exit 1; }
D=$(ls -d runs/unitree_go2w_custom/*_$T | tail -1)
log "verified: wrapper $WP ($(ps -o args= -p $WP | cut -c1-60)), only child $PP = training ($T); run dir $D; it $(itn); last ckpt $(ls -t $D/model_*.pt | head -1 | xargs basename) $(stat -c %y $(ls -t $D/model_*.pt | head -1) | cut -c12-19); GPU list has pid: $(gpu_has $PP)"
# timing: wait for the next model_<k*STEP>.pt, then act within 2 min
c0=$(ls -t $D/model_*.pt | head -1); i0=$(itn); nx=$(( (i0 / STEP + 1) * STEP )); log "waiting for model_$nx.pt (it now $i0)"
while [ ! -f $D/model_$nx.pt ]; do sleep 10; ps -p $PP > /dev/null || { log "ABORT: training gone while waiting"; exit 1; }; done; sleep 15
log "model_$nx.pt written $(stat -c %y $D/model_$nx.pt | cut -c12-19); it $(itn)"
s0=$(stat -c %s $L); i1=$(itn); kill -STOP $WP; log "SIGSTOP wrapper $WP; stat $(ps -o stat= -p $WP); it $i1"
sleep 180
i2=$(itn); s2=$(stat -c %s $L); g=$(gpu_has $PP); st=$(ps -o stat= -p $WP 2>/dev/null)
if ! ps -p $PP > /dev/null || [ "$i2" -le "$i1" ] || [ "$s2" -le "$s0" ] || [[ "$st" != T* ]]; then
  kill -CONT $WP; log "ANOMALY in 3-min window (training alive $(ps -p $PP > /dev/null && echo yes || echo no), it $i1 -> $i2, log $s0 -> $s2, wrapper stat '$st', gpu $g) -> SIGCONT wrapper $WP (restored); stop and report"; exit 2; fi
log "3-min check ok: it $i1 -> $i2, log bytes $s0 -> $s2, wrapper stat $st, GPU list has pid: $g"
kill -KILL $WP; sleep 3; log "SIGKILL wrapper $WP; wrapper gone: $(ps -p $WP > /dev/null && echo no || echo yes); training parent now $(ps -o ppid= -p $PP | tr -d ' ')"
i3=$(itn); s3=$(stat -c %s $L); sleep 300
i4=$(itn); s4=$(stat -c %s $L); pp=$(ps -o ppid= -p $PP | tr -d ' '); nrn=$(ps -u robotic_dog -o args= | grep -v grep | grep -c -- "--run_name $T ")
ok=1; ps -p $PP > /dev/null || ok=0; [ "$pp" = 1 ] || ok=0; [ "$i4" -gt "$i3" ] || ok=0; [ "$s4" -gt "$s3" ] || ok=0; [ "$nrn" = 1 ] || ok=0
log "5-min check after KILL: training alive $(ps -p $PP > /dev/null && echo yes || echo no), parent $pp, it $i3 -> $i4, log bytes $s3 -> $s4, ps lines with '--run_name $T ': $nrn, GPU list has pid: $(gpu_has $PP) -> $([ $ok = 1 ] && echo OK || echo NOT OK)"
[ $ok = 1 ] && exit 0 || exit 3
