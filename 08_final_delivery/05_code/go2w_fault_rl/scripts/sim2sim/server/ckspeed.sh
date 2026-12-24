cd /path/to/ws/gram_innov/code/gram_w/logs/unitree_go2w_custom
for n in phc_s4 a1_s1 phc_s5; do d=$(ls -d *_go2w_r18$n | head -1); echo "$n: $(ls -tr $d/model_*.pt | tail -7 | xargs stat -c '%Y %n' | awk '{split($2,p,"model_"); it=p[2]+0; if(prev) printf "%s->%d=%.2fs/it(%s) ", pit, it, ($1-prev)/(it-pit), strftime("%H:%M",$1); prev=$1; pit=it}')"; done
