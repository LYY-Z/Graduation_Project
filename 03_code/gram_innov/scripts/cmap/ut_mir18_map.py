# Plan item 18 (B2) unit test, read-only, CPU only: the left-right mirror maps that BMAS / BMML used
# (code/gram_wfam/source/algs/gram/gram_ppo.py class SymLR, index/sign lists from legshare._maps()["M"]),
# on the new-footing layout: obs 53, actor context 30 = deployable context (mass | friction | 12 joint bias |
# 16 motor block = fault flag: healthy motors nominal, dead motors their dead value), critic context 30 = true context
# (16 motor block = strength), storage context 60 = [actor 30 | critic 30] split before mirroring (gram_ppo.py update).
# Checks: (1) obs / ctx / actions mirrored twice = original; (2) after mirroring, dead flags and strengths sit on the
# opposite-side motor of the same joint type; (3) action on motor i moves to opposite-side motor, sign -1 only for hips;
# (4) the per-motor permutations of obs joint pos / joint vel / last action / ctx motor / action blocks agree.
# Usage: python ut_mir18_map.py <code_dir>   (code_dir = .../code/gram_wfam)
import ast
import itertools
import os
import sys
import types
import importlib.util

import torch

CODE = sys.argv[1]
G = os.path.join(CODE, "source", "algs", "gram")

# load legshare.py directly (it imports only os / torch) and register it under its package name for SymLR's import
spec = importlib.util.spec_from_file_location("source.algs.gram.legshare", os.path.join(G, "legshare.py"))
ls = importlib.util.module_from_spec(spec)
for p in ("source", "source.algs", "source.algs.gram"):
    sys.modules.setdefault(p, types.ModuleType(p))
sys.modules["source.algs.gram.legshare"] = ls
spec.loader.exec_module(ls)

# extract class SymLR verbatim from gram_ppo.py (importing gram_ppo would pull rsl_rl / the runner)
src = open(os.path.join(G, "gram_ppo.py")).read()
tree = ast.parse(src)
node = [n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "SymLR"][0]
ns = {"torch": torch, "os": os}
exec(compile(ast.Module(body=[node], type_ignores=[]), "gram_ppo.py:SymLR", "exec"), ns)
SymLR = ns["SymLR"]
# also confirm the 60-wide storage context is split before the mirror is applied
split_ok = "ctx_c_batch = context_batch[..., self.context_true.shape[-1]:]; context_batch = context_batch[..., : self.context_true.shape[-1]]" in src
i_split = src.index("ctx_c_batch = context_batch[..., self.context_true.shape[-1]:]")
i_aug = src.index("obs_batch = torch.cat([obs_batch] + [g.obs(obs_batch, \"a\") for g in _GS], 0)")
i_ml = src.index("self.actor_critic.act(_ML.obs(_ob, \"a\"), _ML.ctx(_cbm), _hbm, _mbm)")

torch.manual_seed(0)
fails = []


def check(name, ok, info=""):
    print(f"[{'PASS' if ok else 'FAIL'}] {name} {info}")
    if not ok:
        fails.append(name)


class Norm:   # stand-in for rsl_rl EmpiricalNormalization (SymLR reads _mean, _std, eps)
    def __init__(self, d):
        self._mean = torch.randn(d) * 0.3
        self._std = torch.rand(d) + 0.2
        self.eps = 1e-2


# actuator order as printed by the runs ([FF] actuators in runs/_console/go2w_bmas_s1.log)
NAMES = ["FL_hip", "FR_hip", "RL_hip", "RR_hip", "FL_thigh", "FR_thigh", "RL_thigh", "RR_thigh",
         "FL_calf", "FR_calf", "RL_calf", "RR_calf", "FL_foot", "FR_foot", "RL_foot", "RR_foot"]
SW = {"FL": "FR", "FR": "FL", "RL": "RR", "RR": "RL"}
MIR = [NAMES.index(SW[n[:2]] + n[2:]) for n in NAMES]          # expected opposite-side motor of each actuator
SGN = [-1.0 if "hip" in n else 1.0 for n in NAMES]              # expected sign: hip abduction flips, others keep

na, nc = Norm(53), Norm(53)
for normed in (True, False):
    S = SymLR(na if normed else types.SimpleNamespace(), nc if normed else types.SimpleNamespace(), "cpu")
    tag = "normalised" if normed else "raw"
    N = 4096
    o = torch.randn(N, 53)
    check(f"obs M(M(o)) = o ({tag})", (S.obs(S.obs(o, "a"), "a") - o).abs().max().item() < 1e-5,
          f"max err {(S.obs(S.obs(o, 'a'), 'a') - o).abs().max().item():.2e}")
    oc = torch.randn(N, 53)
    check(f"critic obs M(M(o)) = o ({tag})", (S.obs(S.obs(oc, "c"), "c") - oc).abs().max().item() < 1e-5)

