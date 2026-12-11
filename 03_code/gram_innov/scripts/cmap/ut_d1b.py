# 12-12 D1 / branch B unit tests (design §3 items 1, 2, 2b; §6; §6.1 J1, J2). Usage (server, from gram_innov):
#   $PY scripts/cmap/ut_d1b.py code/gram_wfam/source
import difflib, os, re, sys
import torch

SRC = sys.argv[1]
sys.path.insert(0, os.path.join(SRC, "algs", "gram"))
from flag_delay import FlagDelay

R = []
def check(name, ok, info=""):
    R.append(ok); print(("PASS " if ok else "FAIL ") + name + (f"  [{info}]" if info else ""), flush=True)

NA, DMAX = 16, 10
g = torch.Generator().manual_seed(0)

def healthy(n):
    return -1 + 2 * (torch.rand((n, NA), generator=g) * 0.4)   # base U[0.8,1.2] -> context in [-1, 1]

# --- 1. delay holds the pre-fault value and switches at step d; per-motor d; d uniform; same-step faults independent
n, T, t0 = 4000, 40, 5
h = healthy(n)
fd = FlagDelay(n, NA, DMAX, "cpu", g)
k = torch.randint(1, 5, (n,), generator=g)
dead = torch.zeros((n, NA), dtype=torch.bool)
for e in range(n):
    dead[e, torch.randperm(NA, generator=g)[: int(k[e])]] = True
newep = torch.zeros(n, dtype=torch.bool)
shown = []
for t in range(T):
    tr = torch.where(dead & (t >= t0), torch.full_like(h, -5.0), h)
    shown.append(fd.step(tr, newep, h))
    if t == t0:
        dd = fd.draw_d.clone()
S = torch.stack(shown)                     # (T, n, NA)
ok_hold = ok_switch = True
for t in range(T):
    want = torch.where(dead & (t >= t0 + dd.clamp(min=0)), torch.full_like(h, -5.0), h)
    if not torch.equal(S[t], want):
        ok_hold = False
check("1a actor sees the pre-fault value during the delay and the dead value from step d on (all envs, all steps)", ok_hold)
check("1b d drawn only for the motors that died", bool(((dd >= 0) == dead).all()))
dv = dd[dead]
cnt = torch.bincount(dv, minlength=DMAX + 1).double()
exp_ = cnt.sum() / (DMAX + 1)
chi2 = float(((cnt - exp_) ** 2 / exp_).sum())
check("1c d in 0..10 (range)", int(dv.min()) == 0 and int(dv.max()) == DMAX, f"min {int(dv.min())} max {int(dv.max())}")
# large-sample uniformity
big = FlagDelay(200000, NA, DMAX, "cpu", g)
hb = torch.zeros((200000, NA)); big.step(hb, torch.zeros(200000, dtype=torch.bool), hb)
tb = hb.clone(); tb[:, 0] = -5.0; tb[:, 1] = -5.0
big.step(tb, torch.zeros(200000, dtype=torch.bool), hb)
d0, d1 = big.draw_d[:, 0].double(), big.draw_d[:, 1].double()
cb = torch.bincount(big.draw_d[:, 0], minlength=DMAX + 1).double(); eb = cb.sum() / (DMAX + 1)
chib = float(((cb - eb) ** 2 / eb).sum())
check("1d d uniform on 0..10 (chi-square, 10 dof, 200000 draws; 99.9 % point 29.6)", chib < 29.6, f"chi2 {chib:.1f}, freq {[round(float(x), 4) for x in cb / cb.sum()]}")
check("1e mean d about 5 steps = 0.1 s", abs(float(d0.mean()) - 5.0) < 0.05, f"mean {float(d0.mean()):.3f}")
corr = float(torch.corrcoef(torch.stack([d0, d1]))[0, 1]); peq = float((d0 == d1).double().mean())
check("1f two motors dying at the same step draw independent d (corr ~ 0, P(equal) ~ 1/11 = 0.0909)", abs(corr) < 0.01 and abs(peq - 1 / 11) < 0.005,
      f"corr {corr:.4f}, P(equal) {peq:.4f}")

# --- 2. dmax = 0 is elementwise identical to the true context (= original code), with random resets and faults
fz = FlagDelay(n, NA, 0, "cpu", g)
same = True
hz = healthy(n)
for t in range(200):
    ne = torch.rand(n, generator=g) < 0.02
    hz[ne] = healthy(int(ne.sum()))
    tr = torch.where(torch.rand((n, NA), generator=g) < 0.05, torch.full_like(hz, -5.0), hz)
    if not torch.equal(fz.step(tr, ne, hz), tr):
        same = False
