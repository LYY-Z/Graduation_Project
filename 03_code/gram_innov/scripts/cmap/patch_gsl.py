# -*- coding: utf-8 -*-
"""12-10 S7.33 C3: GSL (Jia et al., ICML 2022) as published, default off. Patches (backups *.bak_1210gsl):
gram_ppo.py
  + class GSLDemo: DAPG-style demo term of the official code (SeanJia/GSL README, garage VPG._train / _train_policy):
      max_adv = advs.max().detach() once per update; i counts the PPO minibatches of the update; when i % freq == 0 one demo
      minibatch (bs samples, shuffled endless pass over the demo set, last partial batch kept, as garage BatchDataset) and
      loss -= exp(log pi(a_demo | s_demo)).mean() * coef * max_adv  (log pi summed over the 16 action dims).
  + class GSLCollector: offline demo collection (garage store_demos + "if d.env_infos['success'].any()" filter): rollout with
      the loaded policy (stochastic, executed actions), whole episodes kept only if successful; no update.
  update(): begin() before the minibatch loop; term added before the gradient step (only when the C1 phase switch is off);
      optional std floor after enforce_minimum_std (GRAM_GSL_MINSTD).
gram_on_policy_runner.py
  GRAM_GSL=<demo.pt> [GRAM_GSL_COEF 0.5, GRAM_GSL_BS 64, GRAM_GSL_FREQ 4, GRAM_GSL_MINSTD unset]
  GRAM_GSL_COLLECT=<out.pt> GRAM_GSL_COLLECT_STEPS=<n> [GRAM_GSL_EXCLUDE=8+12;9+13;...]
"""
import shutil, sys

R = sys.argv[1] if len(sys.argv) > 1 else "code/gram_wfam/source/algs/gram"
PPO, RUN = f"{R}/gram_ppo.py", f"{R}/gram_on_policy_runner.py"

