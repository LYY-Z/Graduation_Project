# Copyright (C) 2024-2025 Mitsubishi Electric Research Laboratories (MERL)
# Copyright (C) 2021 ETH Zurich, NVIDIA CORPORATION
#
# SPDX-License-Identifier: BSD-3-Clause

"""GRAM PPO."""


from __future__ import annotations

import math
import os   # 12-10 S7.33 C3c

import torch
import torch.nn as nn
import torch.optim as optim
from rsl_rl.algorithms import PPO

from source.algs.gram.gram_rollout_storage import GRAMRolloutStorage


class SymLR:
    """12-08 S1: left-right mirror of the GRAM-W policy interface (maps validated in P8 / ca_eval.py).
    obs 53 = ang vel 3 | gravity 3 | cmd vx vy wz | 12 leg joint pos (rel) | 16 joint vel | 16 last actions;
    joints ordered hip FL FR RL RR, thigh x4, calf x4, wheel x4; context 30 = mass | friction | 12 joint bias | 16 motor.
    Stored observations are empirically normalized: mirror in raw space, renormalize with the current statistics
    (without updating them)."""

    def __init__(self, obs_norm, cobs_norm, device, frame="M"):
        # 12-09 §7.21: index / sign lists taken from legshare.py's left-right frame M (one source; identical to the
        # 12-08 literals, checked in tmp/isfix_unit.py). Actions = the 16 joint-velocity slots of the obs map (21..36).
        from source.algs.gram.legshare import _maps, _compose
        _m = _maps()
        if frame == "MS":   # 12-09 S7.28: composition M then S (they commute; checked in tmp/aug4_unit.py)
            op, os_ = _compose((_m["M"][0], _m["M"][1]), (_m["S"][0], _m["S"][1]))
            cp, cs = _compose((_m["M"][2], _m["M"][3]), (_m["S"][2], _m["S"][3]))
        else:
            op, os_, cp, cs = _m[frame]
        self.frame = frame
        pm = [i - 21 for i in op[21:37]]
        sv = list(os_[21:37])
        T_ = lambda v: torch.tensor(v, device=device)
        self.op, self.os, self.ap, self.as_, self.cp, self.cs = T_(op), T_(os_).float(), T_(pm), T_(sv).float(), T_(cp), T_(cs).float()
        self.norms = {"a": obs_norm, "c": cobs_norm}
        self.n_upd = 0; self.loss_acc = 0.0; self.loss_n = 0
        # 12-09 §7.21 B: GRAM_SYM_AUG_ISFIX=1 (default off) -> the mirrored half's old log-prob is the log-prob of the
        # mirrored action under the OLD policy (snapshot at the start of update(), before any step) at the mirrored
        # obs / context, instead of a copy of the original sample's old log-prob (rsl_rl).
        import os
        self.isfix = os.environ.get("GRAM_SYM_AUG_ISFIX", "0") == "1"

    def old_logp_mirror(self, ac, old_sd, obs_m, ctx_m, hist, masks, act_m):
        """log-prob of act_m under the old parameters old_sd at (obs_m, ctx_m); ac's current parameters are restored in place
        (load_state_dict copies into the same tensors, so the optimizer's references stay valid)."""
        with torch.no_grad():
            cur = {k: v.detach().clone() for k, v in ac.state_dict().items()}
            ac.load_state_dict(old_sd)
            ac.act(obs_m, ctx_m, hist, masks)
            lp = ac.get_actions_log_prob(act_m)
            ac.load_state_dict(cur)
        return lp

    def obs(self, x, which):
        n = self.norms[which]
        if not hasattr(n, "_mean"):
            return x[:, self.op] * self.os
        raw = x * (n._std + n.eps) + n._mean
        m = raw[:, self.op] * self.os
        return (m - n._mean) / (n._std + n.eps)

    def act(self, a):
        return a[:, self.ap] * self.as_

    def ctx(self, c):
        return c[:, self.cp] * self.cs


