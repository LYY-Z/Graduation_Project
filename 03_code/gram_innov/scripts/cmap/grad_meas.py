"""12-12 §7.55.3 Part B (default off, GRAM_GRADMEAS=<out.json>): gradient measurement on ONE rollout batch, no optimizer step.
Runner hooks: record(storage) before every act (episode fault draw of each env = fault_family.kmask.any(-1));
step(runner, k) after compute_returns: k < GRAM_GRADMEAS_WARM (default 50) -> storage.clear(), no update (warm-up so that the
episodes are spread over their 1000 steps); k == WARM -> measure on that batch, write json, return True (runner returns: no update,
no checkpoint save). Obs / critic-obs normalizers are put in eval mode at the start (no running-statistics update).
Definitions (N = all samples of the batch, 24 x num_envs; advantages = storage.advantages as normalized by compute_returns):
  l_i = max(-A_i r_i, -A_i clip(r_i, 1 +- clip)) - entropy_coef * H_i   (r_i = exp(logp_i - logp_old_i), H_i = policy entropy of sample i)
  g_rl = grad (1/N) sum_i l_i ; part P: g_P = grad (1/N) sum_{i in P} l_i  -> sum over the 4 parts = g_rl exactly.
  parts: nofault (episode draw empty), prefault (draw non-empty, actor context shows no dead motor yet),
         post_teacher (TeachLoss.targets selects the sample: context dead set = a teacher set or its mirror),
         post_other (context shows a dead motor, not selected).
  g_imit = grad beta * (1/n_sel) sum_{i in sel} ||mu_i - teacher_i||^2   (beta from TeachLoss; training uses the same form per minibatch).
Parameter groups: trunk = actor.net without its last Linear; head = last Linear; log_std. Parameters are compared bit-for-bit
(torch.equal on every actor_critic state tensor) before and after; assertion error if any differs."""
import json, os, torch


def split_grads(lvec, masks, params, n):
    """lvec (N,) per-sample loss with graph; masks dict name -> (N,) bool. Returns dict name -> list of grads of (1/n) sum_mask lvec."""
    out = {}
    for k, m in masks.items():
        if m.any():
            g = torch.autograd.grad(lvec[m].sum() / n, params, retain_graph=True, allow_unused=True)
            out[k] = [torch.zeros_like(p) if x is None else x for p, x in zip(params, g)]
        else:
            out[k] = [torch.zeros_like(p) for p in params]
    return out


def flat(gs, idx=None):
    return torch.cat([g.reshape(-1) for i, g in enumerate(gs) if idx is None or i in idx])


def cos(a, b):
    na, nb = a.norm(), b.norm()
    return float((a @ b) / (na * nb)) if na > 0 and nb > 0 else float("nan")


