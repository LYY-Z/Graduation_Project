cd /path/to/ws/gram_innov; PY=/path/to/ws/gram_compatibility/envs/gram_py311_env/bin/python  # 运行前需自行设置：把占位符 /path/to/ws、gram_py311_env 换成自己的值
export WD_G=$PWD/tmp/g35/wd_test WD_RUNS=$PWD/tmp/g35/wd_test/runs WD_CONS=$PWD/tmp/g35/wd_test/cons WD_QS=$PWD/tmp/g35/wd_test/QS.txt WD_DRY=0; T=$WD_G; rm -rf $T; mkdir -p $T/state $T/runs $T/cons $T/subst $T/swcheck
for r in r1 r2 r3 r4 r5 r6; do printf "%s|phc|3|23500|K%s|\n" t_$r $r >> $T/queue.txt; mkdir -p $T/runs/2026-12-21_00-00-00_t_$r; echo x > $T/cons/t_$r.log; for e in started failed mon; do touch $T/state/t_$r.$e; done; done
echo "2026-12-21T10:00 QUEUED G35 Kr25000  t_r2 model_5000.pt" > $T/QS.txt
echo "PROCESSED t_r3 2026-12-21" > $T/subst/state.txt; echo t_r4 > $T/swcheck/failed.txt; : > $T/events.txt
$PY $PWD/tmp/g35/watchdog.py once > /dev/null 2>&1   # first pass: history is not judged
ev() { echo "2026-12-21T11:00:00+08:00 $1" >> $T/events.txt; }
ev "FAILED t_r1: model_5000.pt not written (run ended?)"; ev "FAILED t_r2: model_5000.pt not written (run ended?)"; ev "FAILED t_r3: model_14500.pt not written (run ended?)"; ev "FAILED t_r4: ended without model_9999.pt or with Traceback"; ev "FAILED t_r5: health it 500: reward low"; ev "LOST t_r6: monitor and training both gone without a done marker (no auto relaunch)"
$PY $PWD/tmp/g35/watchdog.py once > /dev/null 2>&1
echo "[1] t_r1 (plain crash, no read points): dirs: $(ls $T/runs | grep t_r1 | tr '\n' ' ') log: $(ls $T/cons | grep t_r1 | tr '\n' ' ') state: $(ls $T/state | grep t_r1 | tr '\n' ' ') (expect crash1 dir+log, no state)"
echo "[2] t_r2 (read points queued): dirs $(ls $T/runs | grep t_r2 | tr '\n' ' ') state $(ls $T/state | grep t_r2 | tr '\n' ' ') (expect untouched)"
echo "[3] t_r3 (stopped by replacement) / [4] t_r4 (switch check) / [5] t_r5 (health): untouched: $(ls $T/state | grep -c 't_r[345]') markers (expect 9)"
echo "[6] t_r6 (LOST): dirs $(ls $T/runs | grep t_r6 | tr '\n' ' ') (expect crash1)"
ev "FAILED t_r1: model_5000.pt not written (run ended?)"; mkdir -p $T/runs/2026-12-21_01-00-00_t_r1; echo y > $T/cons/t_r1.log; touch $T/state/t_r1.started $T/state/t_r1.failed
$PY $PWD/tmp/g35/watchdog.py once > /dev/null 2>&1
echo "[7] t_r1 crashes a second time: dir $(ls $T/runs | grep 01-00-00_t_r1 | tr '\n' ' ') state $(ls $T/state | grep t_r1 | tr '\n' ' ') (expect untouched, ALARM in log)"
echo "--- WATCHDOG_LOG (test tree):"; cut -c27-250 $T/WATCHDOG_LOG.txt
