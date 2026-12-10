# -*- coding: utf-8 -*-
"""12-10 §7.33 C1 / C2 patch (default-off switches). Usage: patch_distill.py <gram_ppo.py> <gram_on_policy_runner.py> (in place).
C1 Parkour-in-the-Wild two-stage schedule, counted from the first iteration of this run (k = it - start_iter):
  GRAM_DISTILL_ITS=N (needs GRAM_TEACH + GRAM_TEACH_ANCHOR): k < N  -> 'distill': loss = mean over ALL samples of
      ||student mean - expert mean||^2 (16-dim sum); expert = specialist teacher on its sets (+ mirrors), anchor (generalist) on every
      other sample; no PPO / value / entropy loss, no KL learning-rate schedule (fixed lr), the critic gets no gradient.
  GRAM_DISTILL_WARM_ITS=W: N <= k < N+W -> 'warm': loss = value loss only; gradients of actor, log std and context encoder dropped
      (policy weights frozen); actor obs normaliser frozen (eval); no KL schedule.
  k >= N+W -> 'rl': plain PPO, no teacher term at all.
  GRAM_DISTILL_STD_FROM=<ckpt>: log std set to that checkpoint's log_std at k = 0 and k = N (distillation noise = reduced initial RL std).
  Adam state cleared at k = N and k = N+W.
C2 GRAM_MIRROR_LOSS_NODETACH=1 (needs GRAM_MIRROR_LOSS): mirror-loss target M mean(o, c) not detached (gradient through both sides)."""
import sys

P, R = sys.argv[1], sys.argv[2]
p = open(P, encoding="utf-8").read(); r = open(R, encoding="utf-8").read()


def rep(s, old, new, n=1):
    assert s.count(old) == n, (old[:80], s.count(old))
    return s.replace(old, new)


# ---------------- gram_ppo.py
p = rep(p, """    def loss(self, mu, obs_n, ctx, hist, rmask):
        sel, tgt = self.targets(obs_n, ctx, hist, rmask)""", """    def distill_loss(self, mu, obs_n, ctx, hist, rmask):
        \"\"\"12-10 S7.33 C1 (Parkour distillation): mean over ALL samples of ||student mean - expert mean||^2 (16-dim sum);
        expert = specialist on its set / mirror, anchor (generalist) on every other sample. Stats in dacc / dsel / dn.\"\"\"
        sel, tgt = self.targets(obs_n, ctx, hist, rmask)
        ns = ~sel
        if ns.any():
            with torch.no_grad():
                self.anchor.act(self._nrm(self._raw(obs_n, self.snorm)[ns], self.atn), ctx[ns], hist[ns], rmask[ns])
                tgt[ns] = self.anchor.action_mean
        e = (mu - tgt).pow(2).sum(-1)
        v = e.mean()
        with torch.no_grad():
            self.dacc[0] += v.item(); self.dacc[1] += (e[sel].mean().item() if sel.any() else 0.0); self.dacc[2] += (e[ns].mean().item() if ns.any() else 0.0)
            self.dsel += float(sel.float().mean()); self.dn += 1
        return v

    def loss(self, mu, obs_n, ctx, hist, rmask):
        sel, tgt = self.targets(obs_n, ctx, hist, rmask)""")
p = rep(p, """        self.beta0 = beta; self.decay_its = 0
""", """        self.beta0 = beta; self.decay_its = 0
        self.dacc = [0.0, 0.0, 0.0]; self.dsel = 0.0; self.dn = 0   # 12-10 S7.33 C1 distillation stats
""")
p = rep(p, """            # KL
            if self.desired_kl is not None and self.schedule == "adaptive":
                with torch.inference_mode():
                    kl = torch.sum(""", """            _DP = getattr(self, "dphase", None)   # 12-10 S7.33 C1: None (switch off) / distill / warm / rl
            # KL
            if self.desired_kl is not None and self.schedule == "adaptive" and _DP not in ("distill", "warm"):
                with torch.inference_mode():
                    kl = torch.sum(""")
p = rep(p, """            _TL = getattr(self, "teach", None)
            if _TL is not None:   # 12-09 S7.27 teacher guidance (mu_batch = student mean incl. gradient)""", """            _TL = getattr(self, "teach", None)
            if _TL is not None and _DP is None:   # 12-09 S7.27 teacher guidance (mu_batch = student mean incl. gradient); S7.33 C1: never in its phases""")