class TeachLoss:
    """12-09 S7.27: teacher guidance. For minibatch samples whose dead set (actor context motor dims < -1.5, i.e. the true
    health; healthy before onset) equals a teacher's set D, or its left-right mirror M(D): beta * mean over those samples of
    ||student mean - teacher mean||^2 (sum over the 16 actions). Teacher = the specialist's actor (no grad) on the same raw obs /
    context renormalized with the teacher's own obs statistics; for the mirror set the target is M^-1 teacher(M o, M c), M = M^-1."""

    def __init__(self, entries, snorm, device, beta, make_teacher):
        from source.algs.gram.legshare import _maps
        op, os_, cp, cs = _maps()["M"]
        T_ = lambda v: torch.tensor(v, device=device)
        self.op, self.os, self.cp, self.cs = T_(op), T_(os_).float(), T_(cp), T_(cs).float()
        self.ap, self.as_ = T_([i - 21 for i in op[21:37]]), T_(list(os_[21:37])).float()
        self.snorm, self.beta, self.dev = snorm, beta, device
        self.sets, self.msets, self.acs, self.tnorms, self.names = [], [], [], [], []
        for sset, path in entries:
            m = torch.zeros(16, dtype=torch.bool, device=device); m[list(sset)] = True
            ac, tn = make_teacher(path)
            self.sets.append(m); self.msets.append(m[self.ap]); self.acs.append(ac); self.tnorms.append(tn)
            self.names.append("+".join(str(a) for a in sset))
        # 12-13 coordinator (b), default off: GRAM_TEACH_SELFMIR=1 lets a self-mirror teacher (set == its mirror) use its direct path only
        self.selfm = [bool(torch.equal(s_, ms_)) for s_, ms_ in zip(self.sets, self.msets)]
        if os.environ.get("GRAM_TEACH_SELFMIR", "0") == "1" and any(self.selfm):
            assert not os.environ.get("GRAM_TEACH_LIST", ""), "GRAM_TEACH_SELFMIR: not wired together with GRAM_TEACH_LIST"
            print(f"[TEACH-SELFMIR] GRAM_TEACH_SELFMIR=1: self-mirror teachers {[n for n, f in zip(self.names, self.selfm) if f]} "
                  f"use the direct path only (no mirror-side target)", flush=True)
        else:
            self.selfm = [False] * len(self.sets)
            for i in range(len(self.sets)):
                assert not torch.equal(self.sets[i], self.msets[i]), "set equal to its mirror not supported"
        self.loss_acc = 0.0; self.loss_n = 0; self.sur_acc = 0.0; self.sur_n = 0; self.cnt = torch.zeros(len(self.sets), 2); self.nsamp = 0; self.first = True
        # 12-10 S7.29 (e)/(f), default off: anchor = frozen policy that guides every sample NOT guided by a specialist teacher;
        # decay = beta * max(0, 1 - k / decay_its), k = iterations since the start of this fine-tune (set_iter)
        self.anchor = None; self.atn = None; self.abeta = 0.0; self.aacc = 0.0; self.an = 0; self.alast = 0.0
        self.beta0 = beta; self.decay_its = 0
        self.healthy = False; self.abeta0 = 0.0; self.hacc = 0.0; self.hn = 0; self.hfirst = True   # 12-10 S7.40 (default off)
        self.dacc = [0.0, 0.0, 0.0]; self.dsel = 0.0; self.dn = 0   # 12-10 S7.33 C1 distillation stats
        # 12-13 plan item 14 (13-R), default off: GRAM_TEACH_LIST="<teacher set>=<combo>,<combo>;..." extends teacher i to its list combos
        self.lsets = [[] for _ in self.sets]; self.lnames = [[] for _ in self.sets]
        _tl = os.environ.get("GRAM_TEACH_LIST", "")
        if _tl:
            for _part in _tl.split(";"):
                _t, _cs = _part.split("=")
                _i = self.names.index("+".join(str(a) for a in sorted(int(x) for x in _t.split("+"))))
                for _c in _cs.split(","):
                    m = torch.zeros(16, dtype=torch.bool, device=device); m[[int(x) for x in _c.split("+")]] = True
                    self.lsets[_i].append((m, m[self.ap])); self.lnames[_i].append(_c)
            _all = [s_ for s_ in self.sets] + [s_ for s_ in self.msets] + [p_ for l_ in self.lsets for q_ in l_ for p_ in q_]
            for _a in range(len(_all)):
                for _b in range(_a + 1, len(_all)):
                    assert not torch.equal(_all[_a], _all[_b]), "GRAM_TEACH_LIST: guided sets must be pairwise distinct"
            print(f"[TEACH-LIST] GRAM_TEACH_LIST: " + " | ".join(f"{n}: {', '.join(l)}" for n, l in zip(self.names, self.lnames)) +
                  " (direct side; mirrors of each list combo go to the mirrored teacher)", flush=True)

    def set_anchor(self, ac, tn, abeta):
        self.anchor, self.atn, self.abeta = ac, tn, float(abeta)
        self.abeta0 = float(abeta)   # 12-10 S7.40

    def set_iter(self, k):
        if self.decay_its > 0:
            self.beta = self.beta0 * max(0.0, 1.0 - k / self.decay_its)
            if self.healthy:   # 12-10 S7.40: the healthy-only anchor decays the same way
                self.abeta = self.abeta0 * max(0.0, 1.0 - k / self.decay_its)

    @staticmethod
    def _raw(x, n):
        return x * (n._std + n.eps) + n._mean if hasattr(n, "_mean") else x

    @staticmethod
    def _nrm(raw, n):
        return (raw - n._mean) / (n._std + n.eps) if hasattr(n, "_mean") else raw

    def masks(self, ctx):
        dead = ctx[:, -16:] < -1.5
        out = [((dead == s).all(-1), (dead == ms).all(-1)) for s, ms in zip(self.sets, self.msets)]
        if any(getattr(self, "lsets", [])):   # 12-13 plan item 14 (13-R): OR in the teacher's list combos (and mirrors)
            for i, l_ in enumerate(self.lsets):
                d_, m_ = out[i]
                for ls, lms in l_:
                    d_ = d_ | (dead == ls).all(-1); m_ = m_ | (dead == lms).all(-1)
                out[i] = (d_, m_)
        if any(getattr(self, "selfm", [])):   # 12-13 GRAM_TEACH_SELFMIR: self-mirror teachers have no mirror side
            out = [(d_, torch.zeros_like(m_)) if f_ else (d_, m_) for (d_, m_), f_ in zip(out, self.selfm)]
        return out

    def targets(self, obs_n, ctx, hist, rmask):
        """returns (sel, target): sel (N,) bool samples with a teacher; target (N, 16) teacher mean (zeros elsewhere)."""
        if getattr(self, "fast", None) is None:
            self.fast = os.environ.get("GRAM_TEACH_FAST", "0") == "1"
            if self.fast:
                print("[TEACH-FAST] GRAM_TEACH_FAST=1: same teacher forwards on the same subsets; masks stacked, one host sync per minibatch", flush=True)
        if self.fast:
            return self._targets_fast(obs_n, ctx, hist, rmask)
        N = obs_n.shape[0]; sel = torch.zeros(N, dtype=torch.bool, device=obs_n.device); tgt = torch.zeros(N, 16, device=obs_n.device)
        raw = self._raw(obs_n, self.snorm)
        with torch.no_grad():
            for i, (d_, m_) in enumerate(self.masks(ctx)):
                ac, tn = self.acs[i], self.tnorms[i]
                if d_.any():
                    ac.act(self._nrm(raw[d_], tn), ctx[d_], hist[d_], rmask[d_]); tgt[d_] = ac.action_mean; sel |= d_
                if m_.any():
                    ac.act(self._nrm(raw[m_][:, self.op] * self.os, tn), ctx[m_][:, self.cp] * self.cs, hist[m_], rmask[m_])
                    tgt[m_] = ac.action_mean[:, self.ap] * self.as_; sel |= m_
                self.cnt[i, 0] += float(d_.sum()); self.cnt[i, 1] += float(m_.sum())
        self.nsamp += N
        return sel, tgt

    def _targets_fast(self, obs_n, ctx, hist, rmask):
        """12-13 GRAM_TEACH_FAST: as targets(), same forwards / order; keeps the stacked masks in self._M for the per-teacher sums."""
        N = obs_n.shape[0]; ms = self.masks(ctx); T = len(ms)
        tgt = torch.zeros(N, 16, device=obs_n.device)
        if T == 0:
            self._M = None; self.nsamp += N
            return torch.zeros(N, dtype=torch.bool, device=obs_n.device), tgt
        M = torch.stack([torch.stack([d_, m_]) for d_, m_ in ms]).reshape(2 * T, N)
        nz = M.nonzero(); cl = M.sum(-1).tolist()                      # the one host sync
        sp = torch.split(nz[:, 1], cl)
        raw = self._raw(obs_n, self.snorm)
        with torch.no_grad():
            for i in range(T):
                ac, tn = self.acs[i], self.tnorms[i]
                if cl[2 * i]:
                    ix = sp[2 * i]
                    ac.act(self._nrm(raw.index_select(0, ix), tn), ctx.index_select(0, ix), hist.index_select(0, ix), rmask.index_select(0, ix))
                    tgt[ix] = ac.action_mean
                if cl[2 * i + 1]:
                    ix = sp[2 * i + 1]
                    ac.act(self._nrm(raw.index_select(0, ix)[:, self.op] * self.os, tn), ctx.index_select(0, ix)[:, self.cp] * self.cs,
                           hist.index_select(0, ix), rmask.index_select(0, ix))
                    tgt[ix] = ac.action_mean[:, self.ap] * self.as_
                self.cnt[i, 0] += float(cl[2 * i]); self.cnt[i, 1] += float(cl[2 * i + 1])
        self.nsamp += N; self._M = M
        return M.any(0), tgt

    def anchor_loss(self, mu, obs_n, ctx, hist, rmask, sel):
        """12-10 S7.29 (e): mean over samples with sel False of ||student mean - anchor mean||^2 (anchor: no grad)."""
        ns = ~sel
        if self.healthy:   # 12-10 S7.40: only samples with no dead actuator in the context (healthy so far)
            ns = ns & ~(ctx[:, -16:] < -1.5).any(-1)
            fr = float(ns.float().mean()); self.hacc += fr; self.hn += 1
            if self.hfirst:
                print(f"[TEACH-HEALTHY] first minibatch: guided (healthy) fraction {fr:.4f} of {ns.shape[0]} samples, anchor beta {self.abeta:.4f}", flush=True)
                self.hfirst = False
        if not ns.any():
            return mu.sum() * 0.0
        with torch.no_grad():
            self.anchor.act(self._nrm(self._raw(obs_n, self.snorm)[ns], self.atn), ctx[ns], hist[ns], rmask[ns])
            at = self.anchor.action_mean
        va = (mu[ns] - at).pow(2).sum(-1).mean()
        self.aacc += va.item(); self.an += 1; self.alast = va.item()
        return va

    def distill_loss(self, mu, obs_n, ctx, hist, rmask):
        """12-10 S7.33 C1 (Parkour distillation): mean over ALL samples of ||student mean - expert mean||^2 (16-dim sum);
        expert = specialist on its set / mirror, anchor (generalist) on every other sample. Stats in dacc / dsel / dn."""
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
        sel, tgt = self.targets(obs_n, ctx, hist, rmask)
        if getattr(self, "pert", None) is None:   # 12-12 A3-d (default off): per-teacher imitation distance
            self.pert = os.environ.get("GRAM_TEACH_PERT", "0") == "1"; self.pacc = torch.zeros(len(self.sets), 2, 2)
        if self.pert:
            from source.algs.gram.teach_pert import per_teacher_sums
            if getattr(self, "fast", False) and getattr(self, "_M", None) is not None:   # 12-13 GRAM_TEACH_FAST: same sums as one matrix product
                with torch.no_grad():
                    _Mf = self._M.float(); _e = (mu - tgt).pow(2).sum(-1)
                    self.pacc += torch.stack([_Mf @ _e, _Mf.sum(-1)], -1).reshape(len(self.sets), 2, 2).cpu()
            else:
                self.pacc += per_teacher_sums(mu, tgt, self.masks(ctx))
        if self.anchor is not None:
            ext = self.abeta * self.anchor_loss(mu, obs_n, ctx, hist, rmask, sel)
            if not sel.any():
                return ext
            v = (mu[sel] - tgt[sel]).pow(2).sum(-1).mean()
            self.loss_acc += v.item(); self.loss_n += 1
            return self.beta * v + ext
        if not sel.any():
            return mu.sum() * 0.0
        v = (mu[sel] - tgt[sel]).pow(2).sum(-1).mean()
        self.loss_acc += v.item(); self.loss_n += 1
        return self.beta * v


