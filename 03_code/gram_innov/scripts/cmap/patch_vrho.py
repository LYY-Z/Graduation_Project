"""12-12 §7.58 V-rho: default-off GRAM_TEACH_RHO hooks. Usage: patch_vrho.py <gram_ppo.py> <gram_on_policy_runner.py> (backups .bak_20261212vr)."""
import shutil, sys
P, R = sys.argv[1:3]
p = open(P).read(); r = open(R).read()
assert "vrho" not in p and "vrho" not in r
A = "            loss = surrogate_loss + self.value_loss_coef * value_loss - self.entropy_coef * entropy_batch.mean()\n"
assert p.count(A) == 1
p = p.replace(A, A + "            _VR = getattr(self, \"vrho\", None); _vr_tlv = None   # 12-12 §7.58 V-rho (default off)\n")
B = "                _TL.sur_acc += surrogate_loss.item(); _TL.sur_n += 1\n                loss = loss + _tlv\n"
assert p.count(B) == 1
p = p.replace(B, "                _TL.sur_acc += surrogate_loss.item(); _TL.sur_n += 1\n"
                 "                _vr_tlv = _tlv\n"
                 "                if _VR is None or _VR.inf:   # rho finite: the teacher term is applied by _VR.backward (capped)\n"
                 "                    loss = loss + _tlv\n")
C = "            self.optimizer.zero_grad()\n            loss.backward()\n            if _DP == \"warm\":\n"
assert p.count(C) == 1
p = p.replace(C, "            self.optimizer.zero_grad()\n"
                 "            if _VR is not None and _vr_tlv is not None:   # 12-12 §7.58: g_rl + s * g_imit, before the clip calls below\n"
                 "                _VR.backward(loss, _vr_tlv)\n"
                 "            else:\n"
                 "                loss.backward()\n"
                 "            if _DP == \"warm\":\n")
D = ("                    kl_mean = torch.mean(kl)\n\n                    if kl_mean > self.desired_kl * 2.0:\n"
     "                        self.learning_rate = max(1e-5, self.learning_rate / 1.5)\n")
assert p.count(D) == 1
p = p.replace(D, "                    kl_mean = torch.mean(kl)\n"
                 "                    if getattr(self, \"vrho\", None) is not None:   # 12-12 §7.58\n"
                 "                        self.vrho.kl_add(kl_mean)\n\n"
                 "                    if kl_mean > self.desired_kl * 2.0:\n"
                 "                        self.learning_rate = max(1e-5, self.learning_rate / 1.5)\n")
E = "        _gm = None   # 12-12 S7.55.3 (default off): gradient measurement, no update\n"
assert r.count(E) == 1
r = r.replace(E, E + "        if os.environ.get(\"GRAM_TEACH_RHO\", \"\"):   # 12-12 §7.58 V-rho (default off)\n"
                     "            assert getattr(self.alg, \"teach\", None) is not None, \"GRAM_TEACH_RHO needs GRAM_TEACH\"\n"
                     "            assert all(getattr(self.alg, a_, None) is None for a_ in (\"sym\", \"mloss\", \"gsl\", \"dphase\")), \"GRAM_TEACH_RHO: only with plain teacher guidance\"\n"
                     "            from source.algs.gram.vrho import VRho\n"
                     "            self.alg.vrho = VRho(self.alg, os.environ[\"GRAM_TEACH_RHO\"])\n")
F = "                loss_stats, update_stats = self.alg.update()\n"
assert r.count(F) == 1
ind = "                "
r = r.replace(F, F + ind + "if getattr(self.alg, \"vrho\", None) is not None:   # 12-12 §7.58\n" + ind + "    self.alg.vrho.report(it, self.alg)\n")
shutil.copy(P, P + ".bak_20261212vr"); shutil.copy(R, R + ".bak_20261212vr")
open(P, "w").write(p); open(R, "w").write(r); print("patched", P, R)
