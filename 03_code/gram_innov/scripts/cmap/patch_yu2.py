"""12-10 S7.45 (4) MMLc: give YuAssist the PPO object (for the Adam state reset at stage advance). Backup .bak_1210yu2.
Usage: python patch_yu2.py <gram_on_policy_runner.py>"""
import os
import shutil
import sys

p = sys.argv[1]
s = open(p).read()
old = "            _yu = YuAssist(self.env, self.device, self.num_steps_per_env)\n"
new = "            _yu = YuAssist(self.env, self.device, self.num_steps_per_env); _yu.alg = self.alg\n"
assert s.count(old) == 1, s.count(old)
s = s.replace(old, new)
shutil.copy2(p, p + ".bak_1210yu2")
open(p + ".tmp_yu2", "w").write(s)
os.replace(p + ".tmp_yu2", p)
print("patched", p)
