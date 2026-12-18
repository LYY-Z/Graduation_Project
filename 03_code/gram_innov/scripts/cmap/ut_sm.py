"""Unit test for GRAM_TEACH_SELFMIR (patch_sm.py). Run from code/gram_wfam: python ../../scripts/cmap/ut_sm.py <teachers dir> <selfmirror set> <ckpt>.
Real teachers (N26 set) + one self-mirror teacher (appended last) + synthetic minibatch of 24576 samples.
S0 switch off: patched module == .bak_20261213sm bit-identically on the N26 set (old and fast paths); with the self-mirror teacher
   the switch-off constructor still raises the old assertion.
S1 switch on, N26 set only (no self-mirror teacher): bit-identical to .bak (old and fast paths).
S2 switch on, N26 + self-mirror teacher: masks of the N26 teachers == .bak masks; targets / sel on all samples not of the
   self-mirror set == .bak (N26 only) bit-identically; self-mirror samples: guided exactly once (direct mask == its samples, mirror
   mask empty, counts) and target == the teacher's direct forward on those samples; loss == beta * mean_sel ||mu - tgt||^2;
   fast path == old path (sel, tgt, loss, grad, per-teacher sums, RNG)."""
import copy, os, sys, glob, yaml, torch
from importlib.machinery import SourceFileLoader
sys.path.insert(0, os.getcwd()); os.environ["GRAM_TEACH_PERT"] = "1"; os.environ.pop("GRAM_TEACH_LIST", None)
from source.algs.gram.gram_actor_critic import GRAMActorCritic
import source.algs.gram.gram_ppo as NEW
OLD = SourceFileLoader("gram_ppo_bak", "source/algs/gram/gram_ppo.py.bak_20261213sm").load_module()
from rsl_rl.modules import EmpiricalNormalization
dev = "cuda:0"; TD, SM, SMCK = sys.argv[1], sys.argv[2], sys.argv[3]
run = sorted(glob.glob("/data3/robotic_dog/lyy_ws/gram_innov/runs/unitree_go2w_custom/*_go2w_n26_m"))[-1]
pc = yaml.safe_load(open(run + "/params/agent.yaml"))["policy"]; pc.pop("class_name", None)
sd = torch.load(sorted(glob.glob(run + "/model_*.pt"), key=lambda f: int(f.split("_")[-1][:-3]))[-1], map_location=dev)
ents = [([int(a) for a in l.split("|")[0].split("+")], l.strip().split("|")[1]) for l in open(TD + "/teachers.txt") if "|" in l and not l.startswith("#")]
ents_s = ents + [([int(a) for a in SM.split("+")], SMCK)]
def mk(path):
    os.environ["GRAM_LEGSHARE"] = "1"; os.environ.pop("GRAM_MIRROR_AVG", None)
    ac = GRAMActorCritic(53, 53, 16, 30, **copy.deepcopy(pc)).to(dev)
    d = torch.load(path, map_location=dev); ac.load_state_dict(d["model_state_dict"], strict=False); ac.eval()
    for p in ac.parameters(): p.requires_grad_(False)
    tn = EmpiricalNormalization(shape=[53], until=None).to(dev); tn.load_state_dict(d["obs_norm_state_dict"]); tn.eval(); ac.actor._norm[0] = tn
    return ac, tn
sn = EmpiricalNormalization(shape=[53], until=None).to(dev); sn.load_state_dict(sd["obs_norm_state_dict"]); sn.eval()
N = 24576; hl = pc.get("obs_history_length", 1)
def batch(sets):
    g = torch.Generator(device=dev).manual_seed(0)
    obs = torch.randn(N, 53, device=dev, generator=g); ctx = torch.randn(N, 30, device=dev, generator=g) * 0.3
    hist = torch.randn(N, 53 * hl, device=dev, generator=g); rm = torch.zeros(N, 1, device=dev)
    pick = torch.randint(0, len(sets) * 9, (N,), device=dev, generator=g)
    for j, s in enumerate(sets):
        r = (pick == j).nonzero()[:, 0]; ctx[r[:, None], (14 + s.nonzero()[:, 0])[None, :]] = -2.0
    return obs, ctx, hist, rm
def run1(TL, data, fast):
    TL.fast = fast; TL.pert = True; TL.pacc = torch.zeros(len(TL.sets), 2, 2); TL.cnt.zero_()
    torch.manual_seed(7); torch.cuda.manual_seed(7)
    mu = torch.nn.Parameter(torch.randn(N, 16, device=dev) * 0.3)
    sel, tgt = TL.targets(*data); cnt = TL.cnt.clone(); TL.cnt.zero_(); TL.pacc.zero_()
    torch.manual_seed(7); torch.cuda.manual_seed(7)
    l = TL.loss(mu, *data); l.backward()
    return dict(sel=sel, tgt=tgt, loss=l.detach(), g=mu.grad.clone(), pacc=TL.pacc.clone(), cnt=cnt, rng=torch.cuda.get_rng_state(), mu=mu.detach())
