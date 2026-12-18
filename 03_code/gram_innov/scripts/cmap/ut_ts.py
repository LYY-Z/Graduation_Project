"""Unit test for GRAM_TEACH_FAST (patch_ts.py). Run from code/gram_wfam: python ../../scripts/cmap/ut_ts.py <teachers dir>.
Real teachers (N26 set) + synthetic minibatch of 24576 samples (about 11 % guided over all direct / mirror sets).
T0 switch off: patched module == .bak module bit-identically (targets, loss, mu-gradient, per-teacher sums, counts, CUDA RNG state).
T1 fast vs old (same module): targets max abs diff <= 1e-6; loss rel diff <= 1e-6; gradient norm rel diff <= 1e-5; per-teacher sums rel
   <= 1e-5; counts equal; CUDA RNG state after the call equal (same teacher forwards -> same random draws in ac.act).
Cases: (a) plain (direct + mirror sides); (b) GRAM_TEACH_LIST (two list combos, direct + mirror); (c) one teacher with an empty subset."""
import copy, os, sys, glob, yaml, torch
from importlib.machinery import SourceFileLoader
sys.path.insert(0, os.getcwd()); os.environ["GRAM_TEACH_PERT"] = "1"
from source.algs.gram.gram_actor_critic import GRAMActorCritic
import source.algs.gram.gram_ppo as NEW
OLD = SourceFileLoader("gram_ppo_bak", "source/algs/gram/gram_ppo.py.bak_20261213ts").load_module()
from rsl_rl.modules import EmpiricalNormalization
dev = "cuda:0"; TD = sys.argv[1]
run = sorted(glob.glob("/data3/robotic_dog/lyy_ws/gram_innov/runs/unitree_go2w_custom/*_go2w_n26_m"))[-1]
pc = yaml.safe_load(open(run + "/params/agent.yaml"))["policy"]; pc.pop("class_name", None)
sd = torch.load(sorted(glob.glob(run + "/model_*.pt"), key=lambda f: int(f.split("_")[-1][:-3]))[-1], map_location=dev)
ents = [([int(a) for a in l.split("|")[0].split("+")], l.strip().split("|")[1]) for l in open(TD + "/teachers.txt") if "|" in l and not l.startswith("#")]
def mk(path):
    os.environ["GRAM_LEGSHARE"] = "1"; os.environ.pop("GRAM_MIRROR_AVG", None)
    ac = GRAMActorCritic(53, 53, 16, 30, **copy.deepcopy(pc)).to(dev)
    d = torch.load(path, map_location=dev); ac.load_state_dict(d["model_state_dict"], strict=False); ac.eval()
    for p in ac.parameters(): p.requires_grad_(False)
    tn = EmpiricalNormalization(shape=[53], until=None).to(dev); tn.load_state_dict(d["obs_norm_state_dict"]); tn.eval(); ac.actor._norm[0] = tn
    return ac, tn
sn = EmpiricalNormalization(shape=[53], until=None).to(dev); sn.load_state_dict(sd["obs_norm_state_dict"]); sn.eval()
N = 24576; hl = pc.get("obs_history_length", 1)
def batch(TL, empty=None):
    g = torch.Generator(device=dev).manual_seed(0)
    obs = torch.randn(N, 53, device=dev, generator=g); ctx = torch.randn(N, 30, device=dev, generator=g) * 0.3
    hist = torch.randn(N, 53 * hl, device=dev, generator=g); rm = torch.zeros(N, 1, device=dev)
    sets = list(TL.sets) + list(TL.msets) + [p for l in TL.lsets for q in l for p in q]
    pick = torch.randint(0, len(sets) * 9, (N,), device=dev, generator=g)
    for j, s in enumerate(sets):
        if empty is not None and (torch.equal(s, TL.sets[empty]) or torch.equal(s, TL.msets[empty])): continue
        r = (pick == j).nonzero()[:, 0]; ctx[r[:, None], (14 + s.nonzero()[:, 0])[None, :]] = -2.0
    return obs, ctx, hist, rm
def run1(TL, data, fast):
    TL.fast = fast; TL.pert = True; TL.pacc = torch.zeros(len(TL.sets), 2, 2); TL.cnt.zero_()
    torch.manual_seed(7); torch.cuda.manual_seed(7)
    mu = torch.nn.Parameter(torch.randn(N, 16, device=dev) * 0.3)
    sel, tgt = TL.targets(*data); TL.cnt.zero_(); TL.pacc.zero_()
    torch.manual_seed(7); torch.cuda.manual_seed(7)
    l = TL.loss(mu, *data); l.backward()
    return dict(sel=sel, tgt=tgt, loss=l.detach(), g=mu.grad.clone(), pacc=TL.pacc.clone(), cnt=TL.cnt.clone(), rng=torch.cuda.get_rng_state())
ok = True
def chk(n, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n, flush=True)
for case in ("a plain", "b list", "c empty"):
    if case == "b list": os.environ["GRAM_TEACH_LIST"] = "8+12=0+8+12;4+8=0+4+8"
    else: os.environ.pop("GRAM_TEACH_LIST", None)
    TLn = NEW.TeachLoss(ents, sn, dev, 1.0, mk); TLo = OLD.TeachLoss(ents, sn, dev, 1.0, mk)
    data = batch(TLn, empty=3 if case == "c empty" else None)
    if case == "c empty": chk(f"{case}: teacher {TLn.names[3]} has no sample", not any(m.any() for m in TLn.masks(data[1])[3]))
    o = run1(TLo, data, False); a = run1(TLn, data, False); b = run1(TLn, data, True)
    print(f"  [{case}] guided {int(o['sel'].sum())} of {N}; per-teacher counts {o['cnt'][:, 0].int().tolist()} / {o['cnt'][:, 1].int().tolist()}")
    chk(f"{case} T0 off == .bak (tgt, loss, grad, sums, counts, RNG)", all(torch.equal(o[k], a[k]) for k in o))
    td = (o["tgt"] - b["tgt"]).abs().max().item(); lr_ = abs(o["loss"].item() - b["loss"].item()) / abs(o["loss"].item())
    gr = abs(o["g"].norm().item() - b["g"].norm().item()) / o["g"].norm().item(); gm = (o["g"] - b["g"]).abs().max().item()
    pr = ((o["pacc"] - b["pacc"]).abs() / o["pacc"].abs().clamp_min(1e-9)).max().item()
    chk(f"{case} T1 fast: tgt max abs {td:.2e} <= 1e-6", td <= 1e-6)
    chk(f"{case} T1 fast: loss rel {lr_:.2e} <= 1e-6", lr_ <= 1e-6)
    chk(f"{case} T1 fast: grad norm rel {gr:.2e} <= 1e-5 (grad max abs diff {gm:.2e})", gr <= 1e-5)
    chk(f"{case} T1 fast: per-teacher sums rel {pr:.2e} <= 1e-5, counts equal, sel equal", pr <= 1e-5 and torch.equal(o["cnt"], b["cnt"]) and torch.equal(o["sel"], b["sel"]))
    chk(f"{case} T1 fast: CUDA RNG state after == old", torch.equal(o["rng"], b["rng"]))
print("ALL PASS" if ok else "SOME FAIL")
