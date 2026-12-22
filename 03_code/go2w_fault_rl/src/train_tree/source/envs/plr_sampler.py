"""12-10 S7.37 (90): Prioritized Level Replay (Jiang, Grefenstette, Rocktaeschel, ICML 2021) over fault combinations.

Installed as code/gram_wfam/source/envs/plr_sampler.py; used by fault_family.py when GRAM_FF_PLR=1 (default off).
Follows the paper (Sec. 3, Alg. 2) and the official level_sampler.py for the formulas:
  level score S_i = mean over the episode's steps of |GAE| (= |return target - V|, "value_l1"); overwritten when an episode
  of level i finishes (alpha = 1); a partial episode cut by the rollout is merged by step count (sum / count over rollouts).
  P_S: rank prioritisation h = 1 / rank (ranks over all levels by score, descending), weight h^(1/beta), zeroed for unseen
  levels, normalised.  P_C: staleness c - C_i (= samples since level i was last drawn), zeroed for unseen, normalised.
  P_replay = (1 - rho) P_S + rho P_C.  Replay decision per draw: replay with probability |seen| / |levels| (paper's
  proportionate P_D), else a level drawn uniformly among the unseen ones.  A level becomes "seen" when its first score arrives.
  Staleness: every draw (replay or new) adds 1 to all levels and sets the drawn one to 0 (official _update_staleness).
Values: beta = 0.1, rho = 0.1 (paper's Procgen setting, Table 3). Levels = every set of 1..4 dead actuators out of 16 (2516).
"""
from __future__ import annotations

import itertools

import numpy as np

LEGSETS = [frozenset({i, 4 + i, 8 + i, 12 + i}) for i in range(4)]


def enumerate_levels(na=16, kmax=4):
    lv = [c for k in range(1, kmax + 1) for c in itertools.combinations(range(na), k)]
    cls = np.array([5 if (len(c) == 4 and frozenset(c) in LEGSETS) else len(c) for c in lv])   # 1..4 k dead, 5 whole leg
    return lv, cls


class PLRSampler:
    def __init__(self, n_levels, beta=0.1, rho=0.1, seed=0):
        self.n, self.beta, self.rho = n_levels, beta, rho
        # 12-10 S7.37 official replay gate (facebookresearch/level-replay level_sampler.py:256-260, level_replay_rho default 1.0):
        #   replay only if proportion_seen >= replay_rho and rand < proportion_seen; with 1.0: draw unseen levels until ALL levels
        #   have been seen, then always replay. GRAM_PLR_REPLAY_RHO (default 1.0 = official; 0 = the earlier version without gate).
        import os
        self.replay_rho = float(os.environ.get("GRAM_PLR_REPLAY_RHO", "1.0"))
        print(f"[PLR] replay gate level_replay_rho {self.replay_rho} (official default 1.0)", flush=True)
        self.scores = np.zeros(n_levels)
        self.unseen = np.ones(n_levels)
        self.staleness = np.zeros(n_levels)
        self.rng = np.random.default_rng(seed)
        self.n_draw = np.zeros(n_levels, dtype=np.int64)   # draws since the last report
        self.n_replay = 0; self.n_new = 0

    def weights(self):
        temp = np.flip(self.scores.argsort())
        ranks = np.empty_like(temp)
        ranks[temp] = np.arange(len(temp)) + 1
        w = 1.0 / ranks.astype(np.float64) ** (1.0 / self.beta)
        w = w * (1 - self.unseen)
        z = w.sum()
        if z > 0:
            w = w / z
        if self.rho > 0:
            s = self.staleness * (1 - self.unseen)
            zs = s.sum()
            if zs > 0:
                s = s / zs
            w = (1 - self.rho) * w + self.rho * s
        return w

    def _stale(self, i):
        self.staleness += 1
        self.staleness[i] = 0

    def sample_one(self):
        seen = self.n - self.unseen.sum()
        if seen > 0 and seen / self.n >= self.replay_rho and self.rng.random() < seen / self.n:
            w = self.weights()
            if np.isclose(w.sum(), 0):
                w = np.ones(self.n) / self.n
            i = int(self.rng.choice(self.n, p=w / w.sum()))
            self.n_replay += 1
        else:
            i = int(self.rng.choice(np.flatnonzero(self.unseen)))
            self.n_new += 1
        self._stale(i)
        self.n_draw[i] += 1
        return i

    def sample(self, m):
        return np.array([self.sample_one() for _ in range(m)], dtype=np.int64)

    def update(self, levels, scores):
        """episode scores in time order; a later score of the same level overwrites an earlier one (alpha = 1)."""
        for i, s in zip(levels.tolist(), scores.tolist()):
            self.scores[i] = s
            self.unseen[i] = 0


