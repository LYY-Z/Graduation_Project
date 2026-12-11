#!/bin/bash
# 12-10 ~21:55 coordinator, S7.43: verified cause of MoE B's failure. One slot (the one PAN frees), runs one after the other.
#   Singles, 100 it each, one change on top of A (= the port as moeft2_s1: 6 experts, no linvel, no clip / EMA, GRAM leg scale):
#     S1 = A + clip 3;  S2 = A + clip 3 + EMA 0.8;  S3 = A + leg scale 0.5 (hip mult 1.0);  S4 = A + linvel;  S5 = A + 4 experts
#   All with MOEFT_PROBE_STEPS=100 (base-contact ends and commanded leg targets vs soft limits in the first 2 s).
#   Breaker rule (fixed before results): ep len at it 99 < 0.5 x A's own ep len at it 99 (moeft2_s1).
#     S2 counts as a breaker only if S2 breaks and S1 does not (EMA is tested on top of clip).
#   >= 2 breakers -> complements, 100 it each: B minus that one change (confirms each is needed to break B).
#   0 breakers -> stop and report (interaction, no fix run).
#   Fix F = B with every breaker set to our value, 300 it, gate as S7.43 (iii) at it 299: ep len >= 815, track lin >= 0.279,
#   both above A's 711 / 0.226. Pass -> MOE100 = F + GRAM_HEAD_PEN=1, 10000 it, save every 2500, in this slot.
# Markers: 91_SPLIT (released at the first launch so X2 can take the C3d slot) and 94_SPLITB (blocks MMLc only, released at
# the end). Status S76_*.
I=/data3/robotic_dog/lyy_ws/gram_innov; W=/data3/robotic_dog/lyy_ws/moe_ws; ST=$I/logs_console/sp_status.log; Q=$I/tmp/q13
PL=logs_console/PAUSED_FOR_USER.txt; PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
OUT=$I/results/ca/x743_split.md
cd $I; mkdir -p $Q
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
ours_gpu() { nvidia-smi --query-compute-apps=pid --format=csv,noheader -i $1 | while read -r p; do
      tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | grep -E -q "lyy_ws.*(source.train|train_moe_ft)" && echo x; done | wc -l; }
ours_ps() { local n=0; for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -E "python -u (-m source.train|\S*train_moe_ft.py) --run_name" | grep -v "timeout" | awk '{print $1}'); do
    tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -q "^CUDA_VISIBLE_DEVICES=$1$" && n=$((n+1)); done; echo $n; }
