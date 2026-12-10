"""12-10 S7.38: hook pan.py (GRAM_PAN, default off) into gram_wfam storage + runner. Backups .bak_1210s738.
Usage: patch_s738.py <gram_wfam/source>"""
import os
import shutil
import sys

W = sys.argv[1]


def patch(p, reps):
    s = open(p, encoding="utf-8").read()
    assert "S7.38" not in s, p
    for a, b, mode in reps:
        assert s.count(a) == 1, (p, a[:80], s.count(a))
        s = s.replace(a, b + a if mode == "before" else a + b)
    shutil.copy(p, p + ".bak_1210s738")
    open(p + ".s738tmp", "w", encoding="utf-8", newline="\n").write(s)
    shutil.copymode(p, p + ".s738tmp"); os.replace(p + ".s738tmp", p)
    print("patched", p)


ST = '''        if getattr(self, "pan_task", None) is not None:   # 12-10 S7.38 GRAM_PAN (pan_task is only set when it is on)
            from source.algs.gram.pan import pan_normalize
            _m0 = self.robust_masks == 0
            if torch.sum(_m0) > 0:
                self.advantages = (self.advantages - self.advantages[_m0].mean()) / (self.advantages[_m0].std() + 1e-8)
            self.advantages, self.pan_stats = pan_normalize(self.advantages, self.pan_task, self.robust_masks)
            return
'''
patch(W + "/algs/gram/gram_rollout_storage.py", [("        if torch.sum(self.robust_masks == 0) > 0:\n", ST, "before")])

patch(W + "/algs/gram/gram_on_policy_runner.py", [
    ('        _rjm_thr = float(os.environ.get("GRAM_RJM_THR", "16.47"))\n',
     '        _pan = None   # 12-10 S7.38 (default off): per-task advantage normalisation + critic LayerNorm\n'
     '        if os.environ.get("GRAM_PAN", "0") == "1":\n'
     '            from source.algs.gram.pan import PAN\n'
     '            _pan = PAN(self, _ffo)\n', "after"),
    ("                    if _plr is not None:   # 12-10 S7.37: level of the episode this transition belongs to\n",
     "                    if _pan is not None:   # 12-10 S7.38: task of this transition = its episode's fault draw\n"
     "                        _pan.record(self.alg.storage)\n", "before"),
    ("                if _plr is not None:   # 12-10 S7.37 PLR: mean |GAE|",
     "                if _pan is not None and it % 100 == 0:   # 12-10 S7.38\n"
     "                    _pan.report(it)\n", "before"),
])