def episode_scores(lv, absA, dones, acc_s, acc_n):
    """lv, absA, dones: (T, N) tensors (level of the episode each transition belongs to, -1 = not a PLR level; |GAE|; done
    after the transition). acc_s / acc_n: (N,) running sum / count of the current (partial) episode, updated in place.
    Returns (levels, scores) of the episodes that finished, in time order (torch tensors)."""
    import torch
    L, S = [], []
    for t in range(lv.shape[0]):
        acc_s += absA[t]; acc_n += 1
        d = dones[t] > 0
        if bool(d.any()):
            e = d & (lv[t] >= 0)
            if bool(e.any()):
                L.append(lv[t][e]); S.append(acc_s[e] / acc_n[e])
            acc_s[d] = 0; acc_n[d] = 0
    if not L:
        return torch.zeros(0, dtype=torch.long), torch.zeros(0)
    return torch.cat(L), torch.cat(S)


class StratPLR:
    """12-14 §7.73 referee ruling PLR part 2 (GRAM_FF_PLR_STRAT=1 on top of GRAM_FF_PLR=1; default off): "PLR within each fault count".
    The number of dead actuators (and the no-fault share and the whole-leg part) is drawn by fault_family.py exactly as kdead does;
    among the sets with that count, one unchanged PLRSampler per count (own scores, staleness, seen flags, replay gate) picks the
    set. No reweighting of scores across counts. Levels keep the global numbering of enumerate_levels (2516), so masks, names and
    the runner's level bookkeeping are unchanged. Attributes n / scores / unseen / n_draw / n_replay / n_new mirror PLRSampler's for
    fault_family.plr_report (n_draw is a global array; setting n_replay or n_new to 0 resets every stratum's counters)."""

    def __init__(self, kof, beta=0.1, rho=0.1, seed=0):
        self.kof = np.asarray(kof); self.n = len(self.kof); self.beta, self.rho = beta, rho
        self.ks = sorted(int(k) for k in np.unique(self.kof))
        self.gidx = {k: np.flatnonzero(self.kof == k) for k in self.ks}            # stratum-local -> global level index
        self.loc = np.empty(self.n, dtype=np.int64)
        for k in self.ks:
            self.loc[self.gidx[k]] = np.arange(len(self.gidx[k]))                  # global -> stratum-local index
        self.s = {k: PLRSampler(len(self.gidx[k]), beta, rho, seed=(seed + 7919 * k) % (2 ** 32)) for k in self.ks}
        self.n_draw = np.zeros(self.n, dtype=np.int64)
        print(f"[PLR-STRAT] GRAM_FF_PLR_STRAT=1: one PLR sampler per dead count {self.ks} with "
              f"{[len(self.gidx[k]) for k in self.ks]} levels; count drawn as kdead; rank beta {beta}, staleness rho {rho}", flush=True)

    def _glob(self, attr):
        a = np.zeros(self.n)
        for k in self.ks:
            a[self.gidx[k]] = getattr(self.s[k], attr)
        return a

    @property
    def scores(self):
        return self._glob("scores")

    @property
    def unseen(self):
        return self._glob("unseen")

    @property
    def n_replay(self):
        return sum(self.s[k].n_replay for k in self.ks)

    @n_replay.setter
    def n_replay(self, v):
        for k in self.ks:
            self.s[k].n_replay = v; self.s[k].n_draw[:] = 0

    @property
    def n_new(self):
        return sum(self.s[k].n_new for k in self.ks)

    @n_new.setter
    def n_new(self, v):
        for k in self.ks:
            self.s[k].n_new = v

    def sample_k(self, kvec):
        """kvec: dead count per draw (values in self.ks), in draw order. Returns global level indices (same order)."""
        kvec = np.asarray(kvec); out = np.empty(len(kvec), dtype=np.int64)
        for j, k in enumerate(kvec.tolist()):
            g = int(self.gidx[k][self.s[k].sample_one()]); out[j] = g; self.n_draw[g] += 1
        return out

    def update(self, levels, scores):
        """episode scores in time order, global level indices; routed to the level's stratum (alpha = 1 overwrite there)."""
        for i, sc in zip(np.asarray(levels).tolist(), np.asarray(scores).tolist()):
            k = int(self.kof[i]); self.s[k].update(np.array([self.loc[i]]), np.array([sc]))

    def stratum_stats(self):
        """per count: (levels, seen, replay draws, new draws, draws, effective number of levels of the current replay weights
        1 / sum w^2, share of this window's draws on the 10 % most-drawn levels)."""
        out = {}
        for k in self.ks:
            p = self.s[k]; w = p.weights(); w = w / w.sum() if w.sum() > 0 else w
            enl = float(1.0 / (w ** 2).sum()) if w.sum() > 0 else float("nan")
            d = p.n_draw; tot = int(d.sum()); m = max(1, int(np.ceil(0.1 * p.n)))
            top = float(np.sort(d)[::-1][:m].sum()) / tot if tot else float("nan")
            out[k] = (p.n, int(p.n - p.unseen.sum()), p.n_replay, p.n_new, tot, enl, top)
        return out
