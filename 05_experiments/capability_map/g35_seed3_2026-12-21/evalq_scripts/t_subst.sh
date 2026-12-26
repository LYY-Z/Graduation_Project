cd /path/to/ws/gram_innov; PY=/path/to/ws/gram_compatibility/envs/gram_py311_env/bin/python  # 运行前需自行设置：把占位符 /path/to/ws、gram_py311_env 换成自己的值
export SUBST_G=$PWD/tmp/g35/subst_test SUBST_PREFIX=tst_r18 SUBST_NOCHECK=1; T=$SUBST_G; rm -rf $T; mkdir -p $T/state $T/evalq/out
cat > $T/queue.txt <<Q
# test queue
tst_r18phc_s3|phc|3|23500|R18PHCS3|
tst_r18msym_s3|msym|3|23500|R18MSYMS3|
tst_r18lsc_s3|lsc|3|23500|R18LSCS3|
tst_r18lsc_s4|lsc|4|23500|R18LSCS4|
tst_r18msym_s4|msym|4|23500|R18MSYMS4|
tst_r18phc_s4|phc|4|23500|R18PHCS4|
tst_r18lscfix_s1|lsc|1|10000|R18LSCFXS1|GRAM_LS_FIXED=1|5000 9999|60
tst_r18a1_s1|a1|1|10000|R18A1S1||5000 9999|55
tst_r18a1_s2|a1|2|10000|R18A1S2||5000 9999|55
tst_r18a1_s3|a1|3|10000|R18A1S3||5000 9999|55
Q
cp $T/queue.txt $T/queue.orig
printf "EQ_B3_R18PHCS310000_fa0|x\nEQ_B3_R18PHCS310000_fb0|x\nEQ_B3_R18PHCS410000_fa0|x\nEQ_B3_R18MSYMS310000_fa0|x\n" > $T/evalq/jobs.txt; echo "{}" > $T/evalq/out/EQ_B3_R18PHCS310000_fb0.json
# fake trainings: python processes whose args carry the qctl markers (SIGINT ends them)
for r in phc_s3 phc_s4 msym_s3 lsc_s4 a1_s2; do setsid nohup $PY -c "import signal,time; signal.signal(signal.SIGINT, signal.default_int_handler); time.sleep(600)" source.train --run_name tst_r18$r x > /dev/null 2>&1 < /dev/null & done; sleep 1
alive() { ps -u $(id -un) -o args= | grep -v grep | grep -c -- "--run_name tst_r18$1 "; }
echo "fake trainings alive before: phc_s3=$(alive phc_s3) phc_s4=$(alive phc_s4) msym_s3=$(alive msym_s3) lsc_s4=$(alive lsc_s4) a1_s2=$(alive a1_s2)"
V=$T/VALIDITY_LOG.txt; : > $T/events.txt
ver() { echo "2026-12-21T20:00:00+08:00 VERDICT $1 key=K none_class=0.7 (n=4000) ref=0.97 diff=-0.2 => $2 | x" >> $V; }
ver tst_r18phc_s3 "VALID"; $PY $PWD/tmp/g35/subst.py once; echo "[a] VALID verdict -> rows unchanged: $(cmp -s $T/queue.txt $T/queue.orig && echo yes), alive phc_s3=$(alive phc_s3)"
ver tst_r18phc_s3x "INVALID (REL+ABS)" ; ver tst_r18phc_s3 "INVALID (REL+ABS)"; $PY $PWD/tmp/g35/subst.py once; sleep 2
echo "[b] phc_s3 invalid: new rows: $(diff $T/queue.orig $T/queue.txt | grep '^>' )"; echo "    phc_s3 alive=$(alive phc_s3) (expect 0), failed marker: $(ls $T/state | tr '\n' ' ')"
echo "    evalq skip counters: $(ls $T/evalq/fail 2>/dev/null | tr '\n' ' ') (expect only the OPEN R18PHCS3 job fa0)"; cat $T/evalq/autoadd_done.txt | tr '\n' ' '; echo
ver tst_r18phc_s4 "INVALID (REL)"; $PY $PWD/tmp/g35/subst.py once; echo "[c] 2nd invalid run of the phc arm: rows now $(grep -c '^tst_r18phc' $T/queue.txt) phc rows (expect 3: s3 s4 s5), phc_s4 alive=$(alive phc_s4) (expect 1)"
ver tst_r18msym_s3 "INVALID (ABS)"; $PY $PWD/tmp/g35/subst.py once; echo "[d] msym_s3 invalid: $(grep -c '^tst_r18msym_s5' $T/queue.txt) msym_s5 row, msym_s3 alive=$(alive msym_s3) (expect 0)"
ver tst_r18lscfix_s1 "INVALID (REL)"; $PY $PWD/tmp/g35/subst.py once; echo "[e] ablation invalid: rows with lscfix_s2 or lscfix_s5: $(grep -c 'lscfix_s[25]' $T/queue.txt) (expect 0)"
ver tst_r18a1_s2 "INVALID (ABS)"; $PY $PWD/tmp/g35/subst.py once; echo "[f] a1_s2 invalid: $(grep '^tst_r18a1_s4' $T/queue.txt), a1_s2 alive=$(alive a1_s2) (expect 0)"
ver tst_r18a1_s1 "INVALID (ABS)"; $PY $PWD/tmp/g35/subst.py once; echo "[g] 2nd a1 invalid: a1 rows $(grep -c '^tst_r18a1' $T/queue.txt) (expect 4)"
echo "2026-12-21T21:00:00+08:00 FAILED tst_r18lsc_s4: health it 500: reward(100) -3 reward(500) -2 (need >= +10) or Traceback / NaN" >> $T/events.txt; $PY $PWD/tmp/g35/subst.py once; echo "[h] health failure event of lsc_s4: $(grep '^tst_r18lsc_s5' $T/queue.txt), lsc_s4 alive=$(alive lsc_s4) (expect 0)"
n1=$(grep -c "" $T/queue.txt); $PY $PWD/tmp/g35/subst.py once; $PY $PWD/tmp/g35/subst.py once; echo "[i] idempotent: queue lines $n1 -> $(grep -c '' $T/queue.txt)"
echo "[j] valid / untouched runs still alive: phc_s4=$(alive phc_s4) (expect 1)"; echo "--- queue diff vs original:"; diff $T/queue.orig $T/queue.txt | grep '^>'; echo "--- SUBST_LOG:"; cut -c1-230 $T/subst/SUBST_LOG.txt | sed 's/^[0-9T:+-]* //'
for r in phc_s4; do p=$(ps -u $(id -un) -o pid=,args= | grep -- "--run_name tst_r18$r " | grep -v grep | awk '{print $1}'); [ -n "$p" ] && kill -INT $p; done
