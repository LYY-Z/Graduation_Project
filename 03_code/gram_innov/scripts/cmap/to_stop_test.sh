#!/bin/bash
# 12-14 coordinator (reviewer): stand-in test of SIGSTOP on the timeout wrapper (no GPU). Wrapper exactly as run_wfam.sh L25 but 1m.
# child.sh <file> <seconds>: writes "time i" every second, traps INT / TERM / HUP (logs "GOT X"); starts a sibling in the same process
# group that lives 400 s and logs any INT / TERM it gets to <file>.sib (to see whether timeout signals the group after the child ended).
# A: STOP at 5 s; check at 190 s (past 60 s deadline + 120 s kill-after); child ends by itself at ~200 s -> zombie? args in ps?;
#    then SIGCONT -> timeout exit code, sibling signals.   B: STOP at 5 s; SIGCONT at 75 s (past deadline, child alive) -> what happens.
cd /data3/robotic_dog/lyy_ws/gram_innov; D=tmp/to_stop_test; rm -rf $D; mkdir -p $D
cat > $D/child.sh <<'EOC'
#!/bin/bash
F=$1; N=$2
( trap 'echo "$(date +%T) SIB GOT INT" >> $F.sib' INT; trap 'echo "$(date +%T) SIB GOT TERM" >> $F.sib' TERM; for j in $(seq 1 400); do sleep 1; done; echo "$(date +%T) SIB END" >> $F.sib ) &
trap 'echo "$(date +%T) GOT INT" >> $F' INT; trap 'echo "$(date +%T) GOT TERM" >> $F' TERM; trap 'echo "$(date +%T) GOT HUP" >> $F' HUP
for i in $(seq 1 $N); do echo "$(date +%T) $i" >> $F; sleep 1 & wait $!; done; echo "$(date +%T) CHILD END normal" >> $F
EOC
ps1() { ps -o pid,ppid,pgid,sid,stat,args -p $1 2>/dev/null | sed 's/^/    /'; }
for X in A B; do : > $D/$X.txt; : > $D/$X.txt.sib
  setsid nohup timeout --signal=INT --kill-after=120 1m bash $D/child.sh $D/$X.txt 200 >> $D/$X.console 2>&1 < /dev/null &
  eval TP$X=$!; done
sleep 3
for X in A B; do eval tp=\$TP$X; eval CP$X=$(ps -u robotic_dog -o pid=,ppid= | awk -v t=$tp '$2 == t {print $1}'); eval cp=\$CP$X
  echo "$X t0 $(date +%T): timeout pid $tp, child pid $cp"; ps1 $tp,$cp; done
sleep 2; for X in A B; do eval tp=\$TP$X; kill -STOP $tp; echo "$X SIGSTOP timeout $tp at $(date +%T)"; ps1 $tp; done
sleep 20; for X in A B; do echo "(1) $X +20 s after STOP: lines $(grep -c . $D/$X.txt), last '$(tail -1 $D/$X.txt)'"; done
sleep 48   # ~75 s from start
echo "B: $(date +%T) past the 60 s deadline, child alive: $(ps -p $CPB > /dev/null && echo yes || echo no); SIGCONT timeout $TPB"
kill -CONT $TPB; sleep 5
echo "(5) B +5 s after SIGCONT: timeout alive $(ps -p $TPB > /dev/null && echo yes || echo no); child alive $(ps -p $CPB > /dev/null && echo yes || echo no)"
echo "    B signal lines: $(grep GOT $D/B.txt | tr '\n' ';') sibling: $(cat $D/B.txt.sib | tr '\n' ';')"
sleep 108  # ~190 s from start
echo "(2) A $(date +%T) (start + ~190 s, past deadline + kill-after): child alive $(ps -p $CPA > /dev/null && echo yes || echo no); lines $(grep -c . $D/A.txt); GOT lines: $(grep -c GOT $D/A.txt)"
ps1 $TPA,$CPA
echo "(5 cont.) B at ~190 s: timeout alive $(ps -p $TPB > /dev/null && echo yes || echo no); child alive $(ps -p $CPB > /dev/null && echo yes || echo no); B GOT: $(grep GOT $D/B.txt | tr '\n' ';'); B last '$(tail -1 $D/B.txt)'; sib: $(cat $D/B.txt.sib | tr '\n' ';')"
if ps -p $TPB > /dev/null; then :; else wait $TPB; echo "    B timeout exit code $?"; fi
until grep -q "CHILD END" $D/A.txt; do sleep 2; done; sleep 3
echo "(3) A child ended by itself at $(grep 'CHILD END' $D/A.txt | cut -c1-8); child pid $CPA in ps:"; ps1 $CPA
echo "    ps -u args matching 'child.sh $D/A.txt': $(ps -u robotic_dog -o pid=,stat=,args= | grep -v grep | grep -c "child.sh $D/A.txt")"; ps -u robotic_dog -o pid=,stat=,args= | grep -v grep | grep "child.sh $D/A.txt" | sed 's/^/    /'
kill -CONT $TPA; wait $TPA; rc=$?; sleep 2
echo "(4) A SIGCONT after child ended: timeout exit code $rc; timeout alive $(ps -p $TPA > /dev/null && echo yes || echo no); A GOT lines $(grep -c GOT $D/A.txt); sibling: $(cat $D/A.txt.sib | tr '\n' ';')"
echo "    zombie gone: $(ps -p $CPA > /dev/null && echo no || echo yes)"
# cleanup: our own stand-ins only (pids recorded above)
for p in $CPB $TPB; do ps -p $p > /dev/null && kill -KILL $p; done
for X in A B; do for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep "child.sh $D/$X.txt" | awk '{print $1}'); do kill -KILL $p; done; done
sleep 1; echo "left: $(ps -u robotic_dog -o args= | grep -v grep | grep -c "to_stop_test/child.sh")"
