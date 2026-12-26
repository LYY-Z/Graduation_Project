#!/bin/bash
cd /path/to/ws/gram_innov/code || exit 1  # 运行前需自行设置：把占位符 /path/to/ws、SERVER_USER 换成自己的值
PL=../logs_console/PAUSED_FOR_USER.txt; D=gram_w/source/algs/gram
[ "$(md5sum < $D/gram_actor_critic.py | cut -c1-32)" = 717efd2beb7625a4701dd528f33c2d60 ] || { echo "gram_w AC md5 changed: STOP"; exit 1; }
[ "$(md5sum < gram_w_c/source/algs/gram/gram_actor_critic.py | cut -c1-32)" = 7430f4116655e1983f51180b6b8ab8c5 ] || { echo "patched copy md5 unexpected: STOP"; exit 1; }
if ps -u SERVER_USER -o etime=,args= | grep -a "source.ca_eval" | grep -v grep | awk '{split($1,a,":"); if (a[1]=="" ) print}' | grep -q .; then :; fi
N=$(ps -u SERVER_USER -o args= | grep -a "source.ca_eval" | grep -v grep | wc -l); echo "running ca_eval processes now: $N"
cp -p $D/gram_actor_critic.py $D/gram_actor_critic.py.bak_20261221b
cp gram_w_c/$D/../../../source/algs/gram/gram_actor_critic.py $D/.gac.new 2>/dev/null || cp gram_w_c/source/algs/gram/gram_actor_critic.py $D/.gac.new
mv $D/.gac.new $D/gram_actor_critic.py
A=$(md5sum < $D/gram_actor_critic.py | cut -c1-32)
echo "$(date -Is) a1-agent: DEPLOY code/gram_w AC replaced atomically (cp to .gac.new, mv); md5 before 717efd2beb7625a4701dd528f33c2d60 -> after $A (expect 7430f4116655e1983f51180b6b8ab8c5); backup $D/gram_actor_critic.py.bak_20261221b; rollback: cd code/$D && cp -p gram_actor_critic.py.bak_20261221b .gac.old && mv .gac.old gram_actor_critic.py; ca_eval processes running at that moment: $N" | tee -a $PL
