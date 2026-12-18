"""12-13 plan item 14 (13-R) unit test for patch_ar.py (GRAM_TEACH_LIST in TeachLoss). Fake teachers: action_mean = 0.1 * obs[:, :16]
+ context dead-flag dims + teacher id, so the target shows which teacher acted and which flags it read.
 T1 a list combo is guided by the named teacher, and the teacher reads the sample's own (true) flags (the list combo, not its own set);
 T2 the mirror of a list combo is guided by the mirrored teacher: target = M^-1 teacher(M o, M c), teacher id of the list owner;
 T3 empty list: masks, targets and loss bit-identical to the pre-patch TeachLoss (gram_ppo.py.bak_20261213ar); with a list, the
    teachers' own / mirror samples keep bit-identical targets and unrelated samples stay unguided.
 T4 sampling (fault_family draw logic replicated on the same tensors): p2 = 0 gives the identical km as the pre-patch draw.
Usage: ut_ar.py <code/gram_wfam dir>"""
import importlib.util, os, sys, torch
sys.path.insert(0, sys.argv[1])
os.environ.pop("GRAM_TEACH_LIST", None); os.environ.pop("GRAM_TEACH_PERT", None)
from source.algs.gram import gram_ppo as NEW
import importlib.machinery
_ld = importlib.machinery.SourceFileLoader("gp_bak", os.path.join(sys.argv[1], "source/algs/gram/gram_ppo.py.bak_20261213ar"))
spec = importlib.util.spec_from_loader("gp_bak", _ld); OLD = importlib.util.module_from_spec(spec); _ld.exec_module(OLD)


class FT:
    def __init__(s, tid): s.tid = tid
    def act(s, o, c, h, r): s.action_mean = 0.1 * o[:, :16] + c[:, -16:] + s.tid


class Nrm: pass


