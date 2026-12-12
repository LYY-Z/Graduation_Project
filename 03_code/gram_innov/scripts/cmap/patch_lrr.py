# 12-12 §7.59 side arm: GRAM_LR_REPLAY=<file of "it lr" lines> (default off). Sets the learning rate of iteration `it` to the
# value logged for iteration `it` in the file, for all minibatches of that iteration (adaptive-KL change off, schedule "fixed").
# Backup: gram_on_policy_runner.py.bak_20261212lrr
import shutil, sys
P = "/data3/robotic_dog/lyy_ws/gram_innov/code/gram_wfam/source/algs/gram/gram_on_policy_runner.py"
s = open(P).read()
assert "GRAM_LR_REPLAY" not in s
shutil.copy(P, P + ".bak_20261212lrr")
a = '''        self.empirical_normalization = self.cfg["empirical_normalization"]
'''
assert s.count(a) == 1
b = '''        self._lrr = None
        if os.environ.get("GRAM_LR_REPLAY", ""):   # 12-12 S7.59: per-iteration lr replay from a log file (default off)
            self._lrr = {}
            for _ln in open(os.environ["GRAM_LR_REPLAY"]):
                if _ln.strip():
                    _i, _v = _ln.split(); self._lrr[int(_i)] = float(_v)
            self.alg.schedule = "fixed"
            print(f"[LRR] GRAM_LR_REPLAY {os.environ['GRAM_LR_REPLAY']}: {len(self._lrr)} iterations {min(self._lrr)}..{max(self._lrr)}; "
                  f"one lr per iteration for all its minibatches; schedule {self.alg.schedule} (adaptive-KL lr change off)", flush=True)
'''
s = s.replace(a, b + a)
a2 = '''                loss_stats, update_stats = self.alg.update()
                if getattr(self.alg, "vrho", None) is not None:   # 12-12 §7.58
'''
assert s.count(a2) == 1
b2 = '''                if self._lrr is not None:   # 12-12 S7.59
                    assert it in self._lrr, f"GRAM_LR_REPLAY has no lr for iteration {it}"
                    self.alg.learning_rate = self._lrr[it]
                    for _pg in self.alg.optimizer.param_groups:
                        _pg["lr"] = self.alg.learning_rate
                    if (it - start_iter) < 3 or (it - start_iter) % 100 == 0:
                        print(f"[LRR] it {it}: lr {self.alg.learning_rate}", flush=True)
'''
s = s.replace(a2, b2 + a2)
open(P, "w").write(s)
print("patched", P)
