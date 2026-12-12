# 12-12 §7.59 unit test for GRAM_LR_REPLAY: the runner block, run on a stub alg, sets the logged lr for each iteration and
# the adaptive rule inside update() is skipped because schedule is "fixed"; checks the source text of the patch is present.
import os, re, tempfile, torch
P = "/data3/robotic_dog/lyy_ws/gram_innov/code/gram_wfam/source/algs/gram/gram_on_policy_runner.py"
Q = "/data3/robotic_dog/lyy_ws/gram_innov/code/gram_wfam/source/algs/gram/gram_ppo.py"
s = open(P).read(); q = open(Q).read()
assert s.count("GRAM_LR_REPLAY") >= 2
assert 'self.desired_kl is not None and self.schedule == "adaptive"' in q   # adaptive change only when schedule adaptive
init = s[s.index("        self._lrr = None"):s.index('        self.empirical_normalization = self.cfg["empirical_normalization"]')]
step = s[s.index("                if self._lrr is not None:   # 12-12 S7.59"):s.index("                loss_stats, update_stats = self.alg.update()\n                if getattr(self.alg, \"vrho\"")]
f = tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False)
vals = {14497 + i: 1e-4 * (1 + i) for i in range(5)}
for k, v in vals.items(): f.write(f"{k} {v!r}\n")
f.close(); os.environ["GRAM_LR_REPLAY"] = f.name
class A: pass
class R: pass
self = R(); self.alg = A(); self.alg.schedule = "adaptive"; self.alg.learning_rate = 1e-3
p = torch.nn.Parameter(torch.zeros(3)); self.alg.optimizer = torch.optim.Adam([p], lr=1e-3)
exec(compile("if True:\n" + init, "init", "exec"))
assert self.alg.schedule == "fixed" and len(self._lrr) == 5
start_iter = 14497
for it in range(14497, 14502):
    exec(compile("if True:\n" + step, "step", "exec"))
    assert self.alg.learning_rate == vals[it] and all(g["lr"] == vals[it] for g in self.alg.optimizer.param_groups)
try:
    it = 14502; exec(compile("if True:\n" + step, "step", "exec")); raise SystemExit("FAIL: missing iteration accepted")
except AssertionError as e:
    print("missing iteration refused:", e)
print("UT_LRR PASS")
