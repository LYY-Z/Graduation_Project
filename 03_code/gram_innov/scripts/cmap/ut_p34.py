"""12-18 G34 probe unit tests (CPU, no simulator). Usage (from gram_innov):
  ut_p34.py <new fault_family.py> <old fault_family.py> <new legshare.py> <old legshare.py> <fold B file> <R18LSC checkpoint>
Hold-out sampler (GRAM_FF_HOLDOUT): FaultFamily._sample of the patched file is run on a stub object (only the attributes
_sample reads), 1e6 resets per arm.
  H1 switch off: patched == old file, bit-identical draws (kmask, onset, ftype, a1) for the same seed
  H2 switch on: 0 held-out triples in 1e6 resets; LUT = 128 triples (fold B, mirror-closed)
  H3 shares none / 1 / 2 / 3 / 4 dead / whole leg: on vs off (different seeds) within 4 standard errors, and vs the prior
  H4 3-sets: allowed triples uniform (chi-square / df), every fold-A three-leg triple drawn, none of fold B
  H5 (referee B2) 4-sets containing a held-out triple: 1200 of 1820 marked, 0 drawn in 1e6 resets, the clean 4-sets uniform
  (run twice: <fold file> = fold B (training on A) and fold A (training on B); "fold A" in the messages = the training fold)
Shared-fixed actor (GRAM_LS_FIXED):
  L1 switch off: patched == old file, bit-identical actor output (same weights, normalizer set)
  L2 parameter count: off == on == R18LSC checkpoint actor
  L3 left-right equivariance f(M o, M c) = M f(o, c) for aligned (off) and fixed (on), trained R18LSC weights and random wide weights
  L4 fixed: FL / FR outputs equal to aligned, RL / RR differ; rear input rows = front rows except the bit
  N1 (referee 5.2) fixed: normalisation statistic identical to the aligned arm's"""
import importlib.util, math, os, sys
import torch

newff, oldff, newls, oldls, foldB, ck = sys.argv[1:7]
R = []


def rep(name, ok, info=""):
    R.append(ok); print(("PASS " if ok else "FAIL ") + name + (f"  ({info})" if info else ""), flush=True)


