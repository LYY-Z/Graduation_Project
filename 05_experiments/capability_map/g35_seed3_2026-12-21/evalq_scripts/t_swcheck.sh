cd /path/to/ws/gram_innov; PY=/path/to/ws/gram_compatibility/envs/gram_py311_env/bin/python  # 运行前需自行设置：把占位符 /path/to/ws、gram_py311_env 换成自己的值
export SWC_G=$PWD/tmp/g35/swcheck_test SWC_CONS=$PWD/tmp/g35/swcheck_test/cons; T=$SWC_G; rm -rf $T; mkdir -p $T/cons $T/state
cat > $T/queue.txt <<Q
go2w_r18a1_s1|a1|1|10000|R18A1S1||5000 9999|55
go2w_r18a1_s2|a1|2|10000|R18A1S2||5000 9999|55
go2w_r18lscfix_s1|lsc|1|10000|R18LSCFXS1|GRAM_LS_FIXED=1|5000 9999|60
go2w_r18lscnobit_s1|lsc|1|10000|R18LSCNBS1|GRAM_LS_NOBIT=1|5000 9999|60
go2w_r18lscnobit_s2|lsc|2|10000|R18LSCNBS2|GRAM_LS_NOBIT=1|5000 9999|60
go2w_r18lsckp_s1|lsc|1|10000|R18LSCKPS1|GRAM_FF_KP=0.25,0.20,0.20,0.10,0.25|5000 9999|60
go2w_r18lsckp_s2|lsc|2|10000|R18LSCKPS2|x|5000 9999|60
Q
C=runs/_console
cp $C/go2w_a1_smoke60.log $T/cons/go2w_r18a1_s1.log                                   # real A1 smoke log: must pass
sed "/^\[STYPE\]/d" $C/go2w_a1_smoke60.log > $T/cons/go2w_r18a1_s2.log                 # STYPE line removed: must fail
{ echo "GRAM_FF_KP=0.25,0.20,0.20,0.10,0.25"; echo "[LSFIX] GRAM_LS_FIXED=1: x"; echo "  Learning iteration 1/10000"; } > $T/cons/go2w_r18lscfix_s1.log
{ echo "GRAM_X=1"; echo "  Learning iteration 1/10000"; } > $T/cons/go2w_r18lscnobit_s1.log              # NOBIT marker missing: must fail
{ echo "[LS] GRAM_LS_NOBIT=1: front/rear bit = 0"; echo "Learning iteration 1/10000"; } > $T/cons/go2w_r18lscnobit_s2.log   # ok
{ echo "GRAM_FF_KP=0.25,0.20,0.20,0.10,0.25"; echo "Learning iteration 1/10000"; } > $T/cons/go2w_r18lsckp_s1.log   # ok
{ echo "GRAM_FF_KP=0.30,0.25,0.25,0.10,0.10"; echo "Learning iteration 1/10000"; } > $T/cons/go2w_r18lsckp_s2.log  # wrong value: must fail
: > $T/events.txt; SWC_DRY=1 $PY $PWD/tmp/g35/swcheck.py once; SWC_DRY=1 $PY $PWD/tmp/g35/swcheck.py once
cut -c27-200 $T/events.txt; echo "events lines: $(grep -c '' $T/events.txt) (expect 7: 3 OK + 4 FAIL? -> OK a1_s1, lscfix_s1, lscnobit_s2, lsckp_s1; FAIL a1_s2, lscnobit_s1, lsckp_s2)"
