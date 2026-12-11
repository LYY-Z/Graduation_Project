# 12-12 D1 unit tests (design §3 items 1, 2, 2b). Usage (server, from gram_innov):
#   $PY scripts/cmap/ut_d1.py code/gram_wfam/source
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

# --- 1. switch off = original: the patch only adds guarded lines and changes one condition
bak = open(os.path.join(SRC, "algs", "gram", "gram_on_policy_runner.py.bak_1212d1"), encoding="utf-8").read().split("\n")
new = rn.split("\n")
rem = [l for l in difflib.ndiff(bak, new) if l.startswith("- ")]
add = [l for l in difflib.ndiff(bak, new) if l.startswith("+ ")]
check("3a only one original line changed: the storage-copy condition gains 'or _fd is not None'",
      len(rem) == 1 and "if _xct and _xct_c:" in rem[0], f"removed {rem}")
sm = difflib.SequenceMatcher(None, bak, new, autojunk=False)
runs = [new[j1:j2] for tag, i1, i2, j1, j2 in sm.get_opcodes() if tag in ("insert", "replace")]
ind = lambda l: len(l) - len(l.lstrip())
gate, desc = True, []
for r in runs:
    if len(r) == 1 and "if (_xct and _xct_c) or _fd is not None:" in r[0]:
        desc.append("condition"); continue
    body = r
    if r[0].strip().startswith("_fd = None"):
        body = r[1:]
    g0 = body[0]
    ok = (g0.strip().startswith('if int(os.environ.get("GRAM_FLAG_DELAY_MAX"') or g0.strip().startswith("if _fd is not None:")) and \
         all(ind(l) > ind(g0) for l in body[1:] if l.strip())
    gate &= ok; desc.append(f"{len(r)} lines under '{g0.strip()[:40]}' ok={ok}")
check("3b every added line is inside 'if int(os.environ GRAM_FLAG_DELAY_MAX) > 0:' or 'if _fd is not None:' (plus the '_fd = None' line)",
      gate and len(runs) == 3, "; ".join(desc))
print("ALL PASS" if all(R) else f"FAILED {R.count(False)} of {len(R)}", flush=True)
