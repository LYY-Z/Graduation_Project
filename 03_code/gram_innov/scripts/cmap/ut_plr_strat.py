"""12-14 §7.73 PLR part 2: unit tests for GRAM_FF_PLR_STRAT (StratPLR in code/gram_wfam/source/envs/plr_sampler.py).
Official reference: facebookresearch/level-replay main, level_replay/level_sampler.py (md5 94051349521160cc34def8f6a118cc94, fetched
12-14): sample_weights 262-280, _score_transform rank 295-299 / power 300-302, _update_staleness 202-205, _sample_unseen_level
220-227, proportionate replay decision 256-260. The functions official_* below are transcriptions of those lines (numpy only).
T1 off path: PLRSampler / enumerate_levels / episode_scores text identical to the backup (.bak_20261214plrk); the StratPLR class is
   appended after them.
T2 count prior: the kdead draw lines of fault_family.py (kk = multinomial(kp), wl = rand < p_wholeleg) + the strat categorisation
   give shares no fault / 1 / 2 / 3 / 4 dead / whole leg = 0.285 / 0.2375 / 0.2375 / 0.095 / 0.095 / 0.05 (3 sigma).
T3 equal scores: while levels are unseen, draws within a count are uniform (chi-square); with exchangeable scores the replay
   weights are permutation-equivariant, so every set of a count has the same expected weight. Exactly tied scores are broken by
   index in the official rank transform (kept unchanged; printed as info).
T4 each stratum's weights() equals official sample_weights (rank, beta 0.1, staleness power T=1, coef 0.1) exactly on random states,
   and the replay decision / unseen draw follow the official proportionate rule.
T5 end to end with unequal scores: per count, 10 % of the sets get higher scores; after all levels are seen, draws concentrate
   on them (top-10 % share >> 0.10) while the count shares stay at the prior.
Usage: python ut_plr_strat.py <path to code/gram_wfam/source/envs>"""
import importlib.util, math, sys
import numpy as np
import torch
D = sys.argv[1]
spec = importlib.util.spec_from_file_location("plr_sampler", f"{D}/plr_sampler.py"); M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
res = {}

# T1
new = open(f"{D}/plr_sampler.py").read(); old = open(f"{D}/plr_sampler.py.bak_20261214plrk").read()
res["T1 off path: old plr_sampler.py text is an unchanged prefix of the new file"] = new.startswith(old) and "class StratPLR" in new[len(old):]

# T2: fault_family.py kdead lines (261-266 of the backup) + strat categorisation, 400k resets
torch.manual_seed(0); k, na = 400000, 16
kp = torch.tensor([0.30, 0.25, 0.25, 0.10, 0.10]); kp = kp / kp.sum(); p_wholeleg = 0.05
kk = torch.multinomial(kp, k, replacement=True)
sc_ = torch.rand((k, na)); rank = sc_.argsort(-1).argsort(-1); km = rank < kk[:, None]
wl = torch.rand(k) < p_wholeleg
kk_ = torch.where(wl, torch.zeros_like(kk), kk); cat_ = torch.where(wl, torch.full_like(kk_, 5), kk_)
sh = np.bincount(cat_.numpy(), minlength=6) / k
pri = np.array([0.95 * 0.30, 0.95 * 0.25, 0.95 * 0.25, 0.95 * 0.10, 0.95 * 0.10, 0.05])
z = np.abs(sh - pri) / np.sqrt(pri * (1 - pri) / k)
print("T2 shares", np.round(sh, 4), "prior", pri, "max z", round(float(z.max()), 2))
res["T2 count shares = kdead prior (|z| < 3)"] = bool(z.max() < 3)

lv, cls = M.enumerate_levels(); kof = np.array([len(c) for c in lv])
# T3a unseen phase: draws within a count uniform
sp = M.StratPLR(kof, 0.1, 0.1, seed=1)
ok = True
for kq in (1, 2):
    n = len(sp.gidx[kq]); m = 40 * n
    # draws before any score: all unseen -> uniform among unseen (no update, so every draw is "new")
    cnt = np.bincount(sp.loc[sp.sample_k(np.full(m, kq))], minlength=n)
    chi = float(((cnt - m / n) ** 2 / (m / n)).sum()); df = n - 1
    zz = (chi - df) / math.sqrt(2 * df); print(f"T3a k{kq}: {m} unseen-phase draws over {n} sets, chi2 {chi:.1f} df {df} z {zz:.2f}")
    ok &= abs(zz) < 3
res["T3a unseen phase: uniform within count (chi2 |z| < 3)"] = ok
# T3b exchangeable scores: the replay weights are permutation-equivariant (relabelling the sets permutes the weights the same way),
#   so with exchangeable (iid) scores every set of a count has the same expected weight. (A Monte-Carlo mean is too noisy: with
#   rank^-10 one level holds ~0.9 of the mass per state.) Exact ties: argsort breaks them by index, as in the official code (info line).
rng = np.random.default_rng(2); ok = True
for kq in (1, 2, 3, 4):
    p = sp.s[kq]; p.unseen[:] = 0
    for _ in range(30):
        sc = rng.random(p.n); stl = rng.integers(0, 50, p.n).astype(float); pm = rng.permutation(p.n)
        p.scores, p.staleness = sc, stl; w1 = p.weights()
        p.scores, p.staleness = sc[pm], stl[pm]; w2 = p.weights()
        ok &= bool(np.allclose(w2, w1[pm], rtol=0, atol=1e-15))
