"""12-10 S7.33 C3c (our adaptation, not the paper): GSL demo term in log-likelihood form (DAPG, Rajeswaran et al. RSS 2018):
loss -= coef * max_adv * mean(log pi(a_demo | s_demo)), log pi summed over the 16 action dims. Switch GRAM_GSL_FORM=logp
(default 'density' = unchanged C3 behaviour). Also GRAM_GSL_GRADCHK=1 (default off): at PPO updates 1 and 501 of the process
(= first update and iteration +500), on the first demo minibatch, prints the actor-parameter gradient norms of the PPO surrogate
and of the demo term separately (torch.autograd.grad, retain_graph; before clipping; no effect on the step).
Usage: patch_c3c.py <gram_wfam/source>. Backup .bak_1210c3c, atomic replace."""
import os
import shutil
import sys

p = sys.argv[1] + "/algs/gram/gram_ppo.py"
s = open(p, encoding="utf-8").read()
assert "S7.33 C3c" not in s
reps = [
    ("        self.st = dict(n=0, dens=0.0, lp=0.0, lpmin=float(\"inf\"), lpmax=-float(\"inf\"), term=0.0, madv=0.0, nonfinite=0)\n\n    def _next_idx(self):",
     "        self.st = dict(n=0, dens=0.0, lp=0.0, lpmin=float(\"inf\"), lpmax=-float(\"inf\"), term=0.0, madv=0.0, nonfinite=0)\n"
     "        self.form = os.environ.get(\"GRAM_GSL_FORM\", \"density\")   # 12-10 S7.33 C3c (default: density = C3)\n"
     "        assert self.form in (\"density\", \"logp\"), self.form\n"
     "        self.gradchk = os.environ.get(\"GRAM_GSL_GRADCHK\", \"0\") == \"1\"; self.nupd = 0; self.chk_done = 0\n"
     "        print(f\"[GSL] form {self.form}: term = coef * max_adv * mean \" + (\"exp(log pi)\" if self.form == \"density\" else \"log pi\")\n"
     "              + f\" (log pi summed over 16 dims); gradchk {self.gradchk}\", flush=True)\n\n    def _next_idx(self):"),
    ("        self.max_adv = advantages.max().detach(); self.i = 0\n",
     "        self.max_adv = advantages.max().detach(); self.i = 0\n        self.nupd += 1   # 12-10 S7.33 C3c\n"),
    ("        t = dens.mean() * self.coef * self.max_adv\n",
     "        t = (dens.mean() if self.form == \"density\" else lp.mean()) * self.coef * self.max_adv   # 12-10 S7.33 C3c\n"),
    ("            if _GS_ is not None and _DP is None:   # 12-10 S7.33 C3: loss -= coef * max_adv * mean demo density (every freq-th minibatch)\n"
     "                _gt = _GS_.term(self.actor_critic)\n",
     "            if _GS_ is not None and _DP is None:   # 12-10 S7.33 C3: loss -= coef * max_adv * mean demo density (every freq-th minibatch)\n"
     "                _gt = _GS_.term(self.actor_critic)\n"
     "                if _gt is not None and _GS_.gradchk and _GS_.nupd in (1, 501) and _GS_.chk_done != _GS_.nupd:   # 12-10 S7.33 C3c\n"
     "                    _GS_.chk_done = _GS_.nupd\n"
     "                    _ap = [q for q in self.actor_critic.actor.parameters() if q.requires_grad]\n"
     "                    _ap += [getattr(self.actor_critic, a_) for a_ in (\"std\", \"log_std\") if isinstance(getattr(self.actor_critic, a_, None), torch.nn.Parameter)]\n"
     "                    _g1 = torch.autograd.grad(surrogate_loss, _ap, retain_graph=True, allow_unused=True)\n"
     "                    _g2 = torch.autograd.grad(-_gt, _ap, retain_graph=True, allow_unused=True)\n"
     "                    _n = lambda gs: float(torch.sqrt(sum((g_ ** 2).sum() for g_ in gs if g_ is not None)))\n"
     "                    print(f\"[GSL-GRAD] update {_GS_.nupd}: surrogate {surrogate_loss.item():.4e}, demo term (subtracted) {_gt.item():.4e}; \"\n"
     "                          f\"actor grad norm surrogate {_n(_g1):.4e}, demo term {_n(_g2):.4e}, ratio term/surrogate {_n(_g2) / max(_n(_g1), 1e-12):.4e} \"\n"
     "                          f\"({len(_ap)} actor tensors incl. std; before clipping, max_grad_norm {self.max_grad_norm})\", flush=True)\n"),
]
for a, b in reps:
    assert s.count(a) == 1, (a[:90], s.count(a))
    s = s.replace(a, b)
if "\nimport os\n" not in s:
    assert s.count("\nimport math\n") == 1
    s = s.replace("\nimport math\n", "\nimport math\nimport os   # 12-10 S7.33 C3c\n")
shutil.copy(p, p + ".bak_1210c3c")
open(p + ".c3ctmp", "w", encoding="utf-8", newline="\n").write(s)
shutil.copymode(p, p + ".c3ctmp"); os.replace(p + ".c3ctmp", p)
print("patched", p)