CLS = '''class GSLDemo:
    """12-10 S7.33 C3 GSL (Jia et al. 2022; official code SeanJia/GSL README, garage VPG._train / _train_policy), default off.
    begin(advantages): max_adv = advantages.max().detach() (the advantages the PPO loss uses), minibatch counter i = 0.
    term(ac): called once per PPO minibatch; when i % freq == 0 returns exp(log pi(a_demo | s_demo)).mean() * coef * max_adv
    for one demo minibatch (caller subtracts it from the loss), else None. log pi = sum over the 16 action dims of the
    student's Gaussian at (demo obs normalized with the student's current statistics, demo context). Demo minibatches: a
    shuffled pass over the demo set in chunks of bs (last partial chunk kept), reshuffled every pass (garage BatchDataset)."""

    def __init__(self, path, snorm, device, coef, bs, freq, minstd, hist_len):
        d = torch.load(path, map_location=device)
        self.obs, self.ctx, self.act = d["obs"].float().to(device), d["ctx"].float().to(device), d["act"].float().to(device)
        assert self.obs.shape[1] == 53 and self.ctx.shape[1] == 30 and self.act.shape[1] == 16 and len(self.obs) == len(self.ctx) == len(self.act)
        self.n = self.obs.shape[0]; self.info = d.get("info", {})
        self.snorm, self.dev, self.coef, self.bs, self.freq, self.minstd, self.H = snorm, device, float(coef), int(bs), int(freq), minstd, int(hist_len)
        self.perm = None; self.pos = 0; self.npass = 0
        self.max_adv = None; self.i = 0; self.first = True
        self.st = dict(n=0, dens=0.0, lp=0.0, lpmin=float("inf"), lpmax=-float("inf"), term=0.0, madv=0.0, nonfinite=0)

    def _next_idx(self):
        if self.perm is None or self.pos >= self.n:
            self.perm = torch.randperm(self.n, device=self.dev); self.pos = 0; self.npass += 1
        idx = self.perm[self.pos: self.pos + self.bs]; self.pos += self.bs
        return idx

    def begin(self, advantages):
        self.max_adv = advantages.max().detach(); self.i = 0

    def demo_logp(self, ac, idx):
        n = self.snorm
        o = (self.obs[idx] - n._mean) / (n._std + n.eps) if hasattr(n, "_mean") else self.obs[idx]
        B = len(idx)
        hist = torch.zeros(B, self.H, o.shape[1], device=self.dev); rm = torch.zeros(B, 1, device=self.dev)
        ac.act(o, self.ctx[idx], hist, rm)
        return ac.distribution.log_prob(self.act[idx]).sum(-1)

    def term(self, ac):
        use = self.i % self.freq == 0
        self.i += 1
        if not use:
            return None
        idx = self._next_idx()
        lp = self.demo_logp(ac, idx)
        dens = torch.exp(lp)
        t = dens.mean() * self.coef * self.max_adv
        with torch.no_grad():
            s = self.st; s["n"] += 1; s["dens"] += float(dens.mean()); s["lp"] += float(lp.mean())
            s["lpmin"] = min(s["lpmin"], float(lp.min())); s["lpmax"] = max(s["lpmax"], float(lp.max()))
            s["term"] += float(t); s["madv"] += float(self.max_adv); s["nonfinite"] += int(not torch.isfinite(t).item())
        if self.first:
            print(f"[GSL] first demo minibatch: {len(idx)} demos, log pi mean {float(lp.mean()):.3f} (min {float(lp.min()):.3f}, max {float(lp.max()):.3f}), "
                  f"density mean {float(dens.mean()):.4e}, max_adv {float(self.max_adv):.4f}, term coef*max_adv*mean density {float(t):.4e}", flush=True)
            self.first = False
        return t

    def report(self, it):
        s = self.st
        if s["n"]:
            print(f"[GSL] it {it}: {s['n']} demo minibatches; log pi mean {s['lp'] / s['n']:.3f} (min {s['lpmin']:.3f}, max {s['lpmax']:.3f}); "
                  f"density mean {s['dens'] / s['n']:.4e}; max_adv mean {s['madv'] / s['n']:.4f}; term mean {s['term'] / s['n']:.4e}; "
                  f"non-finite terms {s['nonfinite']}; demo passes {self.npass}", flush=True)
        self.st = dict(n=0, dens=0.0, lp=0.0, lpmin=float("inf"), lpmax=-float("inf"), term=0.0, madv=0.0, nonfinite=0)


class GSLCollector:
    """12-10 S7.33 C3 offline demo collection (GSL store_demos + success filter). record() before env.step (raw obs = the
    normalized obs mapped back with the frozen statistics, the policy context, the executed (sampled) action); after_step()
    closes finished episodes. An episode is kept only if it is NOT the env's first (random initial episode length), ended by
    the time limit (time_outs) and the body is upright at its last recorded step (raw projected gravity z <= upz), and its
    dead set (context motor dims < -1.5 at the last step) is not in exclude. Stops once >= target kept steps."""

    def __init__(self, num_envs, max_len, snorm, device, target, exclude, upz=-0.9):
        E, T = num_envs, int(max_len) + 2
        self.E, self.T, self.snorm, self.dev, self.target, self.upz = E, T, snorm, device, int(target), float(upz)
        self.bo = torch.zeros(E, T, 53, device=device); self.bc = torch.zeros(E, T, 30, device=device); self.ba = torch.zeros(E, T, 16, device=device)
        self.ptr = torch.zeros(E, dtype=torch.long, device=device); self.firstep = torch.ones(E, dtype=torch.bool, device=device)
        self.ex = []
        for s in exclude:
            m = torch.zeros(16, dtype=torch.bool, device=device); m[list(s)] = True; self.ex.append(m)
        self.out_o, self.out_c, self.out_a, self.lens = [], [], [], []
        self.cnt = dict(ended=0, first=0, terminated=0, not_upright=0, excluded=0, kept=0, overflow=0)
        self.kept_steps = 0

    def record(self, obs_n, ctx, actions):
        n = self.snorm
        raw = obs_n * (n._std + n.eps) + n._mean if hasattr(n, "_mean") else obs_n
        p = self.ptr.clamp(max=self.T - 1); ar = torch.arange(self.E, device=self.dev)
        self.bo[ar, p] = raw; self.bc[ar, p] = ctx; self.ba[ar, p] = actions
        self.cnt["overflow"] += int((self.ptr >= self.T - 1).sum()); self.ptr += 1

    def after_step(self, dones, time_outs):
        d = (dones > 0).view(-1)
        if not d.any():
            return
        to = (time_outs > 0).view(-1)
        for e in d.nonzero(as_tuple=False).view(-1).tolist():
            L = int(self.ptr[e]); self.cnt["ended"] += 1
            if self.firstep[e]:
                self.cnt["first"] += 1
            elif not bool(to[e]):
                self.cnt["terminated"] += 1
            elif float(self.bo[e, L - 1, 5]) > self.upz:
                self.cnt["not_upright"] += 1
            elif any(bool(((self.bc[e, L - 1, -16:] < -1.5) == m).all()) for m in self.ex):
                self.cnt["excluded"] += 1
            elif self.kept_steps < self.target:
                self.out_o.append(self.bo[e, :L].cpu()); self.out_c.append(self.bc[e, :L].cpu()); self.out_a.append(self.ba[e, :L].cpu())
                self.lens.append(L); self.kept_steps += L; self.cnt["kept"] += 1
        self.ptr[d] = 0; self.firstep[d] = False

    def done(self):
        return self.kept_steps >= self.target

    def save(self, path, info):
        info = dict(info); info.update(counts=dict(self.cnt), kept_steps=self.kept_steps, episode_lengths=list(self.lens))
        torch.save(dict(obs=torch.cat(self.out_o), ctx=torch.cat(self.out_c), act=torch.cat(self.out_a), info=info), path)


class GRAMPPO(PPO):'''

