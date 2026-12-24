"""12-10 S7.36 multi-task interference premises (evaluation only; default off; runner switch GRAM_M736=<out.pt>).

Installed as code/gram_wfam/source/algs/gram/m736.py; hooked into GRAMOnPolicyRunner.learn() by patch_m736.py.
Nothing is trained: no optimiser step, observation normalisers frozen (eval), storage cleared after every iteration.
The quantities are the ones our PPO computes on its own rollout batch (24 steps x num_envs):
  returns R = GAE(lambda) returns (value targets) incl. rsl_rl's time-out bootstrap, values V at collection time,
  raw advantage A_raw = R - V (= the critic's error on that sample), normalised advantage A = batch-wide (A_raw - mean) / std
  (the storage's own normalisation; robust masks are 0 under contextual_rl, so one group = the whole batch).
Sample class = dead set in the context of that step (motor entry < -1.5): none / k1..k4 / wholeleg (dead set == the 4
actuators of one leg; actuator index = 4 * type + leg, type hip/thigh/calf/wheel, leg FL/FR/RL/RR).
Episode class = dead set in the context of the episode's last step; only episodes that started after the env's first reset.
Gradients (GRAM_M736_GRAD=1): per class c, g_c = gradient of (sum over class-c samples of the PPO per-sample loss) /
(number of class-c samples), summed over the iterations of a measurement set, at the collection parameters
(ratio = 1, so the clipped surrogate's gradient = -A grad log pi). Actor: PPO clipped surrogate; critic: PPO value loss
(clipped variant if the algorithm uses it), both without coefficients; entropy term not included.
Env vars: GRAM_M736_BURN (50 iterations, no measurement: every env has reset at least once, max episode 1000 steps < 1200),
GRAM_M736_ITS (60 iterations per measurement set), GRAM_M736_SETS (3), GRAM_M736_GRAD (1), GRAM_M736_CHUNK (32768).
"""
from __future__ import annotations

import os

import torch

CLS = ["none", "k1", "k2", "k3", "k4", "wholeleg"]
SPEC = {"bFL": (8, 12), "aFL": (4, 8), "f": (4, 8, 11), "g": (3, 4, 6, 11), "e": (0, 4, 8, 12), "m": (1, 6, 13)}
GROUPS = CLS + ["spec_" + k for k in SPEC]


def classify(dead):
    """dead [B,16] bool -> class index [B] (0 none, 1..4 k dead, 5 whole leg) and dict spec name -> [B] bool."""
    k = dead.sum(-1)
    assert int(k.max()) <= 4 if k.numel() else True
    c = k.long().clone()
    for i in range(4):
        c[dead[:, [i, 4 + i, 8 + i, 12 + i]].all(-1) & (k == 4)] = 5
    sp = {n: dead[:, list(s)].all(-1) & (k == len(s)) for n, s in SPEC.items()}
    return c, sp


def group_masks(dead):
    c, sp = classify(dead)
    m = {n: c == i for i, n in enumerate(CLS)}
    m.update({"spec_" + n: v for n, v in sp.items()})
    return m


class Moments:
    def __init__(self):
        self.d = {}

    def add(self, key, x):
        x = x.double()
        a = self.d.setdefault(key, [0, 0.0, 0.0])
        a[0] += x.numel(); a[1] += float(x.sum()); a[2] += float((x * x).sum())

    def get(self, key):
        n, s, q = self.d.get(key, [0, 0.0, 0.0])
        if n == 0:
            return 0, float("nan"), float("nan")
        mu = s / n
        return n, mu, max(q / n - mu * mu, 0.0) ** 0.5


def batch_stats(mom, R, V, A, masks):
    """Accumulate per-group moments of R, A_raw = R - V, A (normalised) and |A|."""
    Ar = R - V
    mom.add("all|R", R); mom.add("all|Ar", Ar); mom.add("all|A", A); mom.add("all|absA", A.abs())
    for g, m in masks.items():
        mom.add(g + "|R", R[m]); mom.add(g + "|Ar", Ar[m]); mom.add(g + "|A", A[m]); mom.add(g + "|absA", A[m].abs())