ok = True
def chk(n, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n, flush=True)
eq = lambda a, b, ks: all(torch.equal(a[k], b[k]) for k in ks)
K = ("sel", "tgt", "loss", "g", "pacc", "cnt", "rng")
# ---- S0 switch off
os.environ.pop("GRAM_TEACH_SELFMIR", None)
TLo = OLD.TeachLoss(ents, sn, dev, 1.0, mk); TLn = NEW.TeachLoss(ents, sn, dev, 1.0, mk)
smask = torch.zeros(16, dtype=torch.bool, device=dev); smask[[int(a) for a in SM.split("+")]] = True
chk(f"self-mirror set {SM} equals its mirror", torch.equal(smask, smask[TLn.ap]))
data = batch(list(TLn.sets) + list(TLn.msets) + [smask])
for fast in (False, True):
    o = run1(TLo, data, fast); a = run1(TLn, data, fast)
    chk(f"S0 off, N26 set, fast={fast}: == .bak (sel, tgt, loss, grad, sums, counts, RNG)", eq(o, a, K))
try:
    NEW.TeachLoss(ents_s, sn, dev, 1.0, mk); chk("S0 off + self-mirror teacher raises the old assertion", False)
except AssertionError as ex:
    chk(f"S0 off + self-mirror teacher raises the old assertion ('{ex}')", "mirror not supported" in str(ex))
# ---- S1 switch on, no self-mirror teacher
os.environ["GRAM_TEACH_SELFMIR"] = "1"
TLn1 = NEW.TeachLoss(ents, sn, dev, 1.0, mk)
for fast in (False, True):
    o = run1(TLo, data, fast); a = run1(TLn1, data, fast)
    chk(f"S1 on, N26 set only, fast={fast}: == .bak", eq(o, a, K))
# ---- S2 switch on, N26 + self-mirror teacher (last)
TLs = NEW.TeachLoss(ents_s, sn, dev, 1.0, mk)
chk("S2 selfm flags: only the appended teacher", TLs.selfm == [False] * len(ents) + [True])
mo = TLo.masks(data[1]); ms = TLs.masks(data[1])
chk("S2 masks of the N26 teachers == .bak masks", all(torch.equal(x[0], y[0]) and torch.equal(x[1], y[1]) for x, y in zip(mo, ms[:-1])))
dead = data[1][:, -16:] < -1.5; own = (dead == smask).all(-1); n_own = int(own.sum())
chk(f"S2 self-mirror teacher: direct mask == its {n_own} samples, mirror mask empty", n_own > 0 and torch.equal(ms[-1][0], own) and not ms[-1][1].any())
cov = torch.stack([m for p in ms for m in p]).sum(0)
chk(f"S2 every sample guided at most once (max cover {int(cov.max())}); self-mirror samples exactly once", int(cov.max()) <= 1 and bool((cov[own] == 1).all()))
o = run1(TLo, data, False)
with torch.no_grad():
    raw = TLs._raw(data[0], sn); ac, tn = TLs.acs[-1], TLs.tnorms[-1]
    ac.act(TLs._nrm(raw[own], tn), data[1][own], data[2][own], data[3][own]); direct = ac.action_mean.clone()
for fast in (False, True):
    s = run1(TLs, data, fast)
    chk(f"S2 fast={fast}: sel / tgt on non-self-mirror samples == .bak (N26 only)", torch.equal(s["sel"][~own], o["sel"][~own]) and torch.equal(s["tgt"][~own], o["tgt"][~own]))
    chk(f"S2 fast={fast}: self-mirror samples selected, target == teacher direct forward (max abs {(s['tgt'][own] - direct).abs().max().item():.2e})",
        bool(s["sel"][own].all()) and torch.equal(s["tgt"][own], direct))
    chk(f"S2 fast={fast}: counts {s['cnt'][-1].int().tolist()} == [{n_own}, 0]; N26 counts == .bak", s["cnt"][-1].tolist() == [n_own, 0] and torch.equal(s["cnt"][:-1], o["cnt"]))
    ref = (s["mu"][s["sel"]] - s["tgt"][s["sel"]]).pow(2).sum(-1).mean()
    chk(f"S2 fast={fast}: loss {s['loss'].item():.6f} == beta * mean_sel ||mu - tgt||^2 {ref.item():.6f}", abs(s["loss"].item() - ref.item()) <= 1e-6 * abs(ref.item()))
    if fast:
        chk("S2 fast == old (sel, tgt, loss rel, grad norm rel, sums rel, counts, RNG)", torch.equal(s["sel"], s0["sel"]) and torch.equal(s["tgt"], s0["tgt"])
            and abs(s["loss"].item() - s0["loss"].item()) <= 1e-6 * abs(s0["loss"].item()) and abs(s["g"].norm().item() - s0["g"].norm().item()) <= 1e-5 * s0["g"].norm().item()
            and ((s["pacc"] - s0["pacc"]).abs() / s0["pacc"].abs().clamp_min(1e-9)).max().item() <= 1e-5 and torch.equal(s["cnt"], s0["cnt"]) and torch.equal(s["rng"], s0["rng"]))
    else:
        s0 = s
print(f"  guided {int(o['sel'].sum())} (N26) + {n_own} (self-mirror {SM}) of {N}")
print("ALL PASS" if ok else "SOME FAIL")