class GradMeas:
    def __init__(self, runner, ff):
        assert ff is not None, "GRAM_GRADMEAS needs the fault family (kmask)"
        self.ff, self.out = ff, os.environ["GRAM_GRADMEAS"]; self.warm = int(os.environ.get("GRAM_GRADMEAS_WARM", "50"))
        runner.obs_normalizer.eval(); runner.critic_obs_normalizer.eval()
        print(f"[GRADMEAS] on: warm-up {self.warm} rollouts without update, then one measured batch -> {self.out}; normalizers frozen", flush=True)

    def record(self, storage):
        if getattr(storage, "gm_draw", None) is None:
            storage.gm_draw = torch.zeros(storage.num_transitions_per_env, storage.num_envs, dtype=torch.bool, device=storage.device)
        storage.gm_draw[storage.step] = self.ff.kmask.any(-1).to(storage.device)

    def step(self, runner, k):
        if k < self.warm:
            runner.alg.storage.clear(); return False
        alg = runner.alg; ac = alg.actor_critic; st = alg.storage; TL = getattr(alg, "teach", None)
        assert TL is not None, "GRAM_GRADMEAS needs GRAM_TEACH"
        before = {n: v.detach().clone() for n, v in ac.state_dict().items()}
        net = ac.actor.net; lin = [m for m in net if isinstance(m, torch.nn.Linear)]
        trunk = [p for m in lin[:-1] for p in m.parameters()]; head = list(lin[-1].parameters()); params = trunk + head + [ac.log_std]
        G = {"trunk": range(len(trunk)), "head": range(len(trunk), len(trunk) + len(head)), "log_std": [len(params) - 1], "all": None}
        F = lambda x: x.flatten(0, 1)
        obs, hist, act_, olp, adv, ctx, rm, draw = (F(st.observations), F(st.observations_history), F(st.actions), F(st.actions_log_prob),
                                                    F(st.advantages), F(st.context), F(st.robust_masks), F(st.gm_draw))
        ct_ = getattr(alg, "context_true", None)   # D1: storage context = [actor (deployable) | critic (true)] -> actor part, as in update()
        if ct_ is not None and ctx.shape[-1] == 2 * ct_.shape[-1]:
            ctx = ctx[:, : ct_.shape[-1]]
        N = obs.shape[0]; sel_all = torch.zeros(N, dtype=torch.bool, device=obs.device); tgt_all = torch.zeros(N, 16, device=obs.device)
        for s in range(0, N, 16384):
            e = slice(s, min(N, s + 16384)); a_, b_ = TL.targets(obs[e], ctx[e], hist[e], rm[e]); sel_all[e] = a_; tgt_all[e] = b_
        n_sel = int(sel_all.sum())
        acc = {k: [torch.zeros_like(p) for p in params] for k in ("rl", "imit", "nofault", "prefault", "post_teacher", "post_other")}
        cnt = dict.fromkeys(("nofault", "prefault", "post_teacher", "post_other"), 0); sums = dict(sur=0.0, ent=0.0, imit=0.0, ratio_dev=0.0)
        for s in range(0, N, 16384):
            e = slice(s, min(N, s + 16384))
            ac.act(obs[e], ctx[e], hist[e], rm[e]); lp = ac.get_actions_log_prob(act_[e]); mu = ac.action_mean; H = ac.entropy
            H = H.sum(-1) if H.dim() > 1 else H
            r = torch.exp(lp - olp[e].squeeze(-1)); A = adv[e].squeeze(-1)
            l = torch.max(-A * r, -A * torch.clamp(r, 1 - alg.clip_param, 1 + alg.clip_param)) - alg.entropy_coef * H
            dead = (ctx[e][:, -16:] < -1.5).any(-1); sl = sel_all[e]   # 12-12 fix: motor block = LAST 16 of the actor context (as TeachLoss.masks)
            m = {"nofault": ~draw[e], "prefault": draw[e] & ~dead, "post_teacher": dead & sl, "post_other": dead & ~sl}
            assert int(sum(v.long() for v in m.values()).max()) == 1 and int(sum(v.long() for v in m.values()).min()) == 1, "parts overlap / miss"
            for k_, g in split_grads(l, m, params, N).items():
                acc[k_] = [a + b for a, b in zip(acc[k_], g)]; cnt[k_] += int(m[k_].sum())
            if n_sel and sl.any():
                li = TL.beta * (mu[sl] - tgt_all[e][sl]).pow(2).sum(-1).sum() / n_sel
                g = torch.autograd.grad(li, params, allow_unused=True); acc["imit"] = [a + (torch.zeros_like(a) if b is None else b) for a, b in zip(acc["imit"], g)]
                sums["imit"] += float(li)
            sums["sur"] += float(l.sum() / N); sums["ent"] += float(H.sum() / N); sums["ratio_dev"] = max(sums["ratio_dev"], float((r - 1).abs().max()))
        assert cnt["post_teacher"] == n_sel, f"GRADMEAS: guided samples {n_sel} != dead & guided {cnt['post_teacher']} (context slice?)"
        acc["rl"] = [sum(x) for x in zip(*[acc[k] for k in ("nofault", "prefault", "post_teacher", "post_other")])]
        after = ac.state_dict()
        assert all(torch.equal(before[n], after[n]) for n in before), "GRADMEAS: parameters changed"
        res = dict(N=N, counts=cnt, n_guided=n_sel, guided_in_post_teacher=cnt["post_teacher"] == n_sel, beta=TL.beta, entropy_coef=alg.entropy_coef,
                   clip=alg.clip_param, rl_loss=sums["sur"], entropy_mean=sums["ent"], imit_loss=sums["imit"], max_abs_ratio_minus_1=sums["ratio_dev"],
                   robust_mask_frac=float(rm.float().mean()), params_identical=True, groups={})
        for gn, idx in G.items():
            ix = None if idx is None else set(idx); v = {k: flat(acc[k], ix) for k in acc}
            res["groups"][gn] = dict(norms={k: float(v[k].norm()) for k in v}, cos_imit={k: cos(v["imit"], v[k]) for k in v if k != "imit"},
                                     sum_parts_minus_rl=float((v["nofault"] + v["prefault"] + v["post_teacher"] + v["post_other"] - v["rl"]).norm()))
        if os.environ.get("GRAM_GRADMEAS_CLIPCHECK", "0") == "1":   # 12-12: runtime check of the update()'s clip calls (no step)
            res["clipcheck"] = self.clipcheck(alg, ac, params, obs, hist, act_, olp, adv, ctx, rm, sel_all, tgt_all, n_sel)
            assert all(torch.equal(before[n], ac.state_dict()[n]) for n in before), "GRADMEAS: parameters changed (clipcheck)"
        json.dump(res, open(self.out, "w"), indent=1); print(f"[GRADMEAS] done -> {self.out}: {json.dumps(res['groups']['all'])}", flush=True)
        return True

    @staticmethod
    def clipcheck(alg, ac, params, obs, hist, act_, olp, adv, ctx, rm, sel_all, tgt_all, n_sel):
        """Two 'minibatches' (first two quarters of the batch, in storage order): loss = surrogate mean - entropy_coef * entropy mean
        + beta * mean_guided ||mu - teacher||^2 (actor part of the training loss; value loss omitted: critic only). backward(), then the
        same three clip calls as gram_ppo.update() on the same actor_critic attributes, each wrapped to count the parameters it
        receives. Reports actor grad norm (actor.net + log_std) before / after. No optimizer step; grads zeroed at the end."""
        import torch.nn as nn
        N = obs.shape[0]; B = N // 4; out = []
        an = lambda: float(torch.cat([p.grad.reshape(-1) for p in params if p.grad is not None]).norm()) if any(p.grad is not None for p in params) else 0.0
        for mb in range(2):
            e = slice(mb * B, (mb + 1) * B)
            for p in ac.parameters(): p.grad = None
            ac.act(obs[e], ctx[e], hist[e], rm[e]); lp = ac.get_actions_log_prob(act_[e]); mu = ac.action_mean; H = ac.entropy
            H = H.sum(-1) if H.dim() > 1 else H
            r = torch.exp(lp - olp[e].squeeze(-1)); A = adv[e].squeeze(-1)
            loss = torch.max(-A * r, -A * torch.clamp(r, 1 - alg.clip_param, 1 + alg.clip_param)).mean() - alg.entropy_coef * H.mean()
            sl = sel_all[e]
            if sl.any():
                loss = loss + alg.teach.beta * (mu[sl] - tgt_all[e][sl]).pow(2).sum(-1).mean()
            loss.backward(); g0 = an(); rec = {"actor_grad_norm_before": g0}
            for nm in ("ac_adapt_params", "ac_robust_params", "context_params"):
                if nm == "ac_robust_params" and ac.robust_as_zeros:
                    continue
                cnt = [0]
                def gen(it, cnt=cnt):
                    for p in it:
                        cnt[0] += 1; yield p
                tn = nn.utils.clip_grad_norm_(gen(getattr(ac, nm)), alg.max_grad_norm)
                rec[nm] = {"params_received": cnt[0], "returned_total_norm": float(tn)}
            rec["actor_grad_norm_after"] = an(); out.append(rec)
            print(f"[GRADMEAS-CLIP] minibatch {mb + 1}: {rec}", flush=True)
        for p in ac.parameters(): p.grad = None
        return out