p = rep(p, """                _mlv = (self.actor_critic.action_mean - _ML.act(mu_batch).detach()).pow(2).mean()""",
        """                _mdt = (lambda x: x) if getattr(_ML, "nodetach", False) else (lambda x: x.detach())   # 12-10 S7.33 C2
                _mlv = (self.actor_critic.action_mean - _mdt(_ML.act(mu_batch))).pow(2).mean()""")
p = rep(p, """                    _mlv = _mlv + (self.actor_critic.action_mean - _g.act(mu_batch).detach()).pow(2).mean()""",
        """                    _mlv = _mlv + (self.actor_critic.action_mean - _mdt(_g.act(mu_batch))).pow(2).mean()""")
p = rep(p, """            # Gradient step
            self.optimizer.zero_grad()
            loss.backward()
            nn.utils.clip_grad_norm_(self.actor_critic.ac_adapt_params, self.max_grad_norm)""", """            if _DP == "distill":   # 12-10 S7.33 C1: pure supervised distillation (no RL loss)
                loss = _TL.distill_loss(mu_batch, obs_batch, context_batch, obs_history_batch, robust_masks_batch)
                if _TL.first:
                    print(f"[DISTILL] first minibatch: distillation loss {loss.item():.4f} (16-dim sum, mean over all {mu_batch.shape[0]} samples; "
                          f"specialist-guided fraction {_TL.dsel:.4f}); lr {self.learning_rate}", flush=True)
                    _TL.first = False
            elif _DP == "warm":   # 12-10 S7.33 C1: critic pre-training, policy weights frozen
                loss = self.value_loss_coef * value_loss

            # Gradient step
            self.optimizer.zero_grad()
            loss.backward()
            if _DP == "warm":
                for _p in self._dfrozen:
                    _p.grad = None
            nn.utils.clip_grad_norm_(self.actor_critic.ac_adapt_params, self.max_grad_norm)""")
open(P, "w", encoding="utf-8", newline="\n").write(p)

# ---------------- gram_on_policy_runner.py
r = rep(r, """        if float(os.environ.get("GRAM_MIRROR_LOSS", "0")) > 0:   # 12-09 S7.24: mirror loss only (no augmentation)""", """        self._dist = None   # 12-10 S7.33 C1 (Parkour two-stage), default off
        if int(os.environ.get("GRAM_DISTILL_ITS", "0")) > 0:
            assert getattr(self.alg, "teach", None) is not None and self.alg.teach.anchor is not None, "GRAM_DISTILL_ITS needs GRAM_TEACH + GRAM_TEACH_ANCHOR"
            assert int(os.environ.get("GRAM_TEACH_DECAY_ITS", "0")) == 0
            _sd = None
            if os.environ.get("GRAM_DISTILL_STD_FROM", ""):
                _sd = torch.load(os.environ["GRAM_DISTILL_STD_FROM"], map_location=self.device)["model_state_dict"]["log_std"].clone()
                assert _sd.shape == self.alg.actor_critic.log_std.shape, (_sd.shape, self.alg.actor_critic.log_std.shape)
            ac_ = self.alg.actor_critic
            self.alg._dfrozen = list(ac_.actor.parameters()) + [ac_.log_std] + list(ac_.context_encoder.parameters())
            self._dist = dict(n=int(os.environ["GRAM_DISTILL_ITS"]), w=int(os.environ.get("GRAM_DISTILL_WARM_ITS", "0")), std=_sd)
            print(f"[DISTILL] GRAM_DISTILL_ITS={self._dist['n']} GRAM_DISTILL_WARM_ITS={self._dist['w']}: iterations k < N distillation only "
                  f"(MSE to expert mean on all samples: specialists on their sets + mirrors, anchor elsewhere; no RL loss, fixed lr), "
                  f"N <= k < N+W critic warm-up (value loss only, actor / log std / context encoder frozen, actor obs normaliser frozen), "
                  f"then plain PPO without teacher; log std from GRAM_DISTILL_STD_FROM = "
                  f"{None if _sd is None else [round(float(x), 4) for x in _sd.exp()]} (std); frozen params {sum(p_.numel() for p_ in self.alg._dfrozen)}", flush=True)
        elif os.environ.get("GRAM_DISTILL_WARM_ITS", "") or os.environ.get("GRAM_DISTILL_STD_FROM", ""):
            raise RuntimeError("GRAM_DISTILL_WARM_ITS / GRAM_DISTILL_STD_FROM require GRAM_DISTILL_ITS")
        if float(os.environ.get("GRAM_MIRROR_LOSS", "0")) > 0:   # 12-09 S7.24: mirror loss only (no augmentation)""")
