#!/bin/bash
# 12-14 coordinator step A: stand-in (no GPU), wrapper as run_wfam.sh L25 with 1m: SIGSTOP wrapper -> 20 s -> SIGKILL the stopped wrapper.
# Pass = child keeps writing, no GOT lines, no gap > 2 s, parent 1, alive past deadline + kill-after (start + 190 s), sibling no signal.
cd /data3/robotic_dog/lyy_ws/gram_innov; D=tmp/to_stopkill_test; rm -rf $D; mkdir -p $D
cat > $D/child.sh <<'EOC'
#!/bin/bash
F=$1; N=$2
( trap 'echo "$(date +%T) SIB GOT INT" >> $F.sib' INT; trap 'echo "$(date +%T) SIB GOT TERM" >> $F.sib' TERM; for j in $(seq 1 400); do sleep 1; done; echo "$(date +%T) SIB END" >> $F.sib ) &
trap 'echo "$(date +%T) GOT INT" >> $F' INT; trap 'echo "$(date +%T) GOT TERM" >> $F' TERM; trap 'echo "$(date +%T) GOT HUP" >> $F' HUP
for i in $(seq 1 $N); do echo "$(date +%T) $i" >> $F; sleep 1 & wait $!; done; echo "$(date +%T) CHILD END normal" >> $F
EOC
ps1() { ps -o pid,ppid,pgid,sid,stat,args -p $1 2>/dev/null | sed 's/^/    /'; }
F=$D/out.txt; : > $F; : > $F.sib
setsid nohup timeout --signal=INT --kill-after=120 1m bash $D/child.sh $F 400 >> $D/console.log 2>&1 < /dev/null &
TP=$!; sleep 3; CP=$(ps -u robotic_dog -o pid=,ppid= | awk -v t=$TP '$2 == t {print $1}')
echo "t0 $(date +%T): timeout pid $TP, child pid $CP"; ps1 $TP,$CP
kill -STOP $TP; echo "SIGSTOP $TP at $(date +%T)"; ps1 $TP
sleep 20; echo "after 20 s: lines $(grep -c . $F)"; kill -KILL $TP; echo "SIGKILL stopped wrapper $TP at $(date +%T)"; sleep 2
echo "wrapper gone: $(ps -p $TP > /dev/null && echo no || echo yes)"; ps1 $CP
sleep 165; echo "at $(date +%T) (start + ~193 s, past 60 s + 120 s): child alive $(ps -p $CP > /dev/null && echo yes || echo no)"; ps1 $CP
ng=$(grep -c GOT $F); gaps=$(awk '{split($1,t,":"); s=t[1]*3600+t[2]*60+t[3]; if (NR>1 && s-p>2) n++; p=s} END {print n+0}' $F)
sibsig=$(grep -c GOT $F.sib); pp=$(ps -o ppid= -p $CP | tr -d ' ')
echo "lines $(grep -c . $F); GOT lines $ng; gaps>2s $gaps; parent $pp; sibling GOT lines $sibsig; sibling alive $(ps -u robotic_dog -o args= | grep -v grep | grep -c "child.sh $F")"
[ "$ng" = 0 ] && [ "$gaps" = 0 ] && [ "$pp" = 1 ] && [ "$sibsig" = 0 ] && ps -p $CP > /dev/null && echo "STOPKILL PASS" || echo "STOPKILL FAIL"
tail -2 $F
for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep "child.sh $F" | awk '{print $1}'); do kill -KILL $p; done
sleep 1; echo "left: $(ps -u robotic_dog -o args= | grep -v grep | grep -c "to_stopkill_test/child.sh")"