class GSLDemo:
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
        self.form = os.environ.get("GRAM_GSL_FORM", "density")   # 12-10 S7.33 C3c (default: density = C3)
        assert self.form in ("density", "logp"), self.form
        self.gradchk = os.environ.get("GRAM_GSL_GRADCHK", "0") == "1"; self.nupd = 0; self.chk_done = 0
        # 12-10 S7.33 C3d (official code): raw advantages for max_adv, sigma upper bound (both default off)
        self.rawadv = os.environ.get("GRAM_GSL_RAWADV", "0") == "1"
        self.maxstd = float(os.environ["GRAM_GSL_MAXSTD"]) if os.environ.get("GRAM_GSL_MAXSTD", "") else None
        print(f"[GSL] C3d switches: raw-advantage max_adv {self.rawadv}; sigma bounds min {minstd} max {self.maxstd}", flush=True)
        print(f"[GSL] form {self.form}: term = coef * max_adv * mean " + ("exp(log pi)" if self.form == "density" else "log pi")
              + f" (log pi summed over 16 dims); gradchk {self.gradchk}", flush=True)

    def _next_idx(self):
        if self.perm is None or self.pos >= self.n:
            self.perm = torch.randperm(self.n, device=self.dev); self.pos = 0; self.npass += 1
        idx = self.perm[self.pos: self.pos + self.bs]; self.pos += self.bs
        return idx

    def begin(self, advantages):
        self.max_adv = advantages.max().detach(); self.i = 0
        self.nupd += 1   # 12-10 S7.33 C3c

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
        t = (dens.mean() if self.form == "density" else lp.mean()) * self.coef * self.max_adv   # 12-10 S7.33 C3c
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