def summarize(mom):
    out = {}
    nall, _, _ = mom.get("all|R")
    absall = mom.d.get("all|absA", [0, 0.0, 0.0])[1]
    for g in ["all"] + GROUPS:
        n, mR, sR = mom.get(g + "|R")
        _, mAr, sAr = mom.get(g + "|Ar")
        _, mA, sA = mom.get(g + "|A")
        if n == 0:
            out[g] = dict(n=0); continue
        q = mom.d[g + "|Ar"][2] / n
        out[g] = dict(n=n, share=n / nall, R_mean=mR, R_std=sR, Araw_mean=mAr, Araw_std=sAr, A_mean=mA, A_std=sA,
                      absA_share=mom.d[g + "|absA"][1] / absall, mse=q, ev=1.0 - sAr ** 2 / max(sR ** 2, 1e-12))
    return out


def per_sample_losses(ac, alg, obs, cobs, ctx, hist, rm, act, oldlp, A, R, V):
    ac.act(obs, ctx, hist, rm)
    lp = ac.get_actions_log_prob(act)
    ratio = torch.exp(lp - oldlp.squeeze(-1))
    s1 = -A * ratio
    s2 = -A * torch.clamp(ratio, 1.0 - alg.clip_param, 1.0 + alg.clip_param)
    sur = torch.max(s1, s2)
    v = ac.evaluate(cobs, ctx, hist, rm).squeeze(-1)
    if alg.use_clipped_value_loss:
        vc = V + (v - V).clamp(-alg.clip_param, alg.clip_param)
        vl = torch.max((v - R).pow(2), (vc - R).pow(2))
    else:
        vl = (R - v).pow(2)
    return sur, vl, ratio


def flat_grad(loss, params):
    g = torch.autograd.grad(loss, params, retain_graph=True, allow_unused=True)
    return torch.cat([(x if x is not None else torch.zeros_like(p)).reshape(-1) for x, p in zip(g, params)]).double()