check("2a GRAM_FLAG_DELAY_MAX=0 path: actor input elementwise equal to the true context (200 steps, random faults and resets)", same)

# --- 2. actor and critic separate: the returned actor tensor is a new tensor; changing it does not touch the true one
tr = h.clone(); out = fd.step(tr, newep, h); out[:] = 123.0
check("2b actor tensor is a separate copy (writing it leaves the true / critic context unchanged)", not torch.equal(tr, out) and float(tr.abs().max()) < 10)

# --- 2b-i fault at episode step 0 is delayed too
f0 = FlagDelay(n, NA, DMAX, "cpu", g)
h0 = healthy(n)
f0.step(h0, torch.zeros(n, dtype=torch.bool), h0)          # init
h1 = healthy(n); m = torch.rand((n, NA), generator=g) < 0.1
tr = torch.where(m, torch.full_like(h1, -5.0), h1)
o = f0.step(tr, torch.ones(n, dtype=torch.bool), h1)         # first step of a new episode, already faulted
dz = f0.draw_d
want = torch.where(m & (dz == 0), torch.full_like(h1, -5.0), h1)
check("2b-ii fault present at episode step 0: actor sees the new episode's healthy value until its d", torch.equal(o, want) and bool(((dz >= 0) == m).all()),
      f"faulted motors {int(m.sum())}, of which d > 0 {int((dz[m] > 0).sum())}")

# --- 2b-iii reset clears counters and buffers
fr = FlagDelay(2, NA, DMAX, torch.device("cpu"), torch.Generator().manual_seed(3))
hh = torch.zeros((2, NA)); fr.step(hh, torch.zeros(2, dtype=torch.bool), hh)
td = hh.clone(); td[:, 4] = -5.0
fr.rem.zero_()
fr.step(td, torch.zeros(2, dtype=torch.bool), hh)
fr.rem[:, 4] = 7; fr.shown[:, 4] = 0.0                       # force env 0 / 1 mid-delay
h2 = torch.full((2, NA), 0.5)                               # new episode, new healthy values, no fault
o = fr.step(torch.stack([h2[0], td[1]]), torch.tensor([True, False]), torch.stack([h2[0], hh[1]]))
check("2b-iii reset: env 0 counters cleared, shows the new episode's values; env 1 (not reset) still inside its delay",
      int(fr.rem[0].sum()) == 0 and torch.equal(o[0], h2[0]) and int(fr.rem[1, 4]) == 6 and float(o[1, 4]) == 0.0, f"rem env0 {fr.rem[0].tolist()[:6]}")

# --- 2b-i normaliser: the motor-health context is not normalised anywhere; the obs normaliser sees only the 53 obs
rn = open(os.path.join(SRC, "algs", "gram", "gram_on_policy_runner.py"), encoding="utf-8").read()
ls_ = open(os.path.join(SRC, "algs", "gram", "legshare.py"), encoding="utf-8").read()
norm_calls = [l.strip() for l in rn.split("\n") if re.search(r"normalizer\(", l)]
check("2b-i no normaliser call takes the context (runner); legshare feeds ctx raw (xc = ctx[...] * sign)",
      all("context" not in l and "ctx" not in l for l in norm_calls) and "xc = torch.stack([ctx[:, self.fc_p[f]] * self.fc_s[f]" in ls_,
      f"{len(norm_calls)} normaliser calls, none with context")


# --- switch off = original: every added line sits under a default-off guard; the only changed original line is the storage-copy condition
ind = lambda l: len(l) - len(l.lstrip())
GUARDS = ('if int(os.environ.get("GRAM_FLAG_DELAY_MAX"', "if _fd is not None:", 'if os.environ.get("GRAM_PASSIVE_RAND"', "if self.pas is not None:")
def guarded(path, bakpath, nruns, allowed_repl):
    bak = open(bakpath, encoding="utf-8").read().split("\n"); new = open(path, encoding="utf-8").read().split("\n")
    sm = difflib.SequenceMatcher(None, bak, new, autojunk=False)
    ok, desc, nr = True, [], 0
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        nr += 1
        old, r = bak[i1:i2], new[j1:j2]
        if tag == "replace" and len(old) == 1 and len(r) == 1 and (old[0].strip(), r[0].strip()) in allowed_repl:
            desc.append("allowed condition change"); continue
        if tag != "insert":
            ok = False; desc.append(f"{tag} of original lines {old}"); continue
        body = r[1:] if r[0].strip().split("#")[0].strip() in ("_fd = None", "self.pas = None") else r
        g0 = body[0]
        o = g0.strip().startswith(GUARDS) and all(ind(l) > ind(g0) for l in body[1:] if l.strip())
        ok &= o; desc.append(f"{len(r)} lines under '{g0.strip()[:35]}' ok={o}")
    return ok and nr == nruns, "; ".join(desc)