r = rep(r, """            print(f"[MLOSS] GRAM_MIRROR_LOSS={self.alg.mloss.coeff}: loss += coeff * MSE(mean(M o, M c), M mean(o, c).detach()) "
                  f"per PPO minibatch (rsl_rl use_mirror_loss, no augmentation; maps from legshare M)", flush=True)
""", """            print(f"[MLOSS] GRAM_MIRROR_LOSS={self.alg.mloss.coeff}: loss += coeff * MSE(mean(M o, M c), M mean(o, c).detach()) "
                  f"per PPO minibatch (rsl_rl use_mirror_loss, no augmentation; maps from legshare M)", flush=True)
            if os.environ.get("GRAM_MIRROR_LOSS_NODETACH", "0") == "1":   # 12-10 S7.33 C2
                self.alg.mloss.nodetach = True
                print("[MLOSS] GRAM_MIRROR_LOSS_NODETACH=1: target M mean(o, c) NOT detached (gradient through both sides, as Yu et al.'s code)", flush=True)
        elif os.environ.get("GRAM_MIRROR_LOSS_NODETACH", "0") == "1":
            raise RuntimeError("GRAM_MIRROR_LOSS_NODETACH requires GRAM_MIRROR_LOSS")
""")
r = rep(r, """        for it in range(start_iter, tot_iter):
            start = time.time()
""", """        for it in range(start_iter, tot_iter):
            start = time.time()
            if self._dist is not None:   # 12-10 S7.33 C1 phase for this iteration (rollout + update)
                _k = it - start_iter; _D = self._dist; _ac = self.alg.actor_critic
                _ph = "distill" if _k < _D["n"] else ("warm" if _k < _D["n"] + _D["w"] else "rl")
                if _k in (0, _D["n"]) and _D["std"] is not None:
                    with torch.no_grad():
                        _ac.log_std.copy_(_D["std"])
                if _k in (_D["n"], _D["n"] + _D["w"]) and _k > 0:
                    self.alg.optimizer.state.clear()
                if _ph == "warm":
                    self.obs_normalizer.eval()
                elif self.empirical_normalization:
                    self.obs_normalizer.train()
                if _k == _D["n"] or _k == _D["n"] + _D["w"] or _k == 0:
                    with torch.no_grad():
                        _cs = [float(sum(p_.double().sum() for p_ in m_.parameters())) for m_ in (_ac.actor, _ac.context_encoder, _ac.critic)]
                    print(f"[DISTILL] it {it} (k {_k}): phase {_ph}; actor / context-encoder / critic parameter sums {_cs[0]:.6f} / {_cs[1]:.6f} / "
                          f"{_cs[2]:.6f}; std {[round(float(x), 4) for x in _ac.log_std.exp()]}; obs normaliser training {self.obs_normalizer.training}; "
                          f"lr {self.alg.learning_rate}", flush=True)
                self.alg.dphase = _ph
""")
r = rep(r, """                if getattr(self.alg, "mloss", None) is not None and it % 100 == 0 and self.alg.mloss.loss_n:   # 12-09 S7.24""", """                _TL = getattr(self.alg, "teach", None)
                if self._dist is not None and _TL is not None and (it % 100 == 0 or (it - start_iter) in (self._dist["n"] - 1, self._dist["n"] + self._dist["w"] - 1)):
                    if _TL.dn:   # 12-10 S7.33 C1
                        print(f"[DISTILL] it {it}: phase {self.alg.dphase}; distillation loss mean {_TL.dacc[0] / _TL.dn:.4f} (specialist-guided samples "
                              f"{_TL.dacc[1] / _TL.dn:.4f}, anchor samples {_TL.dacc[2] / _TL.dn:.4f}; guided fraction {_TL.dsel / _TL.dn:.4f}) over {_TL.dn} minibatches", flush=True)
                    else:
                        print(f"[DISTILL] it {it}: phase {self.alg.dphase}; value loss {loss_stats.get('mean_value_loss', float('nan')) if isinstance(loss_stats, dict) else loss_stats}; "
                              f"lr {self.alg.learning_rate}; std {[round(float(x), 4) for x in self.alg.actor_critic.log_std.exp()]}", flush=True)
                    _TL.dacc = [0.0, 0.0, 0.0]; _TL.dsel = 0.0; _TL.dn = 0
                if getattr(self.alg, "mloss", None) is not None and it % 100 == 0 and self.alg.mloss.loss_n:   # 12-09 S7.24""")
open(R, "w", encoding="utf-8", newline="\n").write(r)
print("patched")
