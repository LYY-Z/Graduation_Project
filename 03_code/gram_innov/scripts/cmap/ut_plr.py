"""Unit test of plr_sampler.py against hand calculations. Usage: python ut_plr.py <dir containing plr_sampler.py>"""
import sys

import numpy as np
import torch

sys.path.insert(0, sys.argv[1])
import plr_sampler as P  # noqa: E402
import os  # noqa: E402

os.environ["GRAM_PLR_REPLAY_RHO"] = "0"   # 12-10: the tests below are the no-gate version; the official gate is tested at the end

lv, cls = P.enumerate_levels()
assert len(lv) == 16 + 120 + 560 + 1820 == 2516
assert int((cls == 5).sum()) == 4 and int((cls == 4).sum()) == 1816
print("levels ok: 2516, whole legs 4")

# hand example: 4 levels, level 3 unseen; scores 0.5 0.2 0.9 0; staleness 3 1 0 5
s = P.PLRSampler(4, beta=1.0, rho=0.5)
s.scores[:] = [0.5, 0.2, 0.9, 0.0]; s.unseen[:] = [0, 0, 0, 1]; s.staleness[:] = [3, 1, 0, 5]
# ranks (desc): L2 1, L0 2, L1 3, L3 4 -> h = 1/2, 1/3, 1, (1/4 zeroed) -> /1.8333 = .27273 .18182 .54545 0
# staleness over seen: 3 1 0 -> .75 .25 0 ; mix 0.5/0.5
exp = np.array([0.5 * 0.5 / (11 / 6) + 0.5 * 0.75, 0.5 * (1 / 3) / (11 / 6) + 0.5 * 0.25, 0.5 * 1 / (11 / 6), 0.0])
assert np.allclose(s.weights(), exp, atol=1e-9), (s.weights(), exp)
s2 = P.PLRSampler(4, beta=0.1, rho=0.1)
s2.scores[:] = s.scores; s2.unseen[:] = s.unseen; s2.staleness[:] = s.staleness
h = np.array([2.0 ** -10, 3.0 ** -10, 1.0, 0.0]); h = h / h.sum()
exp2 = 0.9 * h + 0.1 * np.array([0.75, 0.25, 0, 0])
assert np.allclose(s2.weights(), exp2, atol=1e-12), (s2.weights(), exp2)
print("weights ok:", np.round(s2.weights(), 6).tolist())
# staleness update after drawing level 1
s2._stale(1)
assert s2.staleness.tolist() == [4, 0, 1, 6]
# replay probability = seen / n = 3/4; new levels only from the unseen one
cnt_new = 0; N = 20000
for _ in range(N):
    s3 = P.PLRSampler(4, beta=0.1, rho=0.1, seed=None)
    break
s3 = P.PLRSampler(4, beta=0.1, rho=0.1, seed=1)
s3.scores[:] = s.scores; s3.unseen[:] = s.unseen
draws = []
for _ in range(N):
    s3.staleness[:] = [3, 1, 0, 5]
    draws.append(s3.sample_one())
d = np.bincount(draws, minlength=4) / N
assert abs(d[3] - 0.25) < 0.015, d                       # new level = the only unseen one, prob 1/4
assert np.allclose(d[:3], 0.75 * exp2[:3], atol=0.015), (d, 0.75 * exp2)
print("draw frequencies ok:", d.round(3).tolist(), "expected", np.round(np.r_[0.75 * exp2[:3], 0.25], 3).tolist())
# no level seen -> always new, uniform
s4 = P.PLRSampler(5, seed=2); d4 = np.bincount(s4.sample(5000), minlength=5) / 5000
assert np.all(np.abs(d4 - 0.2) < 0.03) and s4.n_new == 5000
# update marks seen, last score wins
s4.update(np.array([1, 3, 1]), np.array([0.1, 0.2, 0.7]))
assert s4.scores.tolist() == [0, 0.7, 0, 0.2, 0] and s4.unseen.tolist() == [1, 0, 1, 0, 1]
print("update ok")

# episode scores: T=3, N=3
lvt = torch.tensor([[5, -1, 7], [5, 2, 7], [6, 2, 7]])
absA = torch.tensor([[1.0, 2.0, 3.0], [3.0, 4.0, 5.0], [2.0, 6.0, 7.0]])
dones = torch.tensor([[0, 1, 0], [1, 0, 0], [0, 1, 0]])
acc_s = torch.tensor([0.0, 0.0, 10.0]); acc_n = torch.tensor([0.0, 0.0, 2.0])   # env 2 carries a partial episode
L, S = P.episode_scores(lvt, absA, dones, acc_s, acc_n)
# env0: steps 0,1 (1,3) end at t=1 -> level 5 score 2.0 ; env1: t0 ends level -1 (ignored); t1,t2 (4,6) level 2 -> 5.0
assert L.tolist() == [5, 2] and torch.allclose(S, torch.tensor([2.0, 5.0])), (L, S)
# env0 new episode partial (2) ; env2 partial: 10+3+5+7 over 5 steps
assert acc_s.tolist() == [2.0, 0.0, 25.0] and acc_n.tolist() == [1.0, 0.0, 5.0], (acc_s, acc_n)
print("episode scores ok")

# 12-10 official replay gate (level_replay_rho = 1.0, the new default): unseen levels until all seen, then always replay
os.environ.pop("GRAM_PLR_REPLAY_RHO")
s5 = P.PLRSampler(4, beta=0.1, rho=0.1, seed=3)
assert s5.replay_rho == 1.0
s5.scores[:] = s.scores; s5.unseen[:] = s.unseen
d5 = [s5.sample_one() for _ in range(2000)]
assert set(d5) == {3} and s5.n_replay == 0 and s5.n_new == 2000, (set(d5), s5.n_replay)   # 3 of 4 seen -> always the unseen one
s5.unseen[:] = 0                                                                            # all seen -> always replay
w5 = None; dr = []
for _ in range(N):
    s5.staleness[:] = [3, 1, 0, 5]; w5 = s5.weights(); dr.append(s5.sample_one())
assert s5.n_new == 2000 and s5.n_replay == N
d6 = np.bincount(dr, minlength=4) / N
assert np.allclose(d6, w5, atol=0.015), (d6, w5)
print("official gate ok: 3/4 seen -> only new draws; all seen -> only replay, frequencies", d6.round(3).tolist(), "weights", np.round(w5, 3).tolist())
print("ALL PASS")