G = os.path.join(SRC, "algs", "gram")
ok, d = guarded(os.path.join(G, "gram_on_policy_runner.py"), os.path.join(G, "gram_on_policy_runner.py.bak_1212d1"), 3,
                {("if _xct and _xct_c:", "if (_xct and _xct_c) or _fd is not None:")})
check("3a runner: switches off = original (3 changes: 2 guarded inserts + the storage-copy condition 'or _fd is not None')", ok, d)
ok, d = guarded(os.path.join(SRC, "envs", "fault_family.py"), os.path.join(SRC, "envs", "fault_family.py.bak_1212d1b"), 2, set())
check("3b fault_family: switch off = original (2 guarded inserts, no original line changed)", ok, d)

# --- J1 critic reads the true context: PPO uses context_true (when set) for values / returns and the second storage half in the update
pp = open(os.path.join(G, "gram_ppo.py"), encoding="utf-8").read()
check("4a critic: act() and compute_returns() evaluate on context_true; update() splits stored context into actor / critic halves",
      pp.count('self.context if getattr(self, "context_true", None) is None else self.context_true') == 2 and
      "ctx_c_batch = context_batch[..., self.context_true.shape[-1]:]; context_batch = context_batch[..., : self.context_true.shape[-1]]" in pp)

# --- deployable input
sys.path.insert(0, G)
import inspect, types
from d1_train import deploy_context, nominal_motor, PassiveRes
src_eval = open(os.path.join(os.path.dirname(SRC.rstrip("/")), "..", "gram_w", "source", "p0_eval.py"), encoding="utf-8").read()
m = re.search(r"\ndef deploy_context\(.*?\n    return c\n", src_eval, re.S)
check("5a deploy_context is a verbatim copy of the evaluation definition (code/gram_w/source/p0_eval.py, P0-5)",
      m is not None and m.group(0).strip() == inspect.getsource(deploy_context).strip())
n5 = 3000
sc_l = torch.rand((n5, 12), generator=g) * 0.4 + 0.8; sc_w = torch.rand((n5, 4), generator=g) * 0.4 + 0.8
dmask = torch.rand((n5, 16), generator=g) < 0.15
sc_l[dmask[:, :12]] = 0.0; sc_w[dmask[:, 12:]] = 0.0
act = lambda s: types.SimpleNamespace(get_effort_scale=lambda: s)
W = types.SimpleNamespace(base_mass_context_include=True, base_mass_context_scale=True, base_mass_context_scale_min=-1.0, base_mass_context_scale_range=4.0,
                          friction_mult_context_include=True, friction_mult_context_scale=True, friction_mult_context_scale_min=0.5,
                          friction_mult_context_scale_range=0.75, action_mult_context_include=False, joint_bias_context_include=True,
                          joint_bias_context_scale=True, joint_bias_context_scale_min=-0.1, joint_bias_context_scale_range=0.2,
                          motor_strength_mult_context_include=True, motor_strength_mult_context_scale=True,
                          motor_strength_mult_context_scale_min=0.8, motor_strength_mult_context_scale_range=0.4,
                          unwrapped=types.SimpleNamespace(scene={"robot": types.SimpleNamespace(actuators={"base_legs": act(sc_l), "wheels": act(sc_w)})}))
true = torch.rand((n5, 30), generator=g) * 2 - 1
true[:, -16:] = torch.where(dmask, torch.full((n5, 16), -5.0), -1 + 2 * (torch.cat([sc_l, sc_w], -1) - 0.8) / 0.4)
t0_ = true.clone(); dep = deploy_context(W, true)
nomv = torch.tensor([-1 + 2 * (0 - -1.0) / 4.0, -1 + 2 * (1.0 - 0.5) / 0.75] + [-1 + 2 * (0 + 0.1) / 0.2] * 12)
check("5b actor deployable input: mass, friction, 12 joint biases = nominal; healthy motors = nominal (0.0); dead motors = their true value; "
      "the true (critic) context is not modified",
      torch.allclose(dep[:, :14], nomv.expand(n5, 14)) and torch.equal(dep[:, -16:][~dmask], torch.full((int((~dmask).sum()),), nominal_motor(W)))
      and torch.equal(dep[:, -16:][dmask], true[:, -16:][dmask]) and torch.equal(true, t0_) and abs(nominal_motor(W)) < 1e-12,
      f"nominal motor {nominal_motor(W)}, dead entries {int(dmask.sum())}")

