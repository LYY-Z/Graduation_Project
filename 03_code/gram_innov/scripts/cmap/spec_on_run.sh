#!/bin/bash
# 12-09 23:15 (coordinator, after D720): specialist pair 2 replaced by ONSET specialists. go2w_specbFLon_s1 = FL knee+wheel (8+12),
# go2w_specaFLon_s1 = FL thigh+knee (4+8); each fine-tuned from pphpshare model_9999 for 1500 it with the STANDARD onset
# distribution of the generalist sampler (GRAM_FF_ONSET0 unset -> 0.5 at step 0, else uniform in [1, 750] steps = pphpshare's
# "[FF] enabled: ... onset0=0.5 onset_max=750"), single fixed dead set each (GRAM_FF_MODE=sets). Otherwise = spec_run.sh launch().
# GPU0 (max 2 of our trainings; ps + CUDA_VISIBLE_DEVICES count includes runs still starting). Check line at ~200 s (onset0=0.5).
# Evaluations after training (spec_d720_queue in this script): D720 jobs on the own case (4 legs, 1024 each), normal rule and TB,
# fault at 5 s and from t0, for SPCbFL (t0 specialist), SPCbFLon, SPCaFLon, plus the t0 versions for PHS100 / PP.
# Job ids start with SPC_ so qprio puts them first; readout ca_d720.py with D720_PFX=SPC_.
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
G=0; PL=logs_console/PAUSED_FOR_USER.txt; NIT=1500; LAST=model_11498.pt
SRC=$(ls $RUNS | grep "_go2w_pphpshare_s1$" | tail -1)
cd $I
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
wk() { ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 1 pshw1 " || \
         setsid nohup bash $SC/ca_worker.sh 1 pshw1 $J > /dev/null 2>&1 < /dev/null & }
ours_ps() {
  local n=0; for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -E "python -u -m source.train --run_name" | grep -v "timeout" | awk '{print $1}'); do
    tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -q "^CUDA_VISIBLE_DEVICES=$1$" && n=$((n+1)); done; echo $n; }
add() { grep -q "^${1%%|*}|" $J || echo "$1" >> $J; }
X="W_MASK_SEED=11 W_CA_TS=1 W_CA_TSMODES=full"; Bc="8+12;9+13;10+14;11+15"; Ac="4+8;5+9;6+10;7+11"
d720() {   # d720 <model key> <case b|a> <prefix env or empty>
  local g; [ $2 = b ] && g=$Bc || g=$Ac
  add "SPC_D720${2}_$1|ca|$1|4096|${3:+$3 }W_DMASK=grp:$g W_ONSET=250 $X||full"
  add "SPC_D720${2}TB_$1|ca|$1|4096|${3:+$3 }W_DMASK=grp:$g W_ONSET=250 $X W_TERMBASE=1||full"
  add "SPC_D720${2}_${1}t0|ca|$1|4096|${3:+$3 }W_DMASK=grp:$g W_ONSET=0 $X||full"
  add "SPC_D720${2}TB_${1}t0|ca|$1|4096|${3:+$3 }W_DMASK=grp:$g W_ONSET=0 $X W_TERMBASE=1||full"; }
launch() {   # launch <tag> <set>
  ( export GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_FF_SETS="$2" GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_SAVE_EVERY=500
    unset GRAM_FF_ONSET0 GRAM_FF_ONSET_MAX
    AR=$(sed "s/--max_iterations 10000/--max_iterations $NIT/" tmp/pp_args.txt)
    bash scripts/run_wfam.sh $G $1 8 $AR --load_run $SRC --checkpoint model_9999.pt >> $ST ); }
# baseline + t0 specialist evaluations can be queued at once (PHS100 / PP t0 lines; their 5 s lines are the D720 jobs already run)
for m in PHS100:GRAM_LEGSHARE=1 PP:; do k=${m%%:*}; pf=${m#*:}
  for cs in b a; do g=$Bc; [ $cs = a ] && g=$Ac
    add "SPC_D720${cs}_${k}t0|ca|$k|4096|${pf:+$pf }W_DMASK=grp:$g W_ONSET=0 $X||full"
    add "SPC_D720${cs}TB_${k}t0|ca|$k|4096|${pf:+$pf }W_DMASK=grp:$g W_ONSET=0 $X W_TERMBASE=1||full"; done; done
d720 SPCbFL b GRAM_LEGSHARE=1
echo "S49_SPON_BASE_QUEUED PHS100/PP t0 + SPCbFL D720 jobs $(date +%m-%d_%H:%M)" >> $ST; wk
for c in bFL:8+12:b aFL:4+8:a; do k=${c%%:*}; r=${c#*:}; s=${r%%:*}; cs=${r#*:}; tag=go2w_spec${k}on_s1
  until [ "$(ours_ps $G)" -le 1 ]; do sleep 20; done
  launch $tag $s
  echo "$(date -Is) started $tag (§7.25 onset specialist dead [$s], standard onset distribution, from pphpshare model_9999, $NIT it, GPU$G)" >> $PL
  echo "S49_SPON_TRAIN_START $tag [$s] gpu$G $(date +%m-%d_%H:%M)" >> $ST
  ( L=runs/_console/$tag.log; sleep 200
    echo "S49_SPON_CHECK $tag $(grep -a -o '\[FF\] mode sets: [0-9]* equally likely sets \[[^]]*\]' $L | head -1) $(grep -a -o 'onset0=[0-9.]* onset_max=[0-9]*' $L | tail -1) | $(grep -a 'Loading model checkpoint' $L | head -1 | grep -o 'pphpshare_s1/model_9999.pt') | ls $(grep -a -c '\[LS\] GRAM_LEGSHARE=1' $L) headpen $(grep -a -c '\[HEADPEN\]' $L) | $(grep -a 'Learning iteration' $L | tail -1 | tr -s ' ') tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
    while alive $tag; do sleep 120; done; sleep 30
    d=$(ls -d $RUNS/*_$tag | tail -1); ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1)
    echo "S49_SPON_TRAINED $tag $ck tb=$(grep -a -c Traceback $L) | $(grep -a 'Mean episode length' $L | tail -1 | tr -s ' ') $(date +%m-%d_%H:%M)" >> $ST
    if [ "$ck" = $LAST ]; then K=SPC${k}on
      grep -q "^$K|" $SC/cm_models.txt || echo "$K|$tag|contextual_rl|full|$ck" >> $SC/cm_models.txt
      d720 $K $cs GRAM_LEGSHARE=1
      echo "S49_SPON_QUEUED $K $(date +%m-%d_%H:%M)" >> $ST; wk; fi ) &
  sleep 240
done
wait
echo "S49_SPON_ALL_DONE $(date +%m-%d_%H:%M)" >> $ST