cnt() { local a=$(ours_ps $1) b=$(ours_gpu $1); echo $(( a > b ? a : b )); }
prio_ok() { local me=$1 w b; for w in $Q/*.wait; do [ -e "$w" ] || continue; b=$(basename $w .wait)
    [ "${b%%_*}" -lt "$me" ] && [ ! -e $Q/$b.started ] && return 1; done; return 0; }
onx() { nvidia-smi --query-compute-apps=pid --format=csv,noheader -i $1 | while read -r p; do
      tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | grep -q -- "--run_name $2 " && echo x; done | wc -l; }
sigint() { for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -E "train_moe_ft.py --run_name $1 " | grep -v timeout | awk '{print $1}'); do
    kill -INT $p && echo "$(date -Is) SIGINT $1 python pid $p ($2; cmdline+owner checked by ps -u)" >> $PL; done; }
P0="MOEFT_ACT_CLIP=3.0"; E0="MOEFT_ACT_EMA=0.8"; L0="MOEFT_LEG_SCALE=0.5"; V0="MOEFT_LINVEL=1"; X0="MOEFT_NUM_EXPERTS=4"
declare -A CH=( [S1]="$P0" [S2]="$P0 $E0" [S3]="$L0" [S4]="$V0" [S5]="$X0" )
declare -A NM=( [S1]=clip [S2]=ema [S3]=legscale [S4]=linvel [S5]=experts4 )
declare -A ON=( [clip]="$P0" [ema]="$E0" [legscale]="$L0" [linvel]="$V0" [experts4]="$X0" )
[ "${1:-}" = run ] || { echo "cnt0=$(cnt 0) cnt1=$(cnt 1) prio_ok91=$(prio_ok 91 && echo y || echo n)"; for k in S1 S2 S3 S4 S5; do echo "$k ${CH[$k]}"; done; exit 0; }
fin() { touch $Q/91_SPLIT.started $Q/94_SPLITB.started; echo "S76_END $1 $(date +%m-%d_%H:%M)" >> $ST; echo "$(date -Is) gpu_q26 end: $1" >> $PL; exit 0; }
G=; FIRST=1
run1() {   # run1 <tag> <env> <its> <save every>: take a slot (first: priority 91; later: any slot with room), wait to the end
  local T=$1 EV="$2" N=$3 SV=$4 g LK got=
  while [ -z "$got" ]; do
    if [ $FIRST = 0 ] || prio_ok 91; then for g in 1 0; do
      LK=$I/tmp/g${g}_launch.lock
      if mkdir $LK 2> /dev/null; then
        if [ "$(cnt $g)" -le 1 ]; then
          ( export $EV MOEFT_SAVE_EVERY=$SV MOEFT_GUARD_LOG=$W/console/${T}_guard.log; bash $W/moe_ft/run_moe_ft.sh $g $T 3 --num_envs 4096 --max_iterations $N >> $ST )
          local t0=$(date +%s); until [ "$(onx $g $T)" -ge 1 ] || [ $(( $(date +%s) - t0 )) -gt 240 ]; do sleep 5; done; rmdir $LK; got=$g; break
        fi
        rmdir $LK; fi
    done; fi
    [ -z "$got" ] && sleep 20
  done
  G=$got; [ $FIRST = 1 ] && { touch $Q/91_SPLIT.started; FIRST=0; }
  echo "$(date -Is) started $T (S7.43 split, $EV, $N it, GPU$G)" >> $PL; echo "S76_TRAIN_START $T gpu$G ($EV) $(date +%m-%d_%H:%M)" >> $ST
  sleep 90; [ "$(cnt $G)" -ge 3 ] && { sigint $T "GPU$G had 3 of our trainings"; echo "S76_STOPPED $T 3 trainings" >> $ST; return 1; }
  while alive $T; do sleep 20; done; sleep 10
  echo "S76_TRAINED $T tb=$(grep -a -c Traceback $W/console/$T.log) last $(grep -a 'Learning iteration' $W/console/$T.log | tail -1 | grep -o '[0-9]*/[0-9]*') $(date +%m-%d_%H:%M)" >> $ST; }
rd() {   # rd <its> <tag>: "eplen track" at the last it in <its>
  $PY $I/scripts/cmap/x742.py $1 "$W/logs/moe_ft_go2w/*_$2" | grep "_$2 | ${1##*,} |" | head -1 | awk -F'|' '{gsub(/[ ~]/,"",$4); gsub(/[ ~]/,"",$5); print $4, $5}'; }
touch $Q/91_SPLIT.wait $Q/94_SPLITB.wait; echo "S76_Q26_START 91 MoE split (S1-S5 100 it each) $(date +%m-%d_%H:%M)" >> $ST
for k in S1 S2 S3 S4 S5; do run1 moeft_sp${k,,}_s1 "${CH[$k]} MOEFT_PROBE_STEPS=100" 100 1000; done
{ echo "# S7.43 split, $(date +%m-%d_%H:%M) (x742.py at it 50 and 99; A = moeft2_s1's own first 100 it, B = moeft_x743b_s1)"
  $PY $I/scripts/cmap/x742.py 50,99 "$W/logs/moe_ft_go2w/*_moeft2_s1" "$W/logs/moe_ft_go2w/*_moeft_x743b_s1" \
     $(for k in S1 S2 S3 S4 S5; do echo "$W/logs/moe_ft_go2w/*_moeft_sp${k,,}_s1"; done) | grep -v "^lr over\|^| run | it 0\|^|---|---|---|---|$"
  for k in S1 S2 S3 S4 S5; do echo; echo "## $k (${CH[$k]}) probe"; grep -a "\[PROBE\]" $W/console/moeft_sp${k,,}_s1.log | sed 's/^/    /'; done; } > $OUT 2>&1
read aL aT <<< "$(rd 50,99 moeft2_s1)"; BR=""
declare -A EL; for k in S1 S2 S3 S4 S5; do read l t <<< "$(rd 50,99 moeft_sp${k,,}_s1)"; EL[$k]=${l:-0}; done
br() { awk -v x="$1" -v a="$aL" 'BEGIN{exit !(x < 0.5 * a)}'; }
for k in S1 S3 S4 S5; do br ${EL[$k]} && BR="$BR ${NM[$k]}"; done
br ${EL[S2]} && ! br ${EL[S1]} && BR="$BR ema"
echo "S76_SPLIT A it99 ep len $aL | S1 ${EL[S1]} S2 ${EL[S2]} S3 ${EL[S3]} S4 ${EL[S4]} S5 ${EL[S5]} | breakers (< 0.5 x A):${BR:- none} $(date +%m-%d_%H:%M)" >> $ST
[ -n "$BR" ] || fin "no single change breaks (interaction?); no fix run; report"
FX=""; for c in clip ema legscale linvel experts4; do echo " $BR " | grep -q " $c " || FX="$FX ${ON[$c]}"; done
if [ $(echo $BR | wc -w) -ge 2 ]; then
  for c in $BR; do CE=""; for c2 in clip ema legscale linvel experts4; do [ $c2 = $c ] || CE="$CE ${ON[$c2]}"; done
    run1 moeft_spno${c}_s1 "$CE MOEFT_PROBE_STEPS=100" 100 1000
    read l t <<< "$(rd 50,99 moeft_spno${c}_s1)"; echo "S76_COMPLEMENT B minus $c: it99 ep len $l track $t $(date +%m-%d_%H:%M)" >> $ST
    { echo; echo "## complement B minus $c ($CE)"; $PY $I/scripts/cmap/x742.py 50,99 "$W/logs/moe_ft_go2w/*_moeft_spno${c}_s1" | sed -n 3,4p; } >> $OUT; done
fi
echo "S76_FIX F = B with breakers ($BR) at our values: env$FX $(date +%m-%d_%H:%M)" >> $ST
run1 moeft_spfix_s1 "$FX" 300 100
read fL fT <<< "$(rd 100,200,299 moeft_spfix_s1)"
{ echo; echo "## fix F ($FX), 300 it"; $PY $I/scripts/cmap/x742.py 100,200,299 "$W/logs/moe_ft_go2w/*_moeft_spfix_s1" | sed -n 3,5p; } >> $OUT
pass=$(awk -v e="${fL:-0}" -v t="${fT:-0}" 'BEGIN{print (e >= 815 && t >= 0.279 && e > 711 && t > 0.226) ? 1 : 0}')
echo "S76_GATE F it 299: ep len ${fL:-none} track lin ${fT:-none} (need >= 815 / >= 0.279, above 711 / 0.226) -> pass $pass $(date +%m-%d_%H:%M)" >> $ST
[ "$pass" = 1 ] || fin "fix F did not pass the gate; MOE100 not started"
T=moeft_moe100_s1; FIRST=0
EVM="$FX GRAM_HEAD_PEN=1"
until [ "$(cnt $G)" -le 1 ] && mkdir $I/tmp/g${G}_launch.lock 2> /dev/null; do sleep 10; done
( export $EVM MOEFT_SAVE_EVERY=2500 MOEFT_GUARD_LOG=$W/console/${T}_guard.log; bash $W/moe_ft/run_moe_ft.sh $G $T 20 --num_envs 4096 --max_iterations 10000 >> $ST )
t0=$(date +%s); until [ "$(onx $G $T)" -ge 1 ] || [ $(( $(date +%s) - t0 )) -gt 240 ]; do sleep 5; done; rmdir $I/tmp/g${G}_launch.lock
echo "$(date -Is) started $T (S7.43 MOE100 = fix F + head penalty: $EVM, 10000 it, GPU$G)" >> $PL; echo "S76_MOE100_START $T gpu$G ($EVM) $(date +%m-%d_%H:%M)" >> $ST
sleep 240; L=$W/console/$T.log
echo "S76_MOE100_CHECK headpen $(grep -a -c '\[HEADPEN\]' $L) tb $(grep -a -c Traceback $L) adapter $(grep -a -c '\[MOEFT\] adapter' $L) | $(grep -a 'Learning iteration' $L | tail -1 | tr -s ' ') $(date +%m-%d_%H:%M)" >> $ST
fin "MOE100 started ($EVM)"
