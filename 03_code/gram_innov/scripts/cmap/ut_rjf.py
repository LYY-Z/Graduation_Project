# -*- coding: utf-8 -*-
"""12-11 §7.47 RJF unit tests (run after patch_rjf.py). Usage: ut_rjf.py <gram_innov root>"""
import importlib, math, os, py_compile, sys
import torch

R = sys.argv[1]; ok = []; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch_rjf as P


def check(name, cond):
    ok.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name, flush=True)


# 1. installed files: compile; backup + replacements == installed file (nothing else changed)
for path, reps in [(f"{R}/code/{c}/source/algs/gram/gram_actor_critic.py", P.AC) for c in ("gram_wfam", "gram_w")] + \
        [(f"{R}/code/gram_wfam/source/algs/gram/gram_on_policy_runner.py", P.RUN), (f"{R}/code/gram_w/source/ca_eval.py", P.CA)]:
    py_compile.compile(path, doraise=True)
    s = open(path + P.TAG).read()
    for o, n in reps:
        s = s.replace(o, n)
    check(f"backup + replacements == installed: {path.split('/code/')[1]}", s == open(path).read())

sys.path.insert(0, f"{R}/code/gram_wfam")
from source.algs.gram.rjf import rjf_et, rjf_level

# 2. e_t: friction passes, restitution 0, mask index = leg actuator + 1, 0 if none / wheel only
c = torch.zeros(14, 30); c[:, 1] = torch.linspace(-1, 1, 14); c[:, 14:30] = 0.3
for k in range(12):
    c[k, 14 + k] = -5.0
c[13, 26 + 2] = -5.0   # wheel dead
e = rjf_et(c)
check("e_t shape (14, 3)", tuple(e.shape) == (14, 3))
check("e_t friction = ctx 1", torch.equal(e[:, 0], c[:, 1]))
check("e_t restitution = 0", torch.equal(e[:, 1], torch.zeros(14)))
check("e_t mask: leg motor k dead -> k+1 (k = 0..11)", e[:12, 2].tolist() == [float(k + 1) for k in range(12)])
check("e_t mask: none dead -> 0; wheel dead -> 0", e[12, 2].item() == 0.0 and e[13, 2].item() == 0.0)
check("e_t: weak motor (-1.4) is not dead", rjf_et(torch.cat([torch.zeros(1, 14), torch.full((1, 16), -1.4)], 1))[0, 2].item() == 0.0)

# 3. Algorithm 1, literal nested rule
th = [10.0, 11.0, 12.0]
cases = [(0, 9.0, 0), (0, 10.0, 0), (0, 10.5, 1), (0, 11.5, 2), (0, 12.5, 3), (3, 11.5, 2), (3, 10.5, 1), (3, 9.0, 3),
         (2, float("nan"), 2), (1, 12.0, 2), (1, 12.0001, 3)]
check("rjf_level table (strict >, nested, unchanged below th1 / NaN, can go down)",
      all(rjf_level(a, r, th) == want for a, r, want in cases))

# 4. curriculum groups: stage -> allowed joints (order knee-pitch, hip-pitch, hip-roll) and equal draw over normal + allowed
import ast, textwrap   # fault_family imports Isaac Lab; take the method's source text and run it alone
_src = open(f"{R}/code/gram_wfam/source/envs/fault_family.py").read()
_fn = next(n for n in ast.walk(ast.parse(_src)) if isinstance(n, ast.FunctionDef) and n.name == "rjm_allowed")
_ns = {}; exec(textwrap.dedent(ast.get_source_segment(_src, _fn)), _ns)
class _S: pass
s_ = _S()
groups = []
for st in range(4):
    s_.rjm_stage = st; groups.append(_ns["rjm_allowed"](s_))
check("stage 0 [] / 1 calves 8-11 / 2 + thighs 4-7 / 3 + hips 0-3",
      groups == [[], [8, 9, 10, 11], [8, 9, 10, 11, 4, 5, 6, 7], [8, 9, 10, 11, 4, 5, 6, 7, 0, 1, 2, 3]])
torch.manual_seed(0); al = groups[3]; u = torch.randint(0, 1 + len(al), (130000,))
fr = torch.bincount(u, minlength=13).float() / len(u)
check(f"final stage: 13 conditions equally likely (max |p - 1/13| {float((fr - 1 / 13).abs().max()):.4f} < 0.004)",
      float((fr - 1 / 13).abs().max()) < 0.004)

# 5. actor-critic with the switches: encoder sizes, e_t used, history = frames before the current one
os.environ["GRAM_RJF_CTX"] = "1"; os.environ["GRAM_RJF_HPREV"] = "1"
from source.algs.gram.gram_actor_critic import GRAMActorCritic
ac = GRAMActorCritic(53, 53, 16, 30, 8, 31, history_epinet=False, robust_as_zeros=False)
check("context encoder in_features 3", ac.context_encoder[0].in_features == 3)
lin = [m for m in ac.history_encoder if isinstance(m, torch.nn.Linear)][0]
check("history encoder in_features 53 * 30", lin.in_features == 53 * 30)
c2 = c.clone(); c2[:, 0] += 3.0; c2[:, 2:14] += 0.7; c2[:, 26:30] = 0.9   # mass / joint bias / wheel strength changed
check("teacher latent depends only on e_t (mass, joint bias, wheel strength ignored)",
      torch.allclose(ac.encode_context(c), ac.encode_context(c2)))
c3 = c.clone(); c3[0, 14] = 0.3; c3[0, 15] = -5.0
check("teacher latent changes with the mask index", not torch.allclose(ac.encode_context(c)[0], ac.encode_context(c3)[0]))
h = torch.randn(4, 31, 53); h2 = h.clone(); h2[:, -1] += 1.0; h3 = h.clone(); h3[:, 0] += 1.0
check("student latent ignores the current (newest) frame", torch.allclose(ac.encode_history(h), ac.encode_history(h2)))
check("student latent uses the oldest frame", not torch.allclose(ac.encode_history(h), ac.encode_history(h3)))
hp = set(id(p) for p in ac.history_params); cp = set(id(p) for p in ac.context_encoder.parameters())
check("history optimizer params = student only (no teacher / actor params)",
      hp == set(id(p) for p in ac.history_encoder.parameters()) and not (hp & cp))
# L_KD as computed in gram_ppo.py (no epinet branch): (z - z_hat)^2 summed over latent dims, mean over samples, z under no_grad
z = ac.encode_context(c[:4]).detach(); zh = ac.encode_history(h)
l = (z - zh).pow(2).sum(-1).mean(); l.backward()
check("L_KD = ||z_hat - z||^2 gives gradients to the student only",
      lin.weight.grad is not None and ac.context_encoder[0].weight.grad is None)

# 6. switches off -> original sizes
os.environ["GRAM_RJF_CTX"] = "0"; os.environ["GRAM_RJF_HPREV"] = "0"
ac0 = GRAMActorCritic(53, 53, 16, 30, 8, 31, history_epinet=False, robust_as_zeros=False)
check("switches off: context in 30, history in 53 * 31",
      ac0.context_encoder[0].in_features == 30 and [m for m in ac0.history_encoder if isinstance(m, torch.nn.Linear)][0].in_features == 53 * 31)
print("ALL PASS" if all(ok) else f"FAILED {ok.count(False)} of {len(ok)}")