GEN_OLD = "        generator = self.storage.mini_batch_generator(self.num_mini_batches, self.num_learning_epochs)\n"
GEN_NEW = ("        _GS_ = getattr(self, \"gsl\", None)   # 12-10 S7.33 C3 GSL, default off\n"
           "        if _GS_ is not None:\n"
           "            _GS_.begin(self.storage.advantages)\n" + GEN_OLD)
GS_OLD = "            # Gradient step\n            self.optimizer.zero_grad()\n            loss.backward()\n            if _DP == \"warm\":\n"
GS_NEW = ("            if _GS_ is not None and _DP is None:   # 12-10 S7.33 C3: loss -= coef * max_adv * mean demo density (every freq-th minibatch)\n"
          "                _gt = _GS_.term(self.actor_critic)\n"
          "                if _gt is not None:\n"
          "                    loss = loss - _gt\n" + GS_OLD)
MS_OLD = "                self.actor_critic.enforce_minimum_std()\n"
MS_NEW = (MS_OLD + "                if _GS_ is not None and _GS_.minstd is not None:   # 12-10 S7.33 C3 variant: std floor (garage min_std)\n"
          "                    self.actor_critic.log_std.data.clamp_(min=math.log(_GS_.minstd))\n")

R_SET_OLD = "        # settings\n        self.robust_mask_update_every = self.cfg[\"robust_mask_update_every\"]\n"
R_SET_NEW = ('''        if os.environ.get("GRAM_GSL", "") or os.environ.get("GRAM_GSL_COLLECT", ""):   # 12-10 S7.33 C3 GSL, default off
            assert (getattr(self.alg.actor_critic, "legshare", False) or getattr(self.alg.actor_critic, "mirror_avg", False)) and num_obs == 53 and num_context == 30 and self.env.num_actions == 16
            assert self.policy_cfg.get("act_from_context", True) and not self.cfg["train_and_finetune"] and self.empirical_normalization
            assert not os.environ.get("GRAM_TEACH", "") and os.environ.get("GRAM_SYM_AUG", "0") != "1" and float(os.environ.get("GRAM_MIRROR_LOSS", "0")) == 0
            assert int(os.environ.get("GRAM_DISTILL_ITS", "0")) == 0 and not (os.environ.get("GRAM_GSL", "") and os.environ.get("GRAM_GSL_COLLECT", ""))
        if os.environ.get("GRAM_GSL", ""):
            from source.algs.gram.gram_ppo import GSLDemo
            _ms = os.environ.get("GRAM_GSL_MINSTD", "")
            self.alg.gsl = GSLDemo(os.environ["GRAM_GSL"], self.obs_normalizer, self.device, float(os.environ.get("GRAM_GSL_COEF", "0.5")),
                                   int(os.environ.get("GRAM_GSL_BS", "64")), int(os.environ.get("GRAM_GSL_FREQ", "4")),
                                   float(_ms) if _ms else None, self.obs_history_length)
            print(f"[GSL] GRAM_GSL={os.environ['GRAM_GSL']}: {self.alg.gsl.n} demo samples ({self.alg.gsl.info.get('sources', '')}); "
                  f"loss -= {self.alg.gsl.coef} * max_adv * mean exp(log pi(a_demo|s_demo)) on one demo minibatch of {self.alg.gsl.bs} "
                  f"every {self.alg.gsl.freq} PPO minibatches (i % freq == 0); std floor {self.alg.gsl.minstd}", flush=True)
        elif os.environ.get("GRAM_GSL_MINSTD", "") or os.environ.get("GRAM_GSL_COEF", "") or os.environ.get("GRAM_GSL_BS", "") or os.environ.get("GRAM_GSL_FREQ", ""):
            raise RuntimeError("GRAM_GSL_MINSTD / COEF / BS / FREQ require GRAM_GSL")
        if not os.environ.get("GRAM_GSL_COLLECT", "") and (os.environ.get("GRAM_GSL_COLLECT_STEPS", "") or os.environ.get("GRAM_GSL_EXCLUDE", "")):
            raise RuntimeError("GRAM_GSL_COLLECT_STEPS / GRAM_GSL_EXCLUDE require GRAM_GSL_COLLECT")

''' + R_SET_OLD)
R_LOOP_OLD = "        for it in range(start_iter, tot_iter):\n"
R_LOOP_NEW = ('''        _gc = None   # 12-10 S7.33 C3 demo collection (no update), default off
        if os.environ.get("GRAM_GSL_COLLECT", ""):
            from source.algs.gram.gram_ppo import GSLCollector
            _exs = [[int(a) for a in s_.split("+")] for s_ in os.environ.get("GRAM_GSL_EXCLUDE", "").split(";") if s_.strip()]
            self.obs_normalizer.eval(); self.critic_obs_normalizer.eval()
            _gc = GSLCollector(self.env.num_envs, self.env.unwrapped.max_episode_length, self.obs_normalizer, self.device,
                               int(os.environ["GRAM_GSL_COLLECT_STEPS"]), _exs)
            print(f"[GSL-COLLECT] GRAM_GSL_COLLECT={os.environ['GRAM_GSL_COLLECT']}: target {_gc.target} kept steps, {self.env.num_envs} envs, "
                  f"max episode length {self.env.unwrapped.max_episode_length}; keep = not first episode, time-out, raw gravity z <= {_gc.upz} at "
                  f"the last step, dead set not in {_exs}; obs normaliser frozen; stochastic actions; no update", flush=True)
''' + R_LOOP_OLD)
R_STEP_OLD = ("                    actions = self.alg.act(obs, critic_obs, obs_history, robust_masks)\n"
              "                    obs, rewards, dones, infos = self.env.step(actions)\n")
