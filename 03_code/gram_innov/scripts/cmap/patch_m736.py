"""12-10 S7.36: hook the evaluation-only interference measurement (m736.py) into gram_on_policy_runner.py.
Default off (GRAM_M736 unset -> three `if _m7 is not None` checks, nothing else). Backup .bak_1210m736."""
import shutil
import sys

p = sys.argv[1]
s = open(p, encoding="utf-8").read()
assert "GRAM_M736" not in s
shutil.copy(p, p + ".bak_1210m736")

a = "        _gc = None   # 12-10 S7.33 C3 demo collection (no update), default off\n"
b = a + ("        _m7 = None   # 12-10 S7.36 interference premises (evaluation only: no optimiser step, normalisers frozen), default off\n"
         "        if os.environ.get(\"GRAM_M736\", \"\"):\n"
         "            from source.algs.gram.m736 import M736\n"
         "            self.obs_normalizer.eval(); self.critic_obs_normalizer.eval()\n"
         "            _m7 = M736(self, os.environ[\"GRAM_M736\"])\n")
assert s.count(a) == 1; s = s.replace(a, b)

a = "                    self.alg.process_env_step(rewards, dones, infos)\n"
b = a + ("                    if _m7 is not None:   # 12-10 S7.36: env rewards (process_env_step cloned them) + this transition's context\n"
         "                        _m7.step(rewards, dones, self.alg.storage.context[self.alg.storage.step - 1], it - start_iter)\n")
assert s.count(a) == 1; s = s.replace(a, b)

a = "            if _gc is not None:   # 12-10 S7.33 C3: collection only\n"
b = ("            if _m7 is not None:   # 12-10 S7.36: measure, never update\n"
     "                _fin = _m7.after_iter(self, it - start_iter)\n"
     "                self.alg.storage.clear()\n"
     "                if _fin:\n"
     "                    print(\"[M736] done\", flush=True)\n"
     "                    return\n"
     "                continue\n") + a
assert s.count(a) == 1; s = s.replace(a, b)
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched", p)
