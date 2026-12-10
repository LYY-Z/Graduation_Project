"""12-10 §7.33 C1 unit tests for TeachLoss.distill_loss (CPU). Run from code/gram_wfam:
  python ut_distill.py <dir with gram_ppo_old.py and gram_ppo_new.py>
Fake linear actors stand in for the checkpoints (as tmp/anc_ut/ut_anchor.py); masks / mirror maps are the real code."""
import hashlib, importlib.util, sys
import torch

sys.path.insert(0, ".")
D = sys.argv[1]


def load(name):
    sp = importlib.util.spec_from_file_location(name, f"{D}/{name}.py"); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


OLD, NEW = load("gram_ppo_old"), load("gram_ppo_new")
dev = "cpu"; torch.manual_seed(0)


class Norm:
    def __init__(self, s):
        g = torch.Generator().manual_seed(s); self._mean = torch.randn(1, 53, generator=g); self._std = torch.rand(1, 53, generator=g) + 0.5; self.eps = 1e-2


class Fake(torch.nn.Module):
    def __init__(self, s):
        super().__init__(); torch.manual_seed(s); self.l = torch.nn.Linear(83, 16)

    def act(self, o, c, h, r):
        self.action_mean = self.l(torch.cat([o, c], -1)); return self.action_mean


def mk(path):
    s = {"bFL": 1, "aFL": 2, "anc": 3}[path]; ac = Fake(s)
    for p in ac.parameters():
        p.requires_grad_(False)
    return ac, Norm(s)


ENT = [([8, 12], "bFL"), ([4, 8], "aFL")]
snorm = Norm(9)
N = 60; ctx = torch.randn(N, 30) * 0.3; ctx[:, -16:] = 0.5
def put(rows, idx):
    for r in rows:
        ctx[r, -16:][idx] = -2.0
put(range(12, 18), [8, 12]); put(range(18, 24), [4, 8]); put(range(24, 30), [9, 13]); put(range(30, 36), [5, 9])
put(range(36, 42), [0, 1]); put(range(42, 48), [8]); put(range(48, 54), [4, 8, 12]); put(range(54, 60), [2, 6, 10, 14])
obs = torch.randn(N, 53); hist = torch.zeros(N, 1); rm = torch.zeros(N, 1)
ok = True


def chk(name, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + name, flush=True)


def fresh():
    T = NEW.TeachLoss(ENT, snorm, dev, 1.0, mk); a, n = mk("anc"); T.set_anchor(a, n, 1.0); return T


# expected full target: specialists (incl. mirror) on rows 12-35, anchor elsewhere
T = fresh()
sel, tgt = T.targets(obs, ctx, hist, rm)
exp_sel = torch.zeros(N, dtype=torch.bool); exp_sel[12:36] = True
chk("specialist rows = exactly 12-35 (8+12, 4+8, 9+13, 5+9)", torch.equal(sel, exp_sel))
with torch.no_grad():
    T.anchor.act(T._nrm(T._raw(obs, snorm), T.atn), ctx, hist, rm); anc_all = T.anchor.action_mean.clone()
full = torch.where(sel[:, None], tgt, anc_all)
stud = torch.nn.Linear(53, 16)
T = fresh(); mu = stud(obs); L = T.distill_loss(mu, obs, ctx, hist, rm)
man = (mu - full).pow(2).sum(-1).mean()
chk(f"distill loss = mean over all 60 samples of 16-dim squared error to the full target ({L.item():.6f} vs {man.item():.6f})", abs(L.item() - man.item()) < 1e-5)
chk(f"guided fraction logged = 24/60 ({T.dsel:.4f})", abs(T.dsel - 0.4) < 1e-6)
T = fresh(); L0 = T.distill_loss(full.clone(), obs, ctx, hist, rm)
chk(f"distill loss = 0 when student mean == full target ({L0.item():.2e})", L0.item() < 1e-10)
T = fresh(); L1 = T.distill_loss(full.clone() + 0.1, obs, ctx, hist, rm)
chk(f"distill loss = 0.16 for a +0.1 offset ({L1.item():.6f})", abs(L1.item() - 0.16) < 1e-5)
# mirror rows use M^-1 teacher(M o, M c): row 24 (9+13) target equals bFL on mirrored input mapped back
T = fresh(); b = T.acs[0]; tn = T.tnorms[0]
with torch.no_grad():
    b.act(T._nrm(T._raw(obs[24:25], snorm)[:, T.op] * T.os, tn), ctx[24:25][:, T.cp] * T.cs, hist[24:25], rm[24:25]); mt = b.action_mean[:, T.ap] * T.as_
chk("mirror row target = M teacher(M o, M c)", torch.allclose(full[24:25], mt, atol=1e-6))
# gradient only to the student
T = fresh(); stud.zero_grad(); L = T.distill_loss(stud(obs), obs, ctx, hist, rm); L.backward()
chk("gradient reaches the student", stud.weight.grad is not None and stud.weight.grad.abs().sum() > 0)
chk("no gradient on teachers / anchor", all(p.grad is None for a in T.acs + [T.anchor] for p in a.parameters()))
# off path: loss() identical old vs new (same inputs, same anchor / beta)
def run(M):
    torch.manual_seed(5); s_ = torch.nn.Linear(53, 16); T_ = M.TeachLoss(ENT, snorm, dev, 1.0, mk); a, n = mk("anc"); T_.set_anchor(a, n, 0.7)
    l = T_.loss(s_(obs), obs, ctx, hist, rm); l.backward()
    return hashlib.md5((f"{l.item():.10f}" + "".join(f"{x:.8f}" for x in s_.weight.grad.flatten().tolist())).encode()).hexdigest()
h0, h1 = run(OLD), run(NEW)
chk(f"existing TeachLoss.loss unchanged old vs new (md5 {h0[:8]} / {h1[:8]})", h0 == h1)
print("ALL PASS" if ok else "SOME FAILED", flush=True)