p = sp.s[2]; p.scores = np.full(p.n, 0.5); p.staleness = np.zeros(p.n); w = p.weights()
print(f"T3b permutation-equivariant weights in all 4 strata: {ok}; info: exactly equal scores -> largest weight {w.max():.3f} on local index {int(w.argmax())} (official tie-break)")
res["T3b exchangeable scores: weights permutation-equivariant (equal expected weight per set)"] = ok

# T4 official transcription
def official_score_transform(transform, temperature, scores, staleness_coef):       # level_sampler.py 282-306 (rank / power branches)
    if transform == 'rank':
        temp = np.flip(scores.argsort()); ranks = np.empty_like(temp); ranks[temp] = np.arange(len(temp)) + 1
        weights = 1 / ranks ** (1. / temperature)
    elif transform == 'power':
        eps = 0 if staleness_coef > 0 else 1e-3
        weights = (np.array(scores) + eps) ** (1. / temperature)
    return weights
def official_sample_weights(seed_scores, unseen_seed_weights, seed_staleness, temperature=0.1, staleness_coef=0.1):   # 262-280
    weights = official_score_transform('rank', temperature, seed_scores, staleness_coef)
    weights = weights * (1 - unseen_seed_weights)
    z = np.sum(weights)
    if z > 0: weights /= z
    staleness_weights = 0
    if staleness_coef > 0:
        staleness_weights = official_score_transform('power', 1.0, seed_staleness, staleness_coef)
        staleness_weights = staleness_weights * (1 - unseen_seed_weights)
        z = np.sum(staleness_weights)
        if z > 0: staleness_weights /= z
        weights = (1 - staleness_coef) * weights + staleness_coef * staleness_weights
    return weights
md = 0.0
for kq in (1, 2, 3, 4):
    p = sp.s[kq]
    for _ in range(50):
        p.scores = rng.random(p.n); p.unseen = (rng.random(p.n) < 0.3).astype(float); p.staleness = rng.integers(0, 100, p.n).astype(float)
        md = max(md, float(np.abs(p.weights() - official_sample_weights(p.scores, p.unseen, p.staleness)).max()))
src = open(f"{D}/plr_sampler.py").read()
gate = "if seen > 0 and seen / self.n >= self.replay_rho and self.rng.random() < seen / self.n:" in src   # official 256-260 (rho 1.0)
unseen = "i = int(self.rng.choice(np.flatnonzero(self.unseen)))" in src                               # official 220-227 (uniform among unseen)
stale = "self.staleness += 1\n        self.staleness[i] = 0" in src                                      # official 202-205
print(f"T4 max |ours - official sample_weights| over 200 random states: {md:.3e}; replay gate / unseen draw / staleness lines present: {gate} {unseen} {stale}")
res["T4 stratum sampler = official formulas (weights exact, gate, unseen, staleness)"] = md == 0.0 and gate and unseen and stale and all(type(sp.s[q]) is M.PLRSampler for q in sp.ks)

# T5 end to end: unequal scores, prior counts
sp = M.StratPLR(kof, 0.1, 0.1, seed=3); rng = np.random.default_rng(4)
hot = {q: rng.choice(len(sp.gidx[q]), max(1, len(sp.gidx[q]) // 10), replace=False) for q in sp.ks}
def score_of(g):
    q = int(kof[g]); l = sp.loc[g]; return (1.0 if l in set(hot[q].tolist()) else 0.2) + 0.05 * rng.random()
torch.manual_seed(5); cats = []; drawn = {q: [] for q in sp.ks}
for step in range(150):
    kk = torch.multinomial(kp, 512, replacement=True); wl = torch.rand(512) < p_wholeleg
    kk_ = torch.where(wl, torch.zeros_like(kk), kk); cats.append(torch.where(wl, torch.full_like(kk_, 5), kk_).numpy())
    sel = (kk_ > 0).numpy(); g = sp.sample_k(kk_.numpy()[sel])
    sp.update(g, np.array([score_of(x) for x in g]))
    if step >= 100:
        for x in g: drawn[int(kof[x])].append(int(sp.loc[x]))
shc = np.bincount(np.concatenate(cats), minlength=6) / len(np.concatenate(cats)); ok = np.abs(shc - pri).max() < 0.01
for q in sp.ks:
    d = np.array(drawn[q]); hs = np.isin(d, hot[q]).mean(); st = sp.stratum_stats()[q]
    print(f"T5 k{q}: seen {st[1]}/{st[0]}; share of last-50-step draws on the hot 10 % sets {hs:.3f}; ENL {st[5]:.1f} of {st[0]}")
    ok &= (hs > 0.5) if q >= 2 else (hs > 0.3)
print("T5 count shares", np.round(shc, 4))
res["T5 unequal scores: concentration inside each count, count shares at prior (|d| < 0.01)"] = bool(ok)
for k_, v in res.items(): print(("PASS " if v else "FAIL ") + k_)
print("SELFTEST", "PASS" if all(res.values()) else "FAIL")