def load(path, nm):
    sp = importlib.util.spec_from_file_location(nm, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


# ---------------------------------------------------------------- hold-out sampler
FFn, FFo = load(newff, "ff_new"), load(oldff, "ff_old")


def stub(mod, n, hold):
    s = object.__new__(mod.FaultFamily)
    s.dev = "cpu"; s.n = n; s.na = 16
    s.act_leg = torch.tensor([a % 4 for a in range(16)])
    s.p_healthy = 0.5; s.type_p = torch.ones(4) / 4; s.weak_lo, s.weak_hi = 0.0, 0.5
    s.p_onset0 = 0.5; s.onset_max = 750; s.mode = "kdead"
    s.kp = torch.tensor([0.30, 0.25, 0.25, 0.10, 0.10]); s.p_wholeleg = 0.05
    s.h2e = s.bal = s.rjm = s.multi = False; s.plr = None; s.upw = 0.0
    s.ftype = torch.full((n,), -1, dtype=torch.long); s.kmask = torch.zeros((n, 16), dtype=torch.bool)
    s.a1 = torch.zeros(n, dtype=torch.long); s.a2 = torch.full((n,), -1, dtype=torch.long); s.sval = torch.zeros(n)
    s.onset = torch.zeros(n, dtype=torch.long); s.active = torch.zeros(n, dtype=torch.bool)
    if mod is FFn:
        s.hold = None
        if hold:
            s.hold = mod.holdout_lut(foldB, "cpu"); s.bitw = (2 ** torch.arange(16)).long()
            s.hold4 = mod.superset_lut(s.hold); s.hold_any = s.hold | s.hold4
            s.hold_draw = torch.zeros(65536, dtype=torch.long); s.hold_on = torch.zeros(65536, dtype=torch.long)
            s.hold_cat = torch.zeros(6, dtype=torch.long); s.hold_redraw = 0
            tl = mod.three_leg_codes("cpu"); s.hold_own = tl[~s.hold[tl]]
    return s


N, CH = 1_000_000, 100_000
# H1
a, b = stub(FFn, CH, False), stub(FFo, CH, False)
torch.manual_seed(7); a._sample(torch.arange(CH)); torch.manual_seed(7); b._sample(torch.arange(CH))
rep("H1 switch off: patched _sample == old _sample (kmask, onset, ftype, a1; 1e5 resets, same seed)",
    all(torch.equal(getattr(a, k), getattr(b, k)) for k in ("kmask", "onset", "ftype", "a1")))


def run(hold, seed):
    s = stub(FFn, CH, hold); torch.manual_seed(seed)
    cat = torch.zeros(6, dtype=torch.long); codes = torch.zeros(65536, dtype=torch.long); bw = (2 ** torch.arange(16)).long()
    for _ in range(N // CH):
        s._sample(torch.arange(CH))
        km = s.kmask; c = (km.long() * bw).sum(-1)
        wl = (km.sum(-1) == 4) & torch.stack([(km & (s.act_leg[None] == l)).sum(-1) == 4 for l in range(4)]).any(0)
        cat += torch.bincount(torch.where(wl, torch.full_like(c, 5), km.sum(-1)), minlength=6)
        codes += torch.bincount(c, minlength=65536)
    return s, cat, codes


son, con, kon = run(True, 11)
soff, coff, koff = run(False, 12)
lut = son.hold
tl = FFn.three_leg_codes("cpu")
B = set(int(x) for x in tl[lut[tl]]); A = set(int(x) for x in tl[~lut[tl]])
nB = sum(1 for _ in open(foldB) if _.strip())
rep("H2 LUT: fold B file lines 128, LUT 128 codes, all three-leg, mirror-closed",
    nB == 128 and int(lut.sum()) == 128 and len(B) == 128 and len(A) == 128, f"file {nB}, LUT {int(lut.sum())}")
rep("H2 switch on: held-out triples in 1e6 resets = 0", int(kon[lut].sum()) == 0, f"held-out {int(kon[lut].sum())}; off-arm had {int(koff[lut].sum())}")
# H3 (a 4-set that is a whole leg can also come from the k = 4 draw; both arms are counted the same way)
pon, poff = con.double() / N, coff.double() / N
se = torch.sqrt(poff * (1 - poff) / N * 2)
prior = torch.tensor([0.95 * .30, 0.95 * .25, 0.95 * .25, 0.95 * .10, 0.95 * .10, 0.05], dtype=torch.float64)
rep("H3 shares none/1/2/3/4/whole leg: on vs off within 4 SE", bool(((pon - poff).abs() <= 4 * se).all()),
    "on " + "/".join(f"{x:.4f}" for x in pon) + " | off " + "/".join(f"{x:.4f}" for x in poff) + " | prior " + "/".join(f"{x:.4f}" for x in prior))
# H4
allc = torch.tensor([sum(1 << i for i in t) for t in __import__("itertools").combinations(range(16), 3)])
allowed = allc[~lut[allc]]
cnt = kon[allowed].double(); exp = cnt.sum() / len(allowed)
chi = float(((cnt - exp) ** 2 / exp).sum()); df = len(allowed) - 1
z = (chi - df) / math.sqrt(2 * df)
rep("H4 allowed 3-sets uniform (chi-square vs df, |z| < 4)", len(allowed) == 432 and abs(z) < 4, f"{len(allowed)} allowed, chi2 {chi:.1f}, df {df}, z {z:+.2f}, mean per triple {exp:.1f}")
own = torch.tensor(sorted(A)); offB = torch.tensor(sorted(B))
rep("H4 every fold-A three-leg triple drawn; on/off ratio of 3-set draws ~ 560/432",
    bool((kon[own] > 0).all()), f"fold A min/max draws {int(kon[own].min())}/{int(kon[own].max())}; 3-set draws on {int(kon[allc].sum())} off {int(koff[allc].sum())}; "
    f"fold-A triple mean on/off {float(kon[own].double().mean() / koff[own].double().mean()):.3f} (560/432 = {560 / 432:.3f})")

# H5 (referee B2): 4-sets containing a held-out triple
from itertools import combinations as _cb
l4 = torch.tensor([sum(1 << i for i in t) for t in _cb(range(16), 4)])
sup = son.hold4
clean4 = l4[~sup[l4]]
rep("H5 superset LUT: 1200 of 1820 4-sets contain a held-out triple, 620 clean; only 4-sets marked",
    int(sup[l4].sum()) == 1200 and len(clean4) == 620 and int(sup.sum()) == 1200, f"marked {int(sup[l4].sum())}, clean {len(clean4)}, total marked {int(sup.sum())}")
rep("H5 switch on: 4-sets containing a held-out triple in 1e6 resets = 0", int(kon[sup].sum()) == 0,
    f"on {int(kon[sup].sum())}; off-arm had {int(koff[sup].sum())}")
c4 = kon[clean4].double(); e4 = c4.sum() / 620; chi4 = float(((c4 - e4) ** 2 / e4).sum()); z4 = (chi4 - 619) / math.sqrt(2 * 619)
wlc = torch.tensor([sum(1 << (4 * t + l) for t in range(4)) for l in range(4)])
rep("H5 clean 4-sets uniform (chi-square vs df 619, |z| < 4; the 4 whole-leg sets excluded from the test, they also get the whole-leg draw)",
    abs(((lambda c: (float(((c - c.sum() / len(c)) ** 2 / (c.sum() / len(c))).sum()) - (len(c) - 1)) / math.sqrt(2 * (len(c) - 1)))(kon[clean4[~torch.isin(clean4, wlc)]].double()))) < 4,
    f"620 clean, mean per set {e4:.1f}; 4-set draws on {int(kon[l4].sum())} off {int(koff[l4].sum())}; clean-set mean on/off {float(c4.mean() / koff[clean4].double().mean()):.3f}")

# ---------------------------------------------------------------- shared-fixed actor
LSo = load(oldls, "ls_old")


class Norm:
    def __init__(self, g):
        self._mean = torch.randn(1, 53, generator=g); self._std = torch.rand(1, 53, generator=g) + 0.5; self.eps = 1e-2


def mk(mod, fixed):
    os.environ["GRAM_LS_FIXED"] = "1" if fixed else "0"
    m = mod.LegShareActor([512, 256, 128], torch.nn.ELU()); os.environ.pop("GRAM_LS_FIXED")
    return m


g = torch.Generator().manual_seed(3); nrm = Norm(g)
LSn = load(newls, "ls_new")
off_new, off_old, on_new = mk(LSn, False), mk(LSo, False), mk(LSn, True)
sd = torch.load(ck, map_location="cpu", weights_only=False)["model_state_dict"]
act = {k[6:]: v for k, v in sd.items() if k.startswith("actor.")}
for m in (off_new, off_old, on_new):
    m.load_state_dict(act); m._norm[0] = nrm
x = torch.randn(4096, 53, generator=g); c = torch.randn(4096, 30, generator=g)
with torch.no_grad():
    y_new, y_old, y_fix = off_new(x, c), off_old(x, c), on_new(x, c)
rep("L1 switch off: patched == old legshare, bit-identical output (R18LSC weights, normalizer set)", torch.equal(y_new, y_old))
np_ = lambda m: sum(p.numel() for p in m.parameters())
rep("L2 parameter count off == on == R18LSC checkpoint actor", np_(off_new) == np_(on_new) == sum(v.numel() for v in act.values()),
    f"off {np_(off_new)}, on {np_(on_new)}, checkpoint {sum(v.numel() for v in act.values())}")
op, os_, cp, cs = LSn._maps()["M"]
op, os_, cp, cs = torch.tensor(op), torch.tensor(os_), torch.tensor(cp), torch.tensor(cs)
ap, as_ = op[21:37] - 21, os_[21:37]
mu, sdv = nrm._mean.reshape(-1), nrm._std.reshape(-1) + nrm.eps


def mirror_err(m):
    raw = x * sdv + mu
    xm = (raw[:, op] * os_ - mu) / sdv; cm = c[:, cp] * cs
    with torch.no_grad():
        y, ym = m(x, c), m(xm, cm)
    return float((ym - y[:, ap] * as_).abs().max()), float(y.abs().max())


for nm, m in (("aligned (off)", off_new), ("fixed (on)", on_new)):
    e, s_ = mirror_err(m); rep(f"L3 equivariance, R18LSC weights, {nm}: max |f(Mo,Mc) - M f(o,c)| < 1e-4", e < 1e-4, f"error {e:.2e}, max |a| {s_:.2f}")
torch.manual_seed(5)
w_off, w_on = mk(LSn, False), mk(LSn, True)
for p in w_off.parameters():
    torch.nn.init.normal_(p, 0, 0.15)
w_on.load_state_dict(w_off.state_dict())
for nm, m in (("aligned (off)", w_off), ("fixed (on)", w_on)):
    m._norm[0] = nrm; e, s_ = mirror_err(m); rep(f"L3 equivariance, random wide weights, {nm}: error < 1e-4 relative to scale", e < 1e-4 * max(1.0, s_), f"error {e:.2e}, max |a| {s_:.2f}")
# control: a non-equivariant map (swap only obs, not ctx) must fail
raw = x * sdv + mu; xm = (raw[:, op] * os_ - mu) / sdv
with torch.no_grad():
    ec = float((on_new(xm, c) - on_new(x, c)[:, ap] * as_).abs().max())
rep("L3 control: mirroring obs but not context breaks equivariance (error > 1e-2)", ec > 1e-2, f"error {ec:.2e}")
yf, ya = y_fix.reshape(-1, 4, 4), y_new.reshape(-1, 4, 4)   # (N, type, leg)
front_eq = torch.equal(yf[:, :, :2], ya[:, :, :2]); rear_d = float((yf[:, :, 2:] - ya[:, :, 2:]).abs().max())
rep("L4 fixed vs aligned: FL / FR outputs identical, RL / RR differ", front_eq and rear_d > 1e-3, f"rear max diff {rear_d:.3f}")
with torch.no_grad():
    fi = on_new.frame_inputs(x, c)
rep("L4 fixed input rows: RL row = FL row, RR row = FR row except the bit; bits 0,0,1,1",
    torch.equal(fi[2, :, :-1], fi[0, :, :-1]) and torch.equal(fi[3, :, :-1], fi[1, :, :-1]) and fi[:, 0, -1].tolist() == [0, 0, 1, 1])
# N1 (referee item 5.2): normalisation of the fixed arm = that of the aligned arm (same runner statistics)
with torch.no_grad():
    fo_ = off_new.frame_inputs(x, c)
    n_ = off_new._norm[0]; mu_, sd_ = n_._mean.reshape(-1), n_._std.reshape(-1) + n_.eps
    st_on = ((mu_[on_new.fo_p] * on_new.fo_s).mean(0), sd_[on_new.fo_p].mean(0))
    st_off = ((mu_[off_new.fo_p] * off_new.fo_s).mean(0), sd_[off_new.fo_p].mean(0))
rep("N1 fixed arm normalisation: statistic buffers (fo_p, fo_s) and the resulting mean / std equal on vs off; FL / FR input rows identical",
    torch.equal(on_new.fo_p, off_new.fo_p) and torch.equal(on_new.fo_s, off_new.fo_s) and torch.equal(st_on[0], st_off[0])
    and torch.equal(st_on[1], st_off[1]) and torch.equal(fi[:2], fo_[:2]))
print("ALL PASS" if all(R) else f"FAILED {R.count(False)} of {len(R)}")
sys.exit(0 if all(R) else 1)