# --- passive resistance (fake PhysX view)
class View:
    def __init__(s, n, nd): s.d = torch.zeros((n, nd, 3)); s.calls = 0
    def get_dof_friction_properties(s): return s.d.clone()
    def set_dof_friction_properties(s, data, idx): s.d[idx.long()] = data[idx.long()]; s.calls += 1
NP, ND = 200000, 16
aj = torch.randperm(ND, generator=g)                              # actuator -> joint (any permutation)
V = View(NP, ND); P = PassiveRes(V, aj, NP, 0.2, 0.5, 0.30, g)
ids = torch.arange(NP); fl = torch.rand(NP, generator=g) < 0.7
P.new_episode(ids, fl)
corner = (P.c == 0.2) & (P.F == 0.5)
fr_c = float(corner[fl].double().mean())
check("6a J2 mixture: faulted episodes at exactly (0.2, 0.5) with prob 0.30; never for fault-free episodes; otherwise c in [0, 0.2], F in [0, 0.5] uniform",
      abs(fr_c - 0.30) < 0.005 and int(corner[~fl].sum()) == 0 and float(P.c.min()) >= 0 and float(P.c.max()) <= 0.2 + 1e-6 and float(P.F.max()) <= 0.5 + 1e-6
      and abs(float(P.c[fl & ~corner].mean()) - 0.1) < 0.002 and abs(float(P.F[fl & ~corner].mean()) - 0.25) < 0.005
      and abs(float(P.c[~fl].mean()) - 0.1) < 0.002,
      f"corner fraction among faulted {fr_c:.4f}; uniform part mean c {float(P.c[fl & ~corner].mean()):.4f} F {float(P.F[fl & ~corner].mean()):.4f}")
dead0 = torch.zeros((NP, 16), dtype=torch.bool)
P.write(ids, dead0)
check("6b before onset: no joint has friction", float(V.d.abs().max()) == 0.0)
on = torch.nonzero(fl).squeeze(-1)[:50000]
dd = torch.zeros((len(on), 16), dtype=torch.bool); dd[torch.arange(len(on)), torch.randint(0, 16, (len(on),), generator=g)] = True
dd |= torch.rand((len(on), 16), generator=g) < 0.1
cbefore = P.c.clone()
P.write(on, dd)
full = torch.zeros((NP, 16), dtype=torch.bool); full[on] = dd
dj = torch.zeros((NP, ND), dtype=torch.bool); dj[:, aj] = full
okv = torch.equal(V.d[dj][:, 0], P.F[:, None].expand(NP, ND)[dj]) and torch.equal(V.d[dj][:, 1], P.F[:, None].expand(NP, ND)[dj]) \
      and torch.equal(V.d[dj][:, 2], P.c[:, None].expand(NP, ND)[dj])
check("6c from onset: exactly the dead joints (via actuator->joint map) get (F, F, c) of their episode; healthy joints stay 0; other envs untouched",
      okv and float(V.d[~dj].abs().max()) == 0.0 and P.check(full)[0] == 0.0 and P.check(full)[3] == 0, f"dead joints {int(dj.sum())}")
check("6d c, F drawn once per episode (unchanged by the onset write)", torch.equal(P.c, cbefore))
rs = on[:1000]
P.new_episode(rs, torch.zeros(len(rs), dtype=torch.bool)); P.write(rs, torch.zeros((len(rs), 16), dtype=torch.bool))
check("6e reset: friction of the reset envs cleared to 0; c, F redrawn; other faulted envs keep theirs",
      float(V.d[rs].abs().max()) == 0.0 and float(V.d[on[1000:]].abs().sum()) > 0 and not torch.equal(P.c[rs], cbefore[rs]))
full[rs] = False; print(P.line("ut", full)[:600])
print("ALL PASS" if all(R) else f"FAILED {R.count(False)} of {len(R)}", flush=True)
