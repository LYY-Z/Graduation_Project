# -*- coding: utf-8 -*-
"""12-11 §7.47 item 3 C1c patch (default-off switches) for gram_on_policy_runner.py (in place; caller makes the .bak copy).
All need GRAM_DISTILL_ITS (C1 switches, unchanged); with none of them set the code path is unchanged.
  GRAM_DISTILL_CONV=c, GRAM_DISTILL_MIN=m, GRAM_DISTILL_CONV_WIN=w (100): GRAM_DISTILL_ITS becomes the CAP. After every
      distillation iteration the specialist-guided distillation loss of that iteration is recorded; at k >= m with k % w == 0
      distillation ends if the mean over the last w iterations fell by less than c (fraction) vs the w before (or at the cap).
  GRAM_DISTILL_RL_LR=x, GRAM_DISTILL_RL_CLIP=y: at the first RL iteration (after warm-up) lr := x fixed (schedule 'fixed',
      no adaptive KL change), clip_param := y (PPO ratio clip; GRAM's PPO also uses clip_param for the value clip). Entropy unchanged.
  GRAM_DISTILL_RL_ITS=r: training stops after r RL iterations; checkpoints model_<it>.pt + log_dir/dist_marks.txt lines
      'distill_end <it>', 'rl_half <it>', 'end <it>' at the last distillation iteration, after r/2 and after r RL iterations.
Usage: patch_c1c.py <gram_on_policy_runner.py>"""
import sys

R = sys.argv[1]
r = open(R, encoding="utf-8").read()


def rep(s, old, new, n=1):
    assert s.count(old) == n, (old[:80], s.count(old))
    return s.replace(old, new)