class M736:
    def __init__(self, runner, out):
        e = os.environ.get
        self.out = out
        self.burn, self.its, self.nsets = int(e("GRAM_M736_BURN", "50")), int(e("GRAM_M736_ITS", "60")), int(e("GRAM_M736_SETS", "3"))
        self.grad, self.chunk = e("GRAM_M736_GRAD", "1") == "1", int(e("GRAM_M736_CHUNK", "32768"))
        n, dev = runner.env.num_envs, runner.device
        self.dev = dev
        self.ep = torch.zeros(n, device=dev, dtype=torch.float64); self.eplen = torch.zeros(n, device=dev)
        self.clean = torch.zeros(n, dtype=torch.bool, device=dev)
        self.res = dict(env={k: v for k, v in os.environ.items() if k.startswith("GRAM_")}, num_envs=n, burn=self.burn,
                        its=self.its, sets=[], classes=CLS, spec=SPEC)
        self.ac = runner.alg.actor_critic
        self.pnames = [k for k, p in self.ac.named_parameters() if p.requires_grad]
        self.params = [p for p in self.ac.named_parameters() if p[1].requires_grad]
        self.params = [p for _, p in self.params]
        self.res["param_names"] = self.pnames; self.res["param_sizes"] = [p.numel() for p in self.params]
        assert getattr(runner.env, "dynamic_context", False), "M736 needs the per-step context (dynamic_context)"
        self._new_set()
        print(f"[M736] GRAM_M736={out}: burn {self.burn} it, {self.nsets} sets x {self.its} it, grad {self.grad}; "
              f"{len(self.params)} parameter tensors, {sum(p.numel() for p in self.params)} values", flush=True)

    def _new_set(self):
        self.mom, self.epm = Moments(), Moments()
        self.ga = {}; self.gc = {}; self.gn = {}; self.maxr = 0.0

    def step(self, rewards, dones, ctx, it_rel):
        """after process_env_step; rewards = env rewards (no bootstrap), ctx = context of this transition."""
        self.ep += rewards.double().view(-1); self.eplen += 1
        d = (dones.view(-1) > 0)
        if d.any():
            if it_rel >= self.burn:
                sel = d & self.clean
                if sel.any():
                    m = group_masks(ctx[sel][:, -16:] < -1.5)
                    r = self.ep[sel]; L = self.eplen[sel]
                    self.epm.add("all|ret", r); self.epm.add("all|len", L)
                    for g, mm in m.items():
                        self.epm.add(g + "|ret", r[mm]); self.epm.add(g + "|len", L[mm])
            self.ep[d] = 0.0; self.eplen[d] = 0; self.clean |= d

    def after_iter(self, runner, it_rel):
        if it_rel < self.burn:
            if it_rel % 10 == 0:
                print(f"[M736] burn-in it {it_rel}", flush=True)
            return False
        s, alg = runner.alg.storage, runner.alg
        T, N = s.returns.shape[:2]
        fl = lambda x: x.clone().reshape(T * N, *x.shape[2:])
        R, V, A = fl(s.returns).squeeze(-1), fl(s.values).squeeze(-1), fl(s.advantages).squeeze(-1)
        ctx = fl(s.context)
        masks = group_masks(ctx[:, -16:] < -1.5)
        batch_stats(self.mom, R, V, A, masks)
        if self.grad:
            obs = fl(s.observations); hist = fl(s.observations_history)
            cobs = fl(s.privileged_observations) if s.privileged_observations is not None else obs
            act, oldlp, rm = fl(s.actions), fl(s.actions_log_prob), fl(s.robust_masks)
            cm = {g: masks[g] for g in CLS}
            cm["all"] = torch.ones_like(R, dtype=torch.bool)
            for a in range(0, T * N, self.chunk):
                sl = slice(a, a + self.chunk)
                sur, vl, ratio = per_sample_losses(self.ac, alg, obs[sl], cobs[sl], ctx[sl], hist[sl], rm[sl], act[sl], oldlp[sl], A[sl], R[sl], V[sl])
                self.maxr = max(self.maxr, float((ratio - 1).abs().max()))
                for g, m in cm.items():
                    mm = m[sl]
                    if not mm.any():
                        continue
                    ga = flat_grad(sur[mm].sum(), self.params); gc = flat_grad(vl[mm].sum(), self.params)
                    self.ga[g] = self.ga.get(g, 0) + ga; self.gc[g] = self.gc.get(g, 0) + gc
                    self.gn[g] = self.gn.get(g, 0) + int(mm.sum())
                del sur, vl, ratio
        k = it_rel - self.burn + 1
        if k % 10 == 0:
            print(f"[M736] set {len(self.res['sets'])} it {k}/{self.its}: samples per class "
                  + " ".join(f"{g} {self.mom.d.get(g + '|R', [0])[0]}" for g in CLS) + f"; max |ratio-1| {self.maxr:.2e}", flush=True)
        if k % self.its == 0:
            self._close_set()
            torch.save(self.res, self.out)
            print(f"[M736] saved set {len(self.res['sets'])} -> {self.out}", flush=True)
            if len(self.res["sets"]) >= self.nsets:
                return True
            self._new_set()
        return False

    def _close_set(self):
        st = dict(batch=summarize(self.mom), max_abs_ratio_minus_1=self.maxr)
        ep = {}
        for g in ["all"] + GROUPS:
            n, mu, sd = self.epm.get(g + "|ret"); _, ml, _ = self.epm.get(g + "|len")
            ep[g] = dict(n=n, ret_mean=mu, ret_std=sd, len_mean=ml)
        st["episodes"] = ep
        if self.grad:
            gs = {}
            names = [g for g in ["all"] + CLS if g in self.gn]
            G = {}
            for nm, acc in (("actor", self.ga), ("critic", self.gc)):
                vecs = {g: acc[g] / self.gn[g] for g in names}
                G[nm] = vecs
                gs[nm + "_norm"] = {g: float(v.norm()) for g, v in vecs.items()}
                cos = {}
                for g1 in names:
                    for g2 in names:
                        cos[g1 + "|" + g2] = float(torch.dot(vecs[g1], vecs[g2]) / (vecs[g1].norm() * vecs[g2].norm() + 1e-30))
                gs[nm + "_cos"] = cos
                # which parameter tensors receive this gradient at all
                off, touched = 0, []
                for name, p in zip(self.pnames, self.params):
                    if float(vecs["all"][off:off + p.numel()].abs().sum()) > 0:
                        touched.append(name)
                    off += p.numel()
                gs[nm + "_params"] = touched
            gs["n"] = dict(self.gn)
            st["grad"] = gs
        self.res["sets"].append(st)
