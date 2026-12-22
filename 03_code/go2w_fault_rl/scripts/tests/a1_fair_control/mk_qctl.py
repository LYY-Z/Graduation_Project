import sys
src, dst = sys.argv[1:3]
s = open(src).read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:60])
    s = s.replace(a, b)
rep('''    msym) E="$E_PHC GRAM_MIRROR_AVG=1 GRAM_SIGMA_TIE=1"; EPRE="GRAM_MIRROR_AVG=1 W_P0_MAVG_DEP=1"; KEEPLS=0; REF=go2w_r18msym23_s1;;
''', '''    msym) E="$E_PHC GRAM_MIRROR_AVG=1 GRAM_SIGMA_TIE=1"; EPRE="GRAM_MIRROR_AVG=1 W_P0_MAVG_DEP=1"; KEEPLS=0; REF=go2w_r18msym23_s1;;
    a1)   E="$E_PHC GRAM_MIRROR_AVG=1 GRAM_ACT_RAW30=1 GRAM_SIGMA_TYPE=1"; EPRE="GRAM_MIRROR_AVG=1 W_P0_MAVG_DEP=1 GRAM_ACT_RAW30=1 GRAM_SIGMA_TYPE=1"; KEEPLS=0; REF=go2w_r18msym23_s1;;   # 12-21 A1 fair control: trained from code/gram_wfam_c (run_wfam_c.sh)
''')
rep('''  T=$RUN; K=$KEY; N=$ITERS; echo $$ > $SD/$RUN.mon
''', '''  T=$RUN; K=$KEY; N=$ITERS; echo $$ > $SD/$RUN.mon
  RUNSH=run_wfam.sh; [ $NET = a1 ] && RUNSH=run_wfam_c.sh   # 12-21 A1: copy tree
''')
rep('''bash scripts/run_wfam.sh $G $T $TH $(args $N) >> $ST )''', '''bash scripts/${RUNSH:-run_wfam.sh} $G $T $TH $(args $N) >> $ST )''')
rep('''case $NET in phc) RK=R18PHCL10000;; msym) RK=R18MSYML10000;; lsc) RK=R18LSCS210000;; esac''', '''case $NET in phc) RK=R18PHCL10000;; msym|a1) RK=R18MSYML10000;; lsc) RK=R18LSCS210000;; esac''')
open(dst, "w").write(s)
print("ok")
