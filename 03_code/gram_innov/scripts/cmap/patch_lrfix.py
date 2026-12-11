# -*- coding: utf-8 -*-
"""12-11 §7.47 item 4 X1a patch (default-off switch) for gram_on_policy_runner.py (in place; caller makes the .bak copy).
  GRAM_LR_FIXED=<lr>: right after the algorithm is built, learning rate := lr, schedule := 'fixed' (gram_ppo.py adapts the lr only
  when schedule == 'adaptive'), optimizer param groups set to lr. Unset = code path unchanged.
Usage: patch_lrfix.py <gram_on_policy_runner.py>"""
import sys

ANCHOR = """        self.save_interval = int(os.environ.get("GRAM_SAVE_EVERY", self.cfg["save_interval"]))   # 12-08 T1: pure setting
"""
SNIP = """        if os.environ.get("GRAM_LR_FIXED", ""):   # 12-11 S7.47 X1a: fixed learning rate, no adaptive-KL change (default off)
            self.alg.learning_rate = float(os.environ["GRAM_LR_FIXED"]); self.alg.schedule = "fixed"
            for _pg in self.alg.optimizer.param_groups:
                _pg["lr"] = self.alg.learning_rate
            print(f"[LRFIX] GRAM_LR_FIXED: lr {self.alg.learning_rate} fixed, schedule {self.alg.schedule}, optimizer lr "
                  f"{[g_['lr'] for g_ in self.alg.optimizer.param_groups]} (adaptive-KL lr change off)", flush=True)
"""

if __name__ == "__main__":
    R = sys.argv[1]
    r = open(R, encoding="utf-8").read()
    assert r.count(ANCHOR) == 1, r.count(ANCHOR)
    assert "GRAM_LR_FIXED" not in r
    r = r.replace(ANCHOR, ANCHOR + SNIP)
    open(R, "w", encoding="utf-8").write(r)
    print("patched", R)