# 1) switches parsed right after the C1 dict
r = rep(r, """            self._dist = dict(n=int(os.environ["GRAM_DISTILL_ITS"]), w=int(os.environ.get("GRAM_DISTILL_WARM_ITS", "0")), std=_sd)
""", """            self._dist = dict(n=int(os.environ["GRAM_DISTILL_ITS"]), w=int(os.environ.get("GRAM_DISTILL_WARM_ITS", "0")), std=_sd)
            # 12-11 S7.47 C1c (default off): convergence-based end of distillation, conservative RL stage, fixed RL length
            self._dist.update(cap=self._dist["n"], conv=float(os.environ.get("GRAM_DISTILL_CONV", "0")), nmin=int(os.environ.get("GRAM_DISTILL_MIN", "0")),
                              win=int(os.environ.get("GRAM_DISTILL_CONV_WIN", "100")), rl=int(os.environ.get("GRAM_DISTILL_RL_ITS", "0")),
                              rl_lr=os.environ.get("GRAM_DISTILL_RL_LR", ""), rl_clip=os.environ.get("GRAM_DISTILL_RL_CLIP", ""), dl=[])
            if self._dist["conv"] > 0 or self._dist["rl"] > 0 or self._dist["rl_lr"] or self._dist["rl_clip"]:
                print(f"[DISTILL-C1C] cap {self._dist['cap']}, end rule: specialist-guided loss drop < {self._dist['conv']} per {self._dist['win']} it "
                      f"checked at k >= {self._dist['nmin']}; RL stage: lr {self._dist['rl_lr'] or 'unchanged'} fixed, clip {self._dist['rl_clip'] or 'unchanged'}, "
                      f"entropy unchanged, {self._dist['rl']} RL iterations then stop (0 = no stop)", flush=True)
""")
r = rep(r, """        elif os.environ.get("GRAM_DISTILL_WARM_ITS", "") or os.environ.get("GRAM_DISTILL_STD_FROM", ""):
            raise RuntimeError("GRAM_DISTILL_WARM_ITS / GRAM_DISTILL_STD_FROM require GRAM_DISTILL_ITS")
""", """        elif os.environ.get("GRAM_DISTILL_WARM_ITS", "") or os.environ.get("GRAM_DISTILL_STD_FROM", ""):
            raise RuntimeError("GRAM_DISTILL_WARM_ITS / GRAM_DISTILL_STD_FROM require GRAM_DISTILL_ITS")
        elif any(os.environ.get(k_, "") for k_ in ("GRAM_DISTILL_CONV", "GRAM_DISTILL_MIN", "GRAM_DISTILL_RL_ITS", "GRAM_DISTILL_RL_LR", "GRAM_DISTILL_RL_CLIP")):
            raise RuntimeError("GRAM_DISTILL_CONV / MIN / RL_ITS / RL_LR / RL_CLIP require GRAM_DISTILL_ITS")
""")
# 2) conservative RL settings at the first RL iteration
r = rep(r, """                self.alg.dphase = _ph
""", """                self.alg.dphase = _ph
                if _k == _D["n"] + _D["w"] and (_D.get("rl_lr") or _D.get("rl_clip")):   # 12-11 S7.47 C1c
                    if _D["rl_lr"]:
                        self.alg.learning_rate = float(_D["rl_lr"]); self.alg.schedule = "fixed"
                        for _pg in self.alg.optimizer.param_groups:
                            _pg["lr"] = self.alg.learning_rate
                    if _D["rl_clip"]:
                        self.alg.clip_param = float(_D["rl_clip"])
                    print(f"[DISTILL-C1C] it {it} (k {_k}): RL stage starts: lr {self.alg.learning_rate} schedule {self.alg.schedule} "
                          f"optimizer lr {[g_['lr'] for g_ in self.alg.optimizer.param_groups]} clip {self.alg.clip_param} entropy coef {self.alg.entropy_coef}", flush=True)
""")
# 3) per-iteration distillation loss + convergence check
r = rep(r, """                    self.alg.teach.set_iter(it - start_iter)
                loss_stats, update_stats = self.alg.update()
""", """                    self.alg.teach.set_iter(it - start_iter)
                _c1c = self._dist is not None and self._dist.get("conv", 0) > 0 and getattr(self.alg, "dphase", None) == "distill"
                if _c1c:   # 12-11 S7.47 C1c
                    _t1 = self.alg.teach; _s1 = (_t1.dacc[1], _t1.dn)
                loss_stats, update_stats = self.alg.update()
                if _c1c:
                    from source.algs.gram.c1c_sched import conv_decide as _cdec
                    if _t1.dn > _s1[1]:
                        self._dist["dl"].append((_t1.dacc[1] - _s1[0]) / (_t1.dn - _s1[1]))
                    _kk = it - start_iter + 1
                    _dec = _cdec(self._dist["dl"], _kk, self._dist["nmin"], self._dist["cap"], self._dist["conv"], self._dist["win"])
                    if _dec is not None:
                        print(f"[DISTILL-CONV] it {it} (k {_kk - 1}): specialist-guided distillation loss mean of the last {self._dist['win']} it {_dec['cur']:.4f}, "
                              f"previous {self._dist['win']} it {_dec['prev']:.4f}, drop {100 * _dec['drop']:.2f} % -> {'END distillation' if _dec['end'] else 'continue'} "
                              f"({_dec['why']}; rule: end if drop < {100 * self._dist['conv']:.1f} % at k >= {self._dist['nmin']}, cap {self._dist['cap']})", flush=True)
                        if _dec["end"]:
                            self._dist["n"] = _kk
""")
# 4) marked checkpoints + stop after the RL stage
r = rep(r, """            if it % self.save_interval == 0:
                self.save(os.path.join(self.log_dir, f"model_{it}.pt"))
            ep_infos.clear()
""", """            if it % self.save_interval == 0:
                self.save(os.path.join(self.log_dir, f"model_{it}.pt"))
            if self._dist is not None and self._dist.get("rl", 0) > 0:   # 12-11 S7.47 C1c
                from source.algs.gram.c1c_sched import c1c_marks as _cmk
                _k2 = it - start_iter; _mk2 = _cmk(self._dist["n"], self._dist["w"], self._dist["rl"])
                if _k2 in _mk2 and self.log_dir is not None:
                    self.save(os.path.join(self.log_dir, f"model_{it}.pt"))
                    with open(os.path.join(self.log_dir, "dist_marks.txt"), "a") as _fm:
                        _fm.write(f"{_mk2[_k2]} {it}\\n")
                    print(f"[DISTILL-MARK] it {it} (k {_k2}): {_mk2[_k2]} -> model_{it}.pt (distillation its {self._dist['n']}, warm-up {self._dist['w']}, "
                          f"RL {self._dist['rl']}); lr {self.alg.learning_rate} clip {self.alg.clip_param}", flush=True)
                if _k2 == self._dist["n"] + self._dist["w"] + self._dist["rl"] - 1:
                    print(f"[DISTILL-C1C] it {it}: RL stage of {self._dist['rl']} iterations done -> stop training", flush=True)
                    ep_infos.clear()
                    break
            ep_infos.clear()
""")
open(R, "w", encoding="utf-8").write(r)
print("patched", R)