S = SymLR(na, nc, "cpu")
a = torch.randn(4096, 16)
check("action M(M(a)) = a", torch.equal(S.act(S.act(a)), a))

# per-motor action mapping
ok = True
for i in range(16):
    e = torch.zeros(1, 16); e[0, i] = 1.0
    m = S.act(e)[0]
    j = int(m.abs().argmax())
    ok &= (j == MIR[i]) and float(m[j]) == SGN[i] and float(m.abs().sum()) == 1.0
check("action on motor i -> opposite-side motor of same type, sign -1 only for hips", ok)

# deployable actor context: healthy nominal, dead = dead value; critic context: true strengths
NOM, DEAD = 0.0, -1.0


def dep_ctx(dead):   # (B,16) bool
    B = dead.shape[0]
    c = torch.zeros(B, 30)
    c[:, 0] = 0.0; c[:, 1] = 0.37; c[:, 2:14] = 0.0
    c[:, 14:30] = torch.where(dead, torch.full((B, 16), DEAD), torch.full((B, 16), NOM))
    return c


def true_ctx(B):
    c = torch.randn(B, 30)
    return c


combos = [()] + [tuple(s) for k in (1, 2, 3, 4) for s in itertools.combinations(range(16), k)]
dead = torch.zeros(len(combos), 16, dtype=torch.bool)
for r, s in enumerate(combos):
    dead[r, list(s)] = True
cA = dep_ctx(dead)
check(f"actor ctx M(M(c)) = c on all {len(combos)} dead sets with 0-4 dead motors", torch.equal(S.ctx(S.ctx(cA)), cA))
mA = S.ctx(cA)
flag = mA[:, 14:30] == DEAD
exp = dead[:, MIR]
check("after mirroring, dead flags sit on the opposite-side motors (all 0-4 dead sets)", torch.equal(flag, exp))
check("mirroring leaves mass / friction / joint-bias entries of the deployable context unchanged",
      torch.equal(mA[:, :2], cA[:, :2]) and torch.equal(mA[:, 2:14].abs(), cA[:, 2:14].abs()))
# strengths in the true (critic) context
cT = true_ctx(4096)
mT = S.ctx(cT)
check("critic ctx M(M(c)) = c", torch.equal(S.ctx(mT), cT))
check("strength of motor i moves to opposite-side motor, no sign change",
      all(torch.equal(mT[:, 14 + MIR[i]], cT[:, 14 + i]) for i in range(16)))
check("joint-bias entry of leg joint i moves to opposite-side joint (sign as joint pos)",
      all(torch.equal(mT[:, 2 + MIR[i]], SGN[i] * cT[:, 2 + i]) for i in range(12)))

# 60-wide storage context: split [actor | critic], mirror each half, both halves consistent
c60 = torch.cat([cA[:1000], true_ctx(1000)], -1)
act_h, cri_h = c60[..., :30], c60[..., 30:]
check("60-wide storage context: halves mirrored separately, twice = identity",
      torch.equal(S.ctx(S.ctx(act_h)), act_h) and torch.equal(S.ctx(S.ctx(cri_h)), cri_h))
check("gram_ppo.py splits the 60-wide context into actor / critic halves before augmentation and mirror loss",
      split_ok and i_split < i_aug and i_split < i_ml, f"(split at char {i_split}, aug at {i_aug}, mirror loss at {i_ml})")

# per-motor blocks of the observation agree with the action / context maps
op, osg = S.op.tolist(), S.os.tolist()
ok = True
for i in range(16):
    for base in (21, 37):   # joint vel, last action
        ok &= op[base + MIR[i]] == base + i and osg[base + MIR[i]] == SGN[i]
for i in range(12):
    ok &= op[9 + MIR[i]] == 9 + i and osg[9 + MIR[i]] == SGN[i]
check("obs joint pos / joint vel / last action blocks use the same motor permutation and signs as actions", ok)
check("obs global part: ang vel (-,+,-), gravity (+,-,+), cmd (vx +, vy -, wz -)",
      op[:9] == list(range(9)) and osg[:9] == [-1, 1, -1, 1, -1, 1, 1, -1, -1])
print("SymLR maps: obs perm", op, "\nobs sign", [int(x) for x in osg], "\nctx perm", S.cp.tolist(), "\nctx sign", [int(x) for x in S.cs.tolist()],
      "\nact perm", S.ap.tolist(), "\nact sign", [int(x) for x in S.as_.tolist()])
print("RESULT:", "ALL PASS" if not fails else f"{len(fails)} FAIL: {fails}")