class GRAMPPO(PPO):

    def init_extras(
        self,
        context,
        adversary_policy,
        env,
        train_and_finetune,
        num_learning_epochs_finetune,
        history_loss_actions,
        history_loss_robust_as_zeros,
        history_loss_adapt_only,
        history_loss_epinet_separate,
        history_lr,
        adversary_update_every,
    ):

        self.context = context
        self.storage.init_extras(context)

        self.train_and_finetune = train_and_finetune
        if num_learning_epochs_finetune is not None:
            self.num_learning_epochs_finetune = num_learning_epochs_finetune
        else:
            self.num_learning_epochs_finetune = self.num_learning_epochs

        self.history_loss_actions = history_loss_actions
        self.history_loss_robust_as_zeros = history_loss_robust_as_zeros
        self.history_loss_adapt_only = history_loss_adapt_only
        self.history_loss_epinet_separate = history_loss_epinet_separate
        self.history_lr = history_lr

        self.adversary_policy = adversary_policy

        self.env = env

        self.since_adversary_update = 0
        self.adversary_update_every = adversary_update_every
        self.adversary_lr = self.learning_rate

        self.optimizer = optim.Adam(self.actor_critic.opt_params, lr=self.learning_rate)
        self.adversary_optimizer = optim.Adam(self.adversary_policy.parameters(), lr=self.adversary_lr)
        self.history_optimizer = optim.Adam(self.actor_critic.history_params, lr=self.history_lr)

    def init_storage(
        self,
        num_envs,
        num_transitions_per_env,
        obs_history_length,
        actor_obs_shape,
        critic_obs_shape,
        action_shape,
        adversary_action_shape,
    ):
        self.storage = GRAMRolloutStorage(
            num_envs,
            num_transitions_per_env,
            obs_history_length,
            actor_obs_shape,
            critic_obs_shape,
            action_shape,
            adversary_action_shape,
            self.device,
        )
        self.transition = GRAMRolloutStorage.Transition()

    def process_env_step(self, rewards, dones, infos):
        # [innov 12-09 §7.15] GRAM_CAT=1: store the soft-termination probability delta of this transition (extras["cat_delta"],
        # context_env_wrapper.py) for the GAE / return recursion; the time-out bootstrap gamma * V(s_t) of rsl_rl is scaled by
        # (1 - delta). Everything else (resets, episode bookkeeping, actor_critic.reset) uses the real dones. Off: unchanged.
        if getattr(self.storage, "cat_delta", None) is None or "cat_delta" not in infos:
            return super().process_env_step(rewards, dones, infos)
        d = infos["cat_delta"].to(self.device).float()
        self.storage.cat_delta[self.storage.step].copy_(d.view(-1, 1))
        st = getattr(self, "_cat_stats", None)
        if st is None:
            st = self._cat_stats = {"n": 0, "d": 0.0, "pos": 0.0, "done": 0.0, "steps": 0}
        st["d"] += float(d.sum()); st["pos"] += float((d > 0).float().sum()); st["done"] += float((dones > 0).float().sum())
        st["n"] += d.numel(); st["steps"] += 1
        if st["steps"] % (250 * self.storage.num_transitions_per_env) == 0 or st["steps"] == 10 * self.storage.num_transitions_per_env:
            print(f"[CAT] it~{st['steps'] // self.storage.num_transitions_per_env}: mean delta {st['d'] / st['n']:.4f}, "
                  f"share of env-steps with delta > 0 {st['pos'] / st['n']:.4f}, real done rate {st['done'] / st['n']:.4f} "
                  f"(since last line)", flush=True)
            st.update({"n": 0, "d": 0.0, "pos": 0.0, "done": 0.0})
        if "time_outs" in infos:
            infos = dict(infos)
            infos["time_outs"] = infos["time_outs"].to(self.device).float() * (1.0 - d)
        return super().process_env_step(rewards, dones, infos)

    def act(self, obs, critic_obs, obs_history, robust_masks):
        # Compute the actions and values
        self.transition.actions = self.actor_critic.act(obs, self.context, obs_history, robust_masks).detach()
        self.transition.values = self.actor_critic.evaluate(
            critic_obs, self.context if getattr(self, "context_true", None) is None else self.context_true, obs_history, robust_masks
        ).detach()
        self.transition.actions_log_prob = self.actor_critic.get_actions_log_prob(self.transition.actions).detach()
        self.transition.action_mean = self.actor_critic.action_mean.detach()
        self.transition.action_sigma = self.actor_critic.action_std.detach()
        # need to record obs and critic_obs before env.step()
        self.transition.observations = obs
        self.transition.critic_observations = critic_obs
        self.transition.observations_history = obs_history
        # Compute adversary stats
        self.transition.adversary_actions = self.adversary_policy.act(obs).detach()
        self.transition.adversary_log_prob = self.adversary_policy.get_actions_log_prob(
            self.transition.adversary_actions
        ).detach()
        self.transition.adversary_mean = self.adversary_policy.action_mean.detach()
        self.transition.adversary_sigma = self.adversary_policy.action_std.detach()

        adversary_masks = self.adversary_policy.generate_adversary_masks(obs).detach()
        self.transition.adversary_masks = adversary_masks * robust_masks
        self.transition.robust_masks = robust_masks

        self.adversary_update_sim(self.transition.adversary_actions, self.transition.adversary_masks)

        return self.transition.actions

    def adversary_update_sim(self, adversary_actions, adversary_masks):
        adversary_cfg = self.env.unwrapped.event_manager.get_term_cfg("adversary_push")
        adversary_cfg.params["adversary_actions"] = self.adversary_policy.angle_to_vector(adversary_actions)
        adversary_cfg.params["adversary_masks"] = adversary_masks

    def compute_returns(self, last_critic_obs, obs_history, robust_masks):
        last_values = self.actor_critic.evaluate(last_critic_obs, self.context if getattr(self, "context_true", None) is None else self.context_true,
                                                 obs_history, robust_masks).detach()
        self.storage.compute_returns(last_values, self.gamma, self.lam)

    def update(self):
        mean_value_loss = 0
        mean_surrogate_loss = 0
        mean_history_loss = 0

        mean_latent_error_l2 = 0
        mean_latent_error_kl = 0

        mean_latent_l2 = 0
        mean_latent_abs = 0
        mean_latent_max = 0
        mean_latent_std = 0

        mean_adversary_l2 = 0
        mean_adversary_abs = 0
        mean_adversary_max = 0

        mean_uncertainty_metric = 0

        if getattr(self, "sym", None) is not None and int(os.environ.get("GRAM_SYM_RATIO_PROBE", "0")) > 0:   # 12-11 S7.47 X1c probe counters
            self.sym.pr_mb = -1; self.sym.pr_upd = getattr(self.sym, "pr_upd", -1) + 1
        if getattr(self, "sym", None) is not None and self.sym.isfix:   # 12-09 §7.21 B: old-policy snapshot (no step taken yet)
            # (the actor-critic cannot be deep-copied: it holds a generator) -> keep a copy of its state and swap it in
            self._sym_old = {k: v.detach().clone() for k, v in self.actor_critic.state_dict().items()}
        _GS_ = getattr(self, "gsl", None)   # 12-10 S7.33 C3 GSL, default off
        if _GS_ is not None:
            if _GS_.rawadv:   # 12-10 S7.33 C3d: un-normalised advantages (official center_adv=False)
                _raw_ = (self.storage.returns - self.storage.values).detach()
                if _GS_.nupd == 0:
                    print(f"[GSL] first update: max raw advantage {float(_raw_.max()):.4f} vs max normalised {float(self.storage.advantages.max()):.4f}", flush=True)
                _GS_.begin(_raw_)
            else:
                _GS_.begin(self.storage.advantages)
            if _GS_.maxstd is not None and _GS_.nupd == 1:
                with torch.no_grad():
                    _b_ = self.actor_critic.log_std.exp().tolist()
                    self.actor_critic.log_std.data.clamp_(min=math.log(_GS_.minstd) if _GS_.minstd is not None else -1e9, max=math.log(_GS_.maxstd))
                    print(f"[GSL] sigma before clamp {[round(x, 4) for x in _b_]} -> after {[round(x, 4) for x in self.actor_critic.log_std.exp().tolist()]}", flush=True)
        generator = self.storage.mini_batch_generator(self.num_mini_batches, self.num_learning_epochs)
        _CF = os.environ.get("GRAM_CLIP_FIX", "0") == "1"   # 12-13 plan item 23 (default off): every minibatch, each group clipped
        _GN = None
        if os.environ.get("GRAM_GRADNORM_LOG", "0") == "1":   # 12-13 plan item 23 (default off, read only): pre-clip grad norms
            from source.algs.gram.clipfix import GradNormLog
            if getattr(self, "_gnlog", None) is None:
                self._gnlog = GradNormLog()
            _GN = self._gnlog; _GN.begin(self)
        for (
            obs_batch,
            obs_history_batch,
            critic_obs_batch,
            rewards_batch,
            dones_batch,
            actions_batch,
            target_values_batch,
            advantages_batch,
            returns_batch,
            old_actions_log_prob_batch,
            old_mu_batch,
            old_sigma_batch,
            adversary_masks_batch,
            adversary_actions_batch,
            old_adversary_log_prob_batch,
            old_adversary_mu_batch,
            old_adversary_sigma_batch,
            context_batch,
            robust_masks_batch,
        ) in generator:
            ctx_c_batch = context_batch
            if getattr(self, "context_true", None) is not None and context_batch.shape[-1] == 2 * self.context_true.shape[-1]:
                ctx_c_batch = context_batch[..., self.context_true.shape[-1]:]; context_batch = context_batch[..., : self.context_true.shape[-1]]
            if os.environ.get("GRAM_PAN_OFFICIAL", "0") == "1":   # 12-11 S7.47 E4: TOPPO per-task normalisation inside the minibatch
                from source.algs.gram.pan import pan_mb_normalize
                advantages_batch = pan_mb_normalize(advantages_batch, self.storage.pan_task.flatten(0, 1)[self.storage._last_idx])
            _SYM = getattr(self, "sym", None)
            if _SYM is not None:   # 12-08 S1: append the left-right mirrored copy (rsl-rl-lib 5.5.1 Symmetry.augment_batch)
                B_ = obs_batch.shape[0]
                _GS = [_SYM] + list(getattr(self, "sym_extra", []))   # 12-09 S7.28: [M] or [M, S, MS]
                _K = 1 + len(_GS)
                _rep = lambda x: x.repeat(_K, *([1] * (x.dim() - 1)))
                _orig = (obs_batch, critic_obs_batch, actions_batch, context_batch, ctx_c_batch, obs_history_batch, robust_masks_batch,
                         target_values_batch, advantages_batch, returns_batch, old_actions_log_prob_batch)
                if _SYM.n_upd == 0:
                    with torch.no_grad():
                        e_ = [(_SYM.obs(_SYM.obs(obs_batch, "a"), "a") - obs_batch).abs().max().item(),
                              (_SYM.obs(_SYM.obs(critic_obs_batch, "c"), "c") - critic_obs_batch).abs().max().item(),
                              (_SYM.act(_SYM.act(actions_batch)) - actions_batch).abs().max().item(),
                              (_SYM.ctx(_SYM.ctx(context_batch)) - context_batch).abs().max().item(),
                              (_SYM.ctx(_SYM.ctx(ctx_c_batch)) - ctx_c_batch).abs().max().item()]
                    print(f"[SYM] mirror twice = identity check, max abs error obs {e_[0]:.2e} critic obs {e_[1]:.2e} actions {e_[2]:.2e} "
                          f"actor ctx {e_[3]:.2e} critic ctx {e_[4]:.2e}; minibatch {B_} -> {2 * B_}; obs {tuple(obs_batch.shape)} "
                          f"critic obs {tuple(critic_obs_batch.shape)} ctx {tuple(context_batch.shape)} hist {tuple(obs_history_batch.shape)}", flush=True)
                    assert max(e_) < 1e-3, e_
                    if _K == 4:   # 12-09 S7.28: S twice = identity, M and S commute, MS = M then S, on this minibatch
                        _S, _MS = _GS[1], _GS[2]
                        e4 = [(_S.obs(_S.obs(obs_batch, "a"), "a") - obs_batch).abs().max().item(),
                              (_S.act(_S.act(actions_batch)) - actions_batch).abs().max().item(),
                              (_S.ctx(_S.ctx(context_batch)) - context_batch).abs().max().item(),
                              (_S.obs(_SYM.obs(obs_batch, "a"), "a") - _SYM.obs(_S.obs(obs_batch, "a"), "a")).abs().max().item(),
                              (_MS.obs(obs_batch, "a") - _S.obs(_SYM.obs(obs_batch, "a"), "a")).abs().max().item(),
                              (_MS.act(actions_batch) - _S.act(_SYM.act(actions_batch))).abs().max().item(),
                              (_MS.ctx(context_batch) - _S.ctx(_SYM.ctx(context_batch))).abs().max().item()]
                        print(f"[SYM4] group checks max abs error: SS obs {e4[0]:.2e} act {e4[1]:.2e} ctx {e4[2]:.2e} | MS-SM obs {e4[3]:.2e} "
                              f"| MS vs S(M) obs {e4[4]:.2e} act {e4[5]:.2e} ctx {e4[6]:.2e}; minibatch {B_} -> {_K * B_}", flush=True)
                        assert max(e4) < 1e-3, e4
                _same_c = ctx_c_batch is context_batch
                obs_batch = torch.cat([obs_batch] + [g.obs(obs_batch, "a") for g in _GS], 0)
                critic_obs_batch = torch.cat([critic_obs_batch] + [g.obs(critic_obs_batch, "c") for g in _GS], 0)
                actions_batch = torch.cat([actions_batch] + [g.act(actions_batch) for g in _GS], 0)
                _cb = context_batch
                context_batch = torch.cat([_cb] + [g.ctx(_cb) for g in _GS], 0)
                ctx_c_batch = context_batch if _same_c else torch.cat([ctx_c_batch] + [g.ctx(ctx_c_batch) for g in _GS], 0)
                obs_history_batch, robust_masks_batch = _rep(obs_history_batch), _rep(robust_masks_batch)
                target_values_batch, advantages_batch, returns_batch = _rep(target_values_batch), _rep(advantages_batch), _rep(returns_batch)
                if _SYM.isfix:
                    _lpm = _SYM.old_logp_mirror(self.actor_critic, self._sym_old, obs_batch[B_:], context_batch[B_:], obs_history_batch[B_:],
                                                robust_masks_batch[B_:], actions_batch[B_:])
                    old_actions_log_prob_batch = torch.cat([old_actions_log_prob_batch, _lpm.reshape(-1, *old_actions_log_prob_batch.shape[1:])], 0)
                else:
                    old_actions_log_prob_batch = _rep(old_actions_log_prob_batch)
                _SYM.n_upd += 1
            self.actor_critic.act(obs_batch, context_batch, obs_history_batch, robust_masks_batch)
            actions_log_prob_batch = self.actor_critic.get_actions_log_prob(actions_batch)
            value_batch = self.actor_critic.evaluate(
                critic_obs_batch, ctx_c_batch, obs_history_batch, robust_masks_batch
            )
            mu_batch = self.actor_critic.action_mean
            sigma_batch = self.actor_critic.action_std
            entropy_batch = self.actor_critic.entropy
            if _SYM is not None:   # KL / entropy on the original samples only (as rsl-rl-lib 5.5.1); mirror loss logged, not trained
                with torch.no_grad():
                    if _SYM.n_upd == 1:   # 12-09 §7.21: first minibatch, before any gradient step -> ratios should be 1 where old log-prob is right
                        _r = (actions_log_prob_batch - torch.squeeze(old_actions_log_prob_batch)).exp()
                        print(f"[SYM] first minibatch before any step (ISFIX {int(_SYM.isfix)}): max |ratio-1| original half "
                              f"{(_r[:B_] - 1).abs().max().item():.2e} mirrored half {(_r[B_:] - 1).abs().max().item():.2e}; "
                              f"mirrored half outside clip {((_r[B_:] - 1).abs() > self.clip_param).float().mean().item():.3f}", flush=True)
                    _PRN = int(os.environ.get("GRAM_SYM_RATIO_PROBE", "0"))
                    if _PRN > 0:   # 12-11 S7.47 X1c ratio probe (printing only)
                        _SYM.pr_mb += 1
                        if _SYM.pr_upd % _PRN == 0 and _SYM.pr_mb in (0, self.num_mini_batches):
                            from source.algs.gram.sym_probe import half_stats as _hs
                            _st = _hs(actions_log_prob_batch, old_actions_log_prob_batch, advantages_batch, B_, self.clip_param)
                            _dm = mu_batch[B_:2 * B_] - _SYM.act(mu_batch[:B_])
                            print(f"[SYMPROBE] update {_SYM.pr_upd} minibatch {_SYM.pr_mb} ({'before any step' if _SYM.pr_mb == 0 else 'after ' + str(_SYM.pr_mb) + ' steps'}; ISFIX {int(_SYM.isfix)}): "
                                  f"ratio mean / p5 / p95 / clipped surrogate: original {_st['orig'][0]:.4f} / {_st['orig'][1]:.4f} / {_st['orig'][2]:.4f} / {_st['orig'][3]:+.5f} | "
                                  f"mirrored {_st['mirr'][0]:.4f} / {_st['mirr'][1]:.4f} / {_st['mirr'][2]:.4f} / {_st['mirr'][3]:+.5f} | "
                                  f"mirror metric mean|mu(Mo)-M mu(o)| {_dm.abs().mean().item():.5f} mean sq {_dm.pow(2).mean().item():.5f}", flush=True)
                    _SYM.loss_acc += (mu_batch[B_:2 * B_] - _SYM.act(mu_batch[:B_])).pow(2).mean().item(); _SYM.loss_n += 1
                mu_batch, sigma_batch, entropy_batch = mu_batch[:B_], sigma_batch[:B_], entropy_batch[:B_]

            _DP = getattr(self, "dphase", None)   # 12-10 S7.33 C1: None (switch off) / distill / warm / rl
            # KL
            if self.desired_kl is not None and self.schedule == "adaptive" and _DP not in ("distill", "warm"):
                with torch.inference_mode():
                    kl = torch.sum(
                        torch.log(sigma_batch / old_sigma_batch + 1.0e-5)
                        + (torch.square(old_sigma_batch) + torch.square(old_mu_batch - mu_batch))
                        / (2.0 * torch.square(sigma_batch))
                        - 0.5,
                        axis=-1,
                    )
                    kl_mean = torch.mean(kl)
                    if getattr(self, "vrho", None) is not None:   # 12-12 §7.58
                        self.vrho.kl_add(kl_mean)

                    if kl_mean > self.desired_kl * 2.0:
                        self.learning_rate = max(1e-5, self.learning_rate / 1.5)
                    elif kl_mean < self.desired_kl / 2.0 and kl_mean > 0.0:
                        self.learning_rate = min(1e-2, self.learning_rate * 1.5)

                    for param_group in self.optimizer.param_groups:
                        param_group["lr"] = self.learning_rate

            # Surrogate loss
            ratio = torch.exp(actions_log_prob_batch - torch.squeeze(old_actions_log_prob_batch))
            surrogate = -torch.squeeze(advantages_batch) * ratio
            surrogate_clipped = -torch.squeeze(advantages_batch) * torch.clamp(
                ratio, 1.0 - self.clip_param, 1.0 + self.clip_param
            )
            surrogate_loss = torch.max(surrogate, surrogate_clipped).mean()

            # Value function loss
            if self.use_clipped_value_loss:
                value_clipped = target_values_batch + (value_batch - target_values_batch).clamp(
                    -self.clip_param, self.clip_param
                )
                value_losses = (value_batch - returns_batch).pow(2)
                value_losses_clipped = (value_clipped - returns_batch).pow(2)
                value_loss = torch.max(value_losses, value_losses_clipped).mean()
            else:
                value_loss = (returns_batch - value_batch).pow(2).mean()

            loss = surrogate_loss + self.value_loss_coef * value_loss - self.entropy_coef * entropy_batch.mean()
            _VR = getattr(self, "vrho", None); _vr_tlv = None   # 12-12 §7.58 V-rho (default off)
            _TL = getattr(self, "teach", None)
            if _TL is not None and _DP is None:   # 12-09 S7.27 teacher guidance (mu_batch = student mean incl. gradient); S7.33 C1: never in its phases
                _tlv = _TL.loss(mu_batch, obs_batch, context_batch, obs_history_batch, robust_masks_batch)
                if _TL.first:
                    if os.environ.get("GRAM_TEACH_CHECKCTX", "0") == "1":   # 12-12 P1-1 smoke (default off)
                        _cd = context_batch[:, :-16]; _cc = ctx_c_batch[:, :-16]
                        _hm = context_batch[:, -16:] >= -1.5
                        print(f"[TEACH-CTX] TeachLoss context width {context_batch.shape[-1]} (critic context width {ctx_c_batch.shape[-1]}, same object "
                              f"{ctx_c_batch is context_batch}); max batch std of non-motor dims: teacher input {_cd.std(0).max().item():.3e}, "
                              f"critic true {_cc.std(0).max().item():.3e}; healthy-motor dims distinct values in teacher input "
                              f"{torch.unique(context_batch[:, -16:][_hm]).numel()}", flush=True)
                    print(f"[TEACH] first minibatch: {int(_TL.cnt.sum())} of {_TL.nsamp} samples guided, beta * loss {_tlv.item():.4f}", flush=True)
                    if _TL.anchor is not None:   # 12-10 S7.29 (e)
                        print(f"[TEACH-ANCHOR] first minibatch: anchor loss (unweighted, on the {_TL.nsamp - int(_TL.cnt.sum())} "
                              f"non-guided samples) {_TL.alast:.6f} x anchor beta {_TL.abeta}", flush=True)
                    _TL.first = False
                _TL.sur_acc += surrogate_loss.item(); _TL.sur_n += 1
                _vr_tlv = _tlv
                if _VR is None or _VR.inf:   # rho finite: the teacher term is applied by _VR.backward (capped)
                    loss = loss + _tlv
            _ML = getattr(self, "mloss", None)
            if _ML is not None:   # 12-09 S7.24 mirror loss (rsl_rl Symmetry.compute_loss with use_mirror_loss, no augmentation):
                # coeff * MSE(mean(M o, M c), M mean(o, c).detach()); gradient only through the mirrored branch
                _ob, _cbm, _hbm, _mbm = obs_batch, context_batch, obs_history_batch, robust_masks_batch
                if _SYM is not None:   # 12-11 S7.47 X1e (only reachable with GRAM_SYM_AUG_MLOSS=1): original half of the augmented batch
                    _ob, _cbm, _hbm, _mbm = obs_batch[:B_], context_batch[:B_], obs_history_batch[:B_], robust_masks_batch[:B_]
                self.actor_critic.act(_ML.obs(_ob, "a"), _ML.ctx(_cbm), _hbm, _mbm)
                _mdt = (lambda x: x) if getattr(_ML, "nodetach", False) else (lambda x: x.detach())   # 12-10 S7.33 C2
                _mlv = (self.actor_critic.action_mean - _mdt(_ML.act(mu_batch))).pow(2).mean()
                for _g in getattr(self, "mloss_extra", []):   # 12-09 S7.28 v2 GRAM_MIRROR_LOSS_GROUP=4: S and MS terms
                    self.actor_critic.act(_g.obs(_ob, "a"), _g.ctx(_cbm), _hbm, _mbm)
                    _mlv = _mlv + (self.actor_critic.action_mean - _mdt(_g.act(mu_batch))).pow(2).mean()
                _mlv = _mlv / (1 + len(getattr(self, "mloss_extra", [])))   # mean of the terms (/1 without the switch)
                loss = loss + _ML.coeff * _mlv
                _ML.loss_acc += _mlv.item(); _ML.loss_n += 1

            if _DP == "distill":   # 12-10 S7.33 C1: pure supervised distillation (no RL loss)
                loss = _TL.distill_loss(mu_batch, obs_batch, context_batch, obs_history_batch, robust_masks_batch)
                if _TL.first:
                    print(f"[DISTILL] first minibatch: distillation loss {loss.item():.4f} (16-dim sum, mean over all {mu_batch.shape[0]} samples; "
                          f"specialist-guided fraction {_TL.dsel:.4f}); lr {self.learning_rate}", flush=True)
                    _TL.first = False
            elif _DP == "warm":   # 12-10 S7.33 C1: critic pre-training, policy weights frozen
                loss = self.value_loss_coef * value_loss

            if _GS_ is not None and _DP is None:   # 12-10 S7.33 C3: loss -= coef * max_adv * mean demo density (every freq-th minibatch)
                _gt = _GS_.term(self.actor_critic)
                if _gt is not None and _GS_.gradchk and _GS_.nupd in (1, 501) and _GS_.chk_done != _GS_.nupd:   # 12-10 S7.33 C3c
                    _GS_.chk_done = _GS_.nupd
                    _ap = [q for q in self.actor_critic.actor.parameters() if q.requires_grad]
                    _ap += [getattr(self.actor_critic, a_) for a_ in ("std", "log_std") if isinstance(getattr(self.actor_critic, a_, None), torch.nn.Parameter)]
                    _g1 = torch.autograd.grad(surrogate_loss, _ap, retain_graph=True, allow_unused=True)
                    _g2 = torch.autograd.grad(-_gt, _ap, retain_graph=True, allow_unused=True)
                    _n = lambda gs: float(torch.sqrt(sum((g_ ** 2).sum() for g_ in gs if g_ is not None)))
                    print(f"[GSL-GRAD] update {_GS_.nupd}: surrogate {surrogate_loss.item():.4e}, demo term (subtracted) {_gt.item():.4e}; "
                          f"actor grad norm surrogate {_n(_g1):.4e}, demo term {_n(_g2):.4e}, ratio term/surrogate {_n(_g2) / max(_n(_g1), 1e-12):.4e} "
                          f"({len(_ap)} actor tensors incl. std; before clipping, max_grad_norm {self.max_grad_norm})", flush=True)
                if _gt is not None:
                    loss = loss - _gt
            # Gradient step
            self.optimizer.zero_grad()
            if _VR is not None and _vr_tlv is not None:   # 12-12 §7.58: g_rl + s * g_imit, before the clip calls below
                _VR.backward(loss, _vr_tlv)
            else:
                loss.backward()
            if _DP == "warm":
                for _p in self._dfrozen:
                    _p.grad = None
            if _GN is not None:
                _GN.record(self)
            if _CF:   # 12-13 plan item 23: the three groups as lists (the attributes below are one-shot iterators)
                from source.algs.gram.clipfix import clip_all
                clip_all(self)
            else:
                nn.utils.clip_grad_norm_(self.actor_critic.ac_adapt_params, self.max_grad_norm)
                if not self.actor_critic.robust_as_zeros:
                    nn.utils.clip_grad_norm_(self.actor_critic.ac_robust_params, self.max_grad_norm)
                nn.utils.clip_grad_norm_(self.actor_critic.context_params, self.max_grad_norm)
            self.optimizer.step()
            with torch.no_grad():
                self.actor_critic.enforce_minimum_std()
                if _GS_ is not None and _GS_.minstd is not None:   # 12-10 S7.33 C3 variant: std floor (garage min_std)
                    self.actor_critic.log_std.data.clamp_(min=math.log(_GS_.minstd))
                if _GS_ is not None and _GS_.maxstd is not None:   # 12-10 S7.33 C3d: std ceiling (garage max_std)
                    self.actor_critic.log_std.data.clamp_(max=math.log(_GS_.maxstd))

            mean_value_loss += value_loss.item()
            mean_surrogate_loss += surrogate_loss.item()
            if _SYM is not None:   # back to the original samples for anything below
                (obs_batch, critic_obs_batch, actions_batch, context_batch, ctx_c_batch, obs_history_batch, robust_masks_batch,
                 target_values_batch, advantages_batch, returns_batch, old_actions_log_prob_batch) = _orig

            # History encoder loss
            if self.train_and_finetune:
                with torch.no_grad():
                    latent_context = self.actor_critic.encode_context(context_batch)
                    if self.history_loss_robust_as_zeros and self.actor_critic.robust_as_zeros:
                        robust_latent_context = torch.zeros_like(latent_context.detach())
                        latent_context = (
                            robust_masks_batch * robust_latent_context + (1 - robust_masks_batch) * latent_context
                        )

                    self.actor_critic.update_distribution(obs_batch, latent_context, robust_masks_batch)
                    mu_context = self.actor_critic.action_mean

                if self.actor_critic.history_epinet:
                    latent_history_all, latent_base, epinet_all = self.actor_critic.encode_history_epinet(
                        obs_history_batch
                    )
                    if self.history_loss_epinet_separate:
                        latent_squared_error_base = (latent_context - latent_base).pow(2).sum(dim=-1)
                        latent_squared_error_epinet = epinet_all.pow(2).sum(dim=-1).mean(dim=0)
                        latent_squared_error = latent_squared_error_base + latent_squared_error_epinet
                    else:
                        latent_squared_error = (latent_context - latent_history_all).pow(2).sum(dim=-1).mean(dim=0)

                    if self.history_loss_adapt_only:
                        history_loss = (latent_squared_error * (1 - robust_masks_batch.squeeze(dim=-1))).sum() / (
                            1 - robust_masks_batch
                        ).sum().clamp(min=1)
                    else:
                        history_loss = latent_squared_error.mean()

                    if self.history_loss_epinet_separate:
                        if self.history_loss_actions:
                            self.actor_critic.update_distribution(obs_batch, latent_base, robust_masks_batch)
                            mu_history = self.actor_critic.action_mean
                            history_action_loss = (mu_context - mu_history).pow(2).sum(dim=-1)

                            if self.history_loss_adapt_only:
                                history_action_loss_ave = (
                                    history_action_loss * (1 - robust_masks_batch.squeeze(dim=-1))
                                ).sum() / (1 - robust_masks_batch).sum().clamp(min=1)
                            else:
                                history_action_loss_ave = history_action_loss.mean()

                                history_loss += history_action_loss_ave
                        else:
                            with torch.no_grad():
                                self.actor_critic.update_distribution(obs_batch, latent_base, robust_masks_batch)
                                mu_history = self.actor_critic.action_mean
                                history_action_loss = (mu_context - mu_history).pow(2).sum(dim=-1)
                    else:
                        obs_batch_repeat = obs_batch.unsqueeze(dim=0).repeat(
                            (self.actor_critic.history_epinet_num_samples, 1, 1)
                        )
                        robust_masks_batch_repeat = robust_masks_batch.unsqueeze(dim=0).repeat(
                            (self.actor_critic.history_epinet_num_samples, 1, 1)
                        )
                        if self.history_loss_actions:
                            self.actor_critic.update_distribution(
                                obs_batch_repeat, latent_history_all, robust_masks_batch_repeat
                            )
                            mu_history = self.actor_critic.action_mean
                            history_action_loss = (mu_context - mu_history).pow(2).sum(dim=-1).mean(dim=0)

                            if self.history_loss_adapt_only:
                                history_action_loss_ave = (
                                    history_action_loss * (1 - robust_masks_batch.squeeze(dim=-1))
                                ).sum() / (1 - robust_masks_batch).sum().clamp(min=1)
                            else:
                                history_action_loss_ave = history_action_loss.mean()

                            history_loss += history_action_loss_ave
                        else:
                            with torch.no_grad():
                                self.actor_critic.update_distribution(
                                    obs_batch_repeat, latent_history_all, robust_masks_batch_repeat
                                )
                                mu_history = self.actor_critic.action_mean
                                history_action_loss = (mu_context - mu_history).pow(2).sum(dim=-1).mean(dim=0)

                else:
                    latent_history = self.actor_critic.encode_history(obs_history_batch)
                    latent_squared_error = (latent_context - latent_history).pow(2).sum(dim=-1)

                    if self.history_loss_adapt_only:
                        history_loss = (latent_squared_error * (1 - robust_masks_batch.squeeze(dim=-1))).sum() / (
                            1 - robust_masks_batch
                        ).sum().clamp(min=1)
                    else:
                        history_loss = latent_squared_error.mean()

                    if self.history_loss_actions:
                        self.actor_critic.update_distribution(obs_batch, latent_history, robust_masks_batch)
                        mu_history = self.actor_critic.action_mean
                        history_action_loss = (mu_context - mu_history).pow(2).sum(dim=-1)
                        history_loss += history_action_loss.mean()
                    else:
                        with torch.no_grad():
                            self.actor_critic.update_distribution(obs_batch, latent_history, robust_masks_batch)
                            mu_history = self.actor_critic.action_mean
                            history_action_loss = (mu_context - mu_history).pow(2).sum(dim=-1)

                # History gradient step
                self.history_optimizer.zero_grad()
                history_loss.backward()
                nn.utils.clip_grad_norm_(self.actor_critic.history_params, self.max_grad_norm)
                self.history_optimizer.step()

            else:
                with torch.no_grad():
                    latent_context = self.actor_critic.encode_context(context_batch)

                history_loss = torch.zeros_like(value_loss)

            mean_history_loss += history_loss.item()

            if self.train_and_finetune:
                mean_latent_error_l2 += latent_squared_error.mean().item()
                mean_latent_error_kl += history_action_loss.mean().item()

            mean_latent_l2 += torch.norm(latent_context, dim=-1).mean().item()
            mean_latent_abs += torch.abs(latent_context).mean().item()
            mean_latent_max += torch.abs(latent_context).amax(dim=-1).mean().item()
            mean_latent_std += torch.std(latent_context, dim=0).mean().item()

            mean_adversary_l2 += torch.norm(adversary_actions_batch, dim=-1).mean().item()
            mean_adversary_abs += torch.abs(adversary_actions_batch).mean().item()
            mean_adversary_max += torch.abs(adversary_actions_batch).amax().item()

            uncertainty_metric = self.actor_critic.calculate_uncertainty_metric(obs_history_batch)
            mean_uncertainty_metric += uncertainty_metric.mean().item()

            # Adversary update
            if (
                self.since_adversary_update % self.adversary_update_every == 0
            ) and self.adversary_policy.train_adversary:
                self.adversary_policy.act(obs_batch)
                adversary_log_prob_batch = self.adversary_policy.get_actions_log_prob(adversary_actions_batch)
                adversary_mu_batch = self.adversary_policy.action_mean
                adversary_sigma_batch = self.adversary_policy.action_std

                # KL
                if self.desired_kl is not None and self.schedule == "adaptive":
                    with torch.inference_mode():
                        kl = torch.sum(
                            torch.log(adversary_sigma_batch / old_adversary_sigma_batch + 1.0e-5)
                            + (
                                torch.square(old_adversary_sigma_batch)
                                + torch.square(old_adversary_mu_batch - adversary_mu_batch)
                            )
                            / (2.0 * torch.square(adversary_sigma_batch))
                            - 0.5,
                            axis=-1,
                        )
                        kl_mean = torch.mean(kl)

                        if kl_mean > self.desired_kl * 2.0:
                            self.adversary_lr = max(1e-5, self.adversary_lr / 1.5)
                        elif kl_mean < self.desired_kl / 2.0 and kl_mean > 0.0:
                            self.adversary_lr = min(1e-2, self.adversary_lr * 1.5)

                        for param_group in self.adversary_optimizer.param_groups:
                            param_group["lr"] = self.adversary_lr

                # Surrogate loss
                adversary_batch_size = max(adversary_masks_batch.sum().item(), 1.0)

                # center adversary advantages
                adversary_advantages_batch_mean = (
                    advantages_batch * adversary_masks_batch
                ).sum() / adversary_batch_size
                adversary_advantages_batch = (
                    (advantages_batch - adversary_advantages_batch_mean) * adversary_masks_batch * -1
                )

                adversary_ratio = torch.exp(adversary_log_prob_batch - torch.squeeze(old_adversary_log_prob_batch))
                adversary_surrogate = -torch.squeeze(adversary_advantages_batch) * adversary_ratio
                adversary_surrogate_clipped = -torch.squeeze(adversary_advantages_batch) * torch.clamp(
                    adversary_ratio, 1.0 - self.clip_param, 1.0 + self.clip_param
                )
                adversary_loss = (
                    torch.max(adversary_surrogate, adversary_surrogate_clipped).sum() / adversary_batch_size
                )

                # Gradient step
                self.adversary_optimizer.zero_grad()
                adversary_loss.backward()
                nn.utils.clip_grad_norm_(self.adversary_policy.parameters(), self.max_grad_norm)
                self.adversary_optimizer.step()
                with torch.no_grad():
                    self.adversary_policy.enforce_minimum_std()

        if _GN is not None:
            _GN.end(self)
        num_updates = self.num_learning_epochs * self.num_mini_batches
        mean_value_loss /= num_updates
        mean_surrogate_loss /= num_updates

        mean_history_loss /= num_updates

        mean_latent_error_l2 /= num_updates
        mean_latent_error_kl /= num_updates

        mean_latent_l2 /= num_updates
        mean_latent_abs /= num_updates
        mean_latent_max /= num_updates
        mean_latent_std /= num_updates

        mean_adversary_l2 /= num_updates
        mean_adversary_abs /= num_updates
        mean_adversary_max /= num_updates

        mean_uncertainty_metric /= num_updates

        self.storage.clear()

        self.since_adversary_update += 1
        self.since_adversary_update = self.since_adversary_update % self.adversary_update_every

        loss_stats = {
            "mean_value_loss": mean_value_loss,
            "mean_surrogate_loss": mean_surrogate_loss,
            "mean_history_loss": mean_history_loss,
        }

        update_stats = {
            "mean_adapt_std": self.actor_critic.get_std().mean().item(),
            "mean_robust_std": self.actor_critic.get_robust_std().mean().item(),
            "mean_latent_error_l2": mean_latent_error_l2,
            "mean_latent_error_kl": mean_latent_error_kl,
            "mean_latent_l2": mean_latent_l2,
            "mean_latent_abs": mean_latent_abs,
            "mean_latent_max": mean_latent_max,
            "mean_latent_std": mean_latent_std,
            "mean_adversary_std": self.adversary_policy.get_std().mean().item(),
            "mean_adversary_l2": mean_adversary_l2,
            "mean_adversary_abs": mean_adversary_abs,
            "mean_adversary_max": mean_adversary_max,
            "uncertainty_metric_ave": mean_uncertainty_metric,
        }

        return loss_stats, update_stats

    def finetune(self):
        mean_value_loss = 0
        mean_surrogate_loss = 0
        mean_history_loss = 0

        mean_latent_error_l2 = 0
        mean_latent_error_kl = 0
        mean_epi_error_l2 = 0

        mean_latent_l2 = 0
        mean_latent_abs = 0
        mean_latent_max = 0
        mean_latent_std = 0

        mean_uncertainty_metric = 0

        generator = self.storage.mini_batch_generator(self.num_mini_batches, self.num_learning_epochs_finetune)
        for (
            obs_batch,
            obs_history_batch,
            critic_obs_batch,
            rewards_batch,
            dones_batch,
            actions_batch,
            target_values_batch,
            advantages_batch,
            returns_batch,
            old_actions_log_prob_batch,
            old_mu_batch,
            old_sigma_batch,
            adversary_masks_batch,
            adversary_actions_batch,
            old_adversary_log_prob_batch,
            old_adversary_mu_batch,
            old_adversary_sigma_batch,
            context_batch,
            robust_masks_batch,
        ) in generator:

            # History encoder loss
            with torch.no_grad():
                latent_context = self.actor_critic.encode_context(context_batch)
                if self.history_loss_robust_as_zeros and self.actor_critic.robust_as_zeros:
                    robust_latent_context = torch.zeros_like(latent_context.detach())
                    latent_context = (
                        robust_masks_batch * robust_latent_context + (1 - robust_masks_batch) * latent_context
                    )

                self.actor_critic.update_distribution(obs_batch, latent_context, robust_masks_batch)
                mu_context = self.actor_critic.action_mean

            if self.actor_critic.history_epinet:
                latent_history_all, latent_base, epinet_all = self.actor_critic.encode_history_epinet(obs_history_batch)
                if self.history_loss_epinet_separate:
                    epi_squared_error = epinet_all.pow(2).sum(dim=-1).mean(dim=0)
                    latent_squared_error = (latent_context - latent_base).pow(2).sum(dim=-1)
                    history_squared_error = latent_squared_error + epi_squared_error
                else:
                    latent_squared_error = (latent_context - latent_history_all).pow(2).sum(dim=-1).mean(dim=0)
                    epi_squared_error = torch.zeros_like(latent_squared_error)
                    history_squared_error = latent_squared_error

                history_loss = history_squared_error.mean()

                if self.history_loss_epinet_separate:
                    if self.history_loss_actions:
                        self.actor_critic.update_distribution(obs_batch, latent_base, robust_masks_batch)
                        mu_history = self.actor_critic.action_mean
                        history_action_loss = (mu_context - mu_history).pow(2).sum(dim=-1)

                        history_action_loss_ave = history_action_loss.mean()
                        history_loss += history_action_loss_ave
                    else:
                        with torch.no_grad():
                            self.actor_critic.update_distribution(obs_batch, latent_base, robust_masks_batch)
                            mu_history = self.actor_critic.action_mean
                            history_action_loss = (mu_context - mu_history).pow(2).sum(dim=-1)
                else:
                    obs_batch_repeat = obs_batch.unsqueeze(dim=0).repeat(
                        (self.actor_critic.history_epinet_num_samples, 1, 1)
                    )
                    robust_masks_batch_repeat = robust_masks_batch.unsqueeze(dim=0).repeat(
                        (self.actor_critic.history_epinet_num_samples, 1, 1)
                    )
                    if self.history_loss_actions:
                        self.actor_critic.update_distribution(
                            obs_batch_repeat, latent_history_all, robust_masks_batch_repeat
                        )
                        mu_history = self.actor_critic.action_mean
                        history_action_loss = (mu_context - mu_history).pow(2).sum(dim=-1).mean(dim=0)

                        history_action_loss_ave = history_action_loss.mean()

                        history_loss += history_action_loss_ave
                    else:
                        with torch.no_grad():
                            self.actor_critic.update_distribution(
                                obs_batch_repeat, latent_history_all, robust_masks_batch_repeat
                            )
                            mu_history = self.actor_critic.action_mean
                            history_action_loss = (mu_context - mu_history).pow(2).sum(dim=-1).mean(dim=0)

            else:
                latent_history = self.actor_critic.encode_history(obs_history_batch)
                latent_squared_error = (latent_context - latent_history).pow(2).sum(dim=-1)

                history_loss = latent_squared_error.mean()

                if self.history_loss_actions:
                    self.actor_critic.update_distribution(obs_batch, latent_history, robust_masks_batch)
                    mu_history = self.actor_critic.action_mean
                    history_action_loss = (mu_context - mu_history).pow(2).sum(dim=-1)
                    history_loss += history_action_loss.mean()
                else:
                    with torch.no_grad():
                        self.actor_critic.update_distribution(obs_batch, latent_history, robust_masks_batch)
                        mu_history = self.actor_critic.action_mean
                        history_action_loss = (mu_context - mu_history).pow(2).sum(dim=-1)

                epi_squared_error = torch.zeros_like(history_action_loss)

            # History gradient step
            self.history_optimizer.zero_grad()
            history_loss.backward()
            nn.utils.clip_grad_norm_(self.actor_critic.history_params, self.max_grad_norm)
            self.history_optimizer.step()

            mean_history_loss += history_loss.item()

            mean_latent_error_l2 += latent_squared_error.mean().item()
            mean_latent_error_kl += history_action_loss.mean().item()
            mean_epi_error_l2 += epi_squared_error.mean().item()

            mean_latent_l2 += torch.norm(latent_context, dim=-1).mean().item()
            mean_latent_abs += torch.abs(latent_context).mean().item()
            mean_latent_max += torch.abs(latent_context).amax(dim=-1).mean().item()
            mean_latent_std += torch.std(latent_context, dim=0).mean().item()

            uncertainty_metric = self.actor_critic.calculate_uncertainty_metric(obs_history_batch)
            mean_uncertainty_metric += uncertainty_metric.mean().item()

        num_updates = self.num_learning_epochs_finetune * self.num_mini_batches
        mean_value_loss /= num_updates
        mean_surrogate_loss /= num_updates

        mean_history_loss /= num_updates

        mean_latent_error_l2 /= num_updates
        mean_latent_error_kl /= num_updates
        mean_epi_error_l2 /= num_updates

        mean_latent_l2 /= num_updates
        mean_latent_abs /= num_updates
        mean_latent_max /= num_updates
        mean_latent_std /= num_updates

        mean_uncertainty_metric /= num_updates

        self.storage.clear()

        loss_stats = {
            "mean_value_loss": mean_value_loss,
            "mean_surrogate_loss": mean_surrogate_loss,
            "mean_history_loss": mean_history_loss,
        }

        update_stats = {
            "mean_latent_error_l2": mean_latent_error_l2,
            "mean_latent_error_kl": mean_latent_error_kl,
            "mean_epi_error_l2": mean_epi_error_l2,
            "mean_latent_l2": mean_latent_l2,
            "mean_latent_abs": mean_latent_abs,
            "mean_latent_max": mean_latent_max,
            "mean_latent_std": mean_latent_std,
            "uncertainty_metric_ave": mean_uncertainty_metric,
        }

        return loss_stats, update_stats
