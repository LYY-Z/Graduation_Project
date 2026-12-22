cd /path/to/ws/gram_innov/code
PY=/path/to/ws/gram_compatibility/envs/gram_py311_env/bin/python
for t in gram_wfam gram_w; do
  cp -p ${t}_c/source/algs/gram/gram_actor_critic.py.bak_20261221 ${t}_c/source/algs/gram/gram_actor_critic.py
  $PY -I ../tmp/g35/a1/apply_a1.py ${t}_c/source/algs/gram/gram_actor_critic.py && $PY -m py_compile ${t}_c/source/algs/gram/gram_actor_critic.py && echo ok $t
done
cmp gram_wfam/source/algs/gram/gram_actor_critic.py gram_wfam_c/source/algs/gram/gram_actor_critic.py.bak_20261221 && echo orig_untouched
