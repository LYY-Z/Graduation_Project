# 12-12 A3-d: default-off GRAM_TEACH_PERT=1 -> per-teacher imitation distance (direct / mirror), printed every 100 its as [TEACH-PERT].
import sys, shutil
P, R = sys.argv[1], sys.argv[2]   # gram_ppo.py, gram_on_policy_runner.py
s = open(P).read()
A = "    def loss(self, mu, obs_n, ctx, hist, rmask):\n        sel, tgt = self.targets(obs_n, ctx, hist, rmask)\n"
assert s.count(A) == 1 and "GRAM_TEACH_PERT" not in s
B = A + '''        if getattr(self, "pert", None) is None:   # 12-12 A3-d (default off): per-teacher imitation distance
            self.pert = os.environ.get("GRAM_TEACH_PERT", "0") == "1"; self.pacc = torch.zeros(len(self.sets), 2, 2)
        if self.pert:
            from source.algs.gram.teach_pert import per_teacher_sums
            self.pacc += per_teacher_sums(mu, tgt, self.masks(ctx))
'''
shutil.copy(P, P + ".bak_20261212pt"); open(P, "w").write(s.replace(A, B))
r = open(R).read()
C = '''                          + " ".join(f"{n} {float(a):.4f}/{float(b):.4f}" for n, (a, b) in zip(_TL.names, c_)), flush=True)
'''
assert r.count(C) == 1 and "TEACH-PERT" not in r
D = C + '''                    if getattr(_TL, "pert", False):   # 12-12 A3-d (default off)
                        _pa = _TL.pacc
                        print(f"[TEACH-PERT] it {it}: per-teacher imitation distance mean ||mu - teacher||^2 (direct / mirror, samples): "
                              + " ".join(f"{n} {float(_pa[i, 0, 0] / max(_pa[i, 0, 1], 1)):.4f}/{float(_pa[i, 1, 0] / max(_pa[i, 1, 1], 1)):.4f} "
                                         f"({int(_pa[i, 0, 1])}/{int(_pa[i, 1, 1])})" for i, n in enumerate(_TL.names)), flush=True)
                        _TL.pacc.zero_()
'''
shutil.copy(R, R + ".bak_20261212pt"); open(R, "w").write(r.replace(C, D)); print("patched", P, R)
