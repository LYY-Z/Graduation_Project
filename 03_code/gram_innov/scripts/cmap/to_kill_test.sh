#!/bin/bash
# 12-14 coordinator step 1: harmless stand-in test of removing the timeout wrapper (no GPU). Same wrapper as run_wfam.sh L25 but 1m.
# Child: appends a timestamp every second for 5 min; traps INT / TERM / HUP and writes a line if any arrives.
cd /data3/robotic_dog/lyy_ws/gram_innov; D=tmp/to_kill_test; rm -rf $D; mkdir -p $D
cat > $D/child.sh <<'EOC'
#!/bin/bash
F=$1; trap 'echo "$(date +%T.%N) GOT INT" >> $F' INT; trap 'echo "$(date +%T.%N) GOT TERM" >> $F' TERM; trap 'echo "$(date +%T.%N) GOT HUP" >> $F' HUP
for i in $(seq 1 300); do echo "$(date +%T) $i" >> $F; sleep 1 & wait $!; done; echo "$(date +%T) CHILD END normal" >> $F
EOC
F=$D/out.txt; : > $F
setsid nohup timeout --signal=INT --kill-after=120 1m bash $D/child.sh $F >> $D/console.log 2>&1 < /dev/null &
sleep 3
TP=$(ps -u robotic_dog -o pid=,args= | grep "timeout --signal=INT --kill-after=120 1m bash $D/child.sh" | grep -v grep | awk '{print $1}')
CP=$(ps -u robotic_dog -o pid=,ppid=,args= | awk -v t=$TP '$2 == t {print $1}')
echo "t0 $(date +%T) timeout pid $TP child pid $CP"
ps -o pid,ppid,pgid,sid,stat,args -p $TP,$CP
sleep 7; echo "SIGKILL timeout pid $TP at $(date +%T) (timeout deadline was start + 60 s)"; kill -KILL $TP; sleep 2
ps -o pid,ppid,pgid,sid,stat,args -p $CP; ps -p $TP > /dev/null && echo "timeout still alive?!" || echo "timeout gone"
n1=$(wc -l < $F); sleep 80
echo "after +80 s ($(date +%T), past the original 1-min deadline): child alive: $(ps -p $CP > /dev/null && echo yes || echo no); lines $n1 -> $(wc -l < $F)"
ps -o pid,ppid,pgid,sid,stat,args -p $CP
echo "signal lines in file: $(grep -c GOT $F)"; echo "gaps > 2 s between consecutive lines:"; awk '{split($1,t,":"); s=t[1]*3600+t[2]*60+t[3]; if (NR>1 && s-p>2) print "gap", p, s; p=s}' $F | head
echo "console.log:"; cat $D/console.log; tail -3 $F
kill -KILL $CP; sleep 1; ps -p $CP > /dev/null && echo "child still alive?!" || echo "child stopped by our SIGKILL (cleanup; trap would catch TERM)"
