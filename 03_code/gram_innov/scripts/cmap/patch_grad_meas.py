# 12-12 §7.55.3 Part B: default-off GRAM_GRADMEAS hooks in the runner (record before act; measure after compute_returns, then return).
import sys, shutil
R = sys.argv[1]; r = open(R).read()
assert "GRAM_GRADMEAS" not in r
A = "        _gc = None   # 12-10 S7.33 C3 demo collection (no update), default off\n"
assert r.count(A) == 1
r = r.replace(A, A + "        _gm = None   # 12-12 S7.55.3 (default off): gradient measurement, no update\n")
B = "                    if _pan is not None:   # 12-10 S7.38: task of this transition = its episode's fault draw\n                        _pan.record(self.alg.storage)\n"
assert r.count(B) == 1
r = r.replace(B, B + "                    if _gm is not None:   # 12-12 S7.55.3\n                        _gm.record(self.alg.storage)\n")
C = "            if _gc is not None:   # 12-10 S7.33 C3: collection only\n"
assert r.count(C) == 1
r = r.replace(C, "            if _gm is not None:   # 12-12 S7.55.3: warm-up rollouts without update, then one measured batch, then return (no save)\n"
                 "                if _gm.step(self, it - start_iter):\n                    return\n                continue\n" + C)
D = "        _pan = None   # 12-10 S7.38 (default off): per-task advantage normalisation + critic LayerNorm\n"
assert r.count(D) == 1
r = r.replace(D, "        if os.environ.get(\"GRAM_GRADMEAS\", \"\"):   # 12-12 S7.55.3\n            from source.algs.gram.grad_meas import GradMeas\n"
                 "            _gm = GradMeas(self, _ffo)\n" + D)
shutil.copy(R, R + ".bak_20261212gm"); open(R, "w").write(r); print("patched", R)
