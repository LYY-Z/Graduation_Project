"""12-10 S7.45 (4) MMLc: hook yu_assist.YuAssist into gram_on_policy_runner.learn (GRAM_YU_ASSIST=1, default off; backup .bak_1210yu).
Usage: python patch_yu.py <gram_on_policy_runner.py>   (atomic replace; every anchor must occur exactly once)"""
import os
import shutil
import sys

p = sys.argv[1]
s = open(p).read()


def rep(old, new):
    global s
    assert s.count(old) == 1, (old[:100], s.count(old))
    s = s.replace(old, new)


rep('''        _pan = None   # 12-10 S7.38 (default off): per-task advantage normalisation + critic LayerNorm
''', '''        _yu = None   # 12-10 S7.45 MMLc: Yu et al. 2018 assistance curriculum (default off)
        if os.environ.get("GRAM_YU_ASSIST", "0") == "1":
            from source.algs.gram.yu_assist import YuAssist
            _yu = YuAssist(self.env, self.device, self.num_steps_per_env)
        _pan = None   # 12-10 S7.38 (default off): per-task advantage normalisation + critic LayerNorm
''')
rep('''                    if _gc is not None:
                        _gc.record(obs, self.alg.context, actions)
                    obs, rewards, dones, infos = self.env.step(actions)
''', '''                    if _gc is not None:
                        _gc.record(obs, self.alg.context, actions)
                    if _yu is not None:   # 12-10 S7.45 MMLc: virtual forces for this control step
                        _yu.apply()
                    obs, rewards, dones, infos = self.env.step(actions)
                    if _yu is not None:
                        _yu.after_step(rewards, dones)
''')
rep('''                if _rjm is not None:   # 12-10 S7.37 RJM stage curriculum
''', '''                if _yu is not None:   # 12-10 S7.45 MMLc stage advance
                    _yu.end_iter(it)
                if _rjm is not None:   # 12-10 S7.37 RJM stage curriculum
''')
shutil.copy2(p, p + ".bak_1210yu")
open(p + ".tmp_yu", "w").write(s)
os.replace(p + ".tmp_yu", p)
print("patched", p)
