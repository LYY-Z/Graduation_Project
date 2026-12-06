#!/bin/bash
# (12-06) record the CRL flip-recovery case with w_play (same call as record.sh, plus --alg_name contextual_rl)
source /data3/robotic_dog/lyy_ws/gram_innov/scripts/w/_play_env.sh
OUT=$P/videos/1206_crlflip; mkdir -p $OUT; LOG=$P/logs/rec_crlflip.log
cd $I/code/gram_w
timeout --signal=INT --kill-after=60 1h $PY -u -m source.w_play --policy 2026-12-06_00-33-18_go2w_crl_nofault_s1 --alg_name contextual_rl \
  --latent_mode gram --record $I/scripts/cmap/sc_crlflip.txt --out_dir $OUT --num_envs 1 --device cpu --kit_args "$(kitargs crlflip)" > $LOG 2>&1 < /dev/null
echo "REC_CRL exit=$? $(date -Is) $(grep -c 'saved' $LOG) saved" >> $I/logs_console/cmap_status.log
