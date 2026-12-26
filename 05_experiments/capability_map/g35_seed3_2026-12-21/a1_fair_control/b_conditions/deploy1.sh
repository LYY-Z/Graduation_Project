#!/bin/bash
cd /path/to/ws/gram_innov/tmp/g35 || exit 1  # 运行前需自行设置：把占位符 /path/to/ws、SERVER_USER 换成自己的值
PL=../../logs_console/PAUSED_FOR_USER.txt
[ "$(md5sum < qctl.sh | cut -c1-32)" = ca0fdea5ff0e624f7b9127647efcfb1b ] || { echo "qctl.sh md5 changed: STOP"; exit 1; }
cp -p qctl.sh qctl.sh.bak_20261221
cp a1/qctl_a1.sh .qctl.new && bash -n .qctl.new && mv .qctl.new qctl.sh || { echo FAILED; exit 1; }
echo "$(date -Is) a1-agent: DEPLOY qctl.sh replaced atomically (mv) by qctl_a1.sh; md5 before ca0fdea5ff0e624f7b9127647efcfb1b -> after $(md5sum < qctl.sh | cut -c1-32); backup tmp/g35/qctl.sh.bak_20261221; rollback: cd tmp/g35 && cp -p qctl.sh.bak_20261221 .qctl.old && mv .qctl.old qctl.sh; controller not restarted" | tee -a $PL
ps -u SERVER_USER -o pid=,args= | grep -a "qctl.sh ctl" | grep -v grep | cut -c1-80