R_STEP_NEW = ("                    actions = self.alg.act(obs, critic_obs, obs_history, robust_masks)\n"
              "                    if _gc is not None:\n"
              "                        _gc.record(obs, self.alg.context, actions)\n"
              "                    obs, rewards, dones, infos = self.env.step(actions)\n"
              "                    if _gc is not None:\n"
              "                        _gc.after_step(dones, infos[\"time_outs\"])\n")
R_UPD_OLD = "            if it >= finetune_start_iter:\n                loss_stats, update_stats = self.alg.finetune()\n"
R_UPD_NEW = ('''            if _gc is not None:   # 12-10 S7.33 C3: collection only
                self.alg.storage.clear()
                if (it - start_iter) % 10 == 0 or _gc.done():
                    print(f"[GSL-COLLECT] it {it}: kept steps {_gc.kept_steps} / {_gc.target}; episodes {_gc.cnt}", flush=True)
                if _gc.done():
                    _gc.save(os.environ["GRAM_GSL_COLLECT"], dict(iterations=it - start_iter + 1, num_envs=self.env.num_envs,
                             env={k: v for k, v in os.environ.items() if k.startswith("GRAM_")}))
                    print(f"[GSL-COLLECT] saved {os.environ['GRAM_GSL_COLLECT']}", flush=True)
                    return
                continue
''' + R_UPD_OLD)
R_REP_OLD = "                _TL = getattr(self.alg, \"teach\", None)\n                if _TL is not None and it % 100 == 0:   # 12-09 S7.27\n"
R_REP_NEW = ("                if getattr(self.alg, \"gsl\", None) is not None and it % 100 == 0:   # 12-10 S7.33 C3\n"
             "                    self.alg.gsl.report(it)\n" + R_REP_OLD)


def sub(txt, old, new, name):
    assert txt.count(old) == 1, (name, txt.count(old))
    return txt.replace(old, new)


p = open(PPO, encoding="utf-8").read()
assert "class GSLDemo" not in p
p = sub(p, "class GRAMPPO(PPO):", CLS, "cls")
p = sub(p, GEN_OLD, GEN_NEW, "gen"); p = sub(p, GS_OLD, GS_NEW, "grad"); p = sub(p, MS_OLD, MS_NEW, "minstd")
if "\nimport math" not in p:
    p = sub(p, "import torch\nimport torch.nn as nn\n", "import math\n\nimport torch\nimport torch.nn as nn\n", "math")
r = open(RUN, encoding="utf-8").read()
assert "GRAM_GSL" not in r
r = sub(r, R_SET_OLD, R_SET_NEW, "set"); r = sub(r, R_LOOP_OLD, R_LOOP_NEW, "loop"); r = sub(r, R_STEP_OLD, R_STEP_NEW, "step")
r = sub(r, R_UPD_OLD, R_UPD_NEW, "upd"); r = sub(r, R_REP_OLD, R_REP_NEW, "rep")
if len(sys.argv) > 2 and sys.argv[2] == "write":
    shutil.copy(PPO, PPO + ".bak_1210gsl"); shutil.copy(RUN, RUN + ".bak_1210gsl")
open(PPO + (".gsl_new" if len(sys.argv) <= 2 else ""), "w", encoding="utf-8").write(p)
open(RUN + (".gsl_new" if len(sys.argv) <= 2 else ""), "w", encoding="utf-8").write(r)
print("patched" if len(sys.argv) > 2 else "dry run: wrote *.gsl_new")