mk = lambda p: (FT(float(p)), Nrm())
ENT = [([8, 12], "1"), ([4, 8], "2"), ([3, 4, 6, 11], "3")]
MIR = {0: 1, 1: 0, 2: 3, 3: 2}
mir = lambda c: sorted(4 * (a // 4) + MIR[a % 4] for a in c)
rows = [[8, 12], [0, 8, 12], mir([0, 8, 12]), [5], [3, 4, 6, 11], mir([8, 12]), [4, 8, 15], mir([4, 8, 15]), []]
N = len(rows); g = torch.Generator().manual_seed(0)
obs = torch.randn(N, 53, generator=g); ctx = torch.rand(N, 30, generator=g) * 2 - 1
ctx[:, -16:] = 0.0
for i, r in enumerate(rows):
    ctx[i, 14 + 16 - 16 + torch.tensor(r, dtype=torch.long)] = -2.0 if r else 0.0
assert all(set((ctx[i, -16:] < -1.5).nonzero().flatten().tolist()) == set(r) for i, r in enumerate(rows))
hist = torch.zeros(N, 1, 53); rm = torch.zeros(N, 1)
mu = torch.randn(N, 16, generator=g)

# T3a: empty list, bit-identical to the pre-patch class
a = OLD.TeachLoss(ENT, Nrm(), "cpu", 1.0, mk); b = NEW.TeachLoss(ENT, Nrm(), "cpu", 1.0, mk)
sa, ta = a.targets(obs, ctx, hist, rm); sb, tb = b.targets(obs, ctx, hist, rm)
assert torch.equal(sa, sb) and torch.equal(ta, tb)
assert all(torch.equal(x[0], y[0]) and torch.equal(x[1], y[1]) for x, y in zip(a.masks(ctx), b.masks(ctx)))
assert torch.equal(a.loss(mu, obs, ctx, hist, rm), b.loss(mu, obs, ctx, hist, rm))
print("T3a empty list bit-identical: PASS")

os.environ["GRAM_TEACH_LIST"] = "8+12=0+8+12,4+8+12;4+8=4+8+15"
c = NEW.TeachLoss(ENT, Nrm(), "cpu", 1.0, mk)
sc, tc = c.targets(obs, ctx, hist, rm)
# T1: row 1 (0+8+12) -> teacher 1 (8+12), true flags of 0+8+12; row 6 (4+8+15) -> teacher 2
for i, tid in ((1, 1.0), (6, 2.0)):
    exp = 0.1 * obs[i, :16] + ctx[i, -16:] + tid
    assert sc[i] and torch.allclose(tc[i], exp), i
    assert ((tc[i] - 0.1 * obs[i, :16] - tid) < -1.5).nonzero().flatten().tolist() == rows[i]   # the teacher read the list combo's flags
print("T1 list combo -> named teacher, reads the true flags of the list combo: PASS")
# T2: row 2 = mirror of 0+8+12 -> mirrored teacher 1; row 7 = mirror of 4+8+15 -> mirrored teacher 2
for i, tid in ((2, 1.0), (7, 2.0)):
    om = obs[i:i + 1][:, c.op] * c.os; cm = ctx[i:i + 1][:, c.cp] * c.cs
    t_ = (0.1 * om[:, :16] + cm[:, -16:] + tid)[:, c.ap] * c.as_
    assert sc[i] and torch.allclose(tc[i], t_[0]), i
    for other in (1.0, 2.0, 3.0):
        if other != tid:
            assert not torch.allclose(tc[i], ((0.1 * om[:, :16] + cm[:, -16:] + other)[:, c.ap] * c.as_)[0])
print("T2 mirror of a list combo -> mirrored list-owner teacher: PASS")
# T3b: own / mirror samples unchanged; unrelated rows unguided
for i in (0, 4, 5):
    assert sc[i] and torch.equal(tc[i], tb[i]) and sb[i], i
for i in (3, 8):
    assert not sc[i] and not sb[i], i
assert int(sc.sum()) == int(sb.sum()) + 4
print("T3b with a list: own / mirror targets bit-identical, unrelated rows unguided: PASS")
# guard: a list combo equal to a teacher set is refused
os.environ["GRAM_TEACH_LIST"] = "8+12=4+8"
try:
    NEW.TeachLoss(ENT, Nrm(), "cpu", 1.0, mk); raise SystemExit("guard failed")
except AssertionError:
    print("guard: list combo equal to another teacher set refused: PASS")
os.environ.pop("GRAM_TEACH_LIST")

# T4: sampling draw, p2 = 0 identical to the pre-patch logic (replicated from fault_family.py)
k = 4096; km0 = torch.zeros(k, 16, dtype=torch.bool); km0[torch.arange(k), torch.randint(0, 16, (k,))] = True; km0[:1000] = False
tsets = torch.zeros(10, 16, dtype=torch.bool); tsets[torch.arange(10), torch.arange(10)] = True
lsets = torch.zeros(4, 16, dtype=torch.bool); lsets[torch.arange(4), torch.arange(12, 16)] = True
def old(km, p):
    torch.manual_seed(5); km = km.clone(); sel = km.any(-1) & (torch.rand(k) < p); km[sel] = tsets[torch.randint(0, 10, (k,))][sel]; return km, sel
def new(km, p, p2):
    torch.manual_seed(5); km = km.clone(); r = torch.rand(k); f = km.any(-1); sel = f & (r < p); km[sel] = tsets[torch.randint(0, 10, (k,))][sel]
    if p2 > 0:
        s2 = f & (r >= p) & (r < p + p2); km[s2] = lsets[torch.randint(0, 4, (k,))][s2]; sel = sel | s2
    return km, sel
ko, so = old(km0, 0.2); kn, sn = new(km0, 0.2, 0.0)
assert torch.equal(ko, kn) and torch.equal(so, sn)
k2, s2 = new(km0, 0.1, 0.1)
fr_t = float((k2[:, :10].any(-1) & s2).sum()) / float(km0.any(-1).sum()); fr_l = float((k2[:, 12:].any(-1) & s2 & ~k2[:, :10].any(-1)).sum()) / float(km0.any(-1).sum())
print(f"T4 sampling: p2 = 0 identical to pre-patch: PASS; p = p2 = 0.1: teacher-set share {fr_t:.3f}, list share {fr_l:.3f} of faulted")
assert abs(fr_t - 0.1) < 0.02 and abs(fr_l - 0.1) < 0.02
print("UT ar ALL PASS")
