"""12-13 (coordinator (c)): where does the teacher-guidance time go? Builds the N26 TeachLoss exactly as gram_on_policy_runner does
(teachers from tmp/teach_n26, policy cfg from the go2w_n26_m run's params/agent.yaml), a synthetic minibatch of 24576 samples whose
dead sets are drawn like a training minibatch (about 11 % guided, spread over the 22 sets), and times (a) the existing targets() +
per_teacher_sums, (b) a prototype with one host sync per minibatch (stacked masks, one nonzero, index_select). Also checks (b) == (a).
Run from code/gram_wfam: python ../../scripts/cmap/bench_teach.py <teachers dir> [reps]"""
import copy, os, sys, time, glob, yaml, torch
sys.path.insert(0, os.getcwd())
from source.algs.gram.gram_actor_critic import GRAMActorCritic
from source.algs.gram.gram_ppo import TeachLoss
from source.algs.gram.teach_pert import per_teacher_sums
from rsl_rl.modules import EmpiricalNormalization
dev = "cuda:0"; TD = sys.argv[1]; REPS = int(sys.argv[2]) if len(sys.argv) > 2 else 20
run = sorted(glob.glob("/data3/robotic_dog/lyy_ws/gram_innov/runs/unitree_go2w_custom/*_go2w_n26_m"))[-1]
pc = yaml.safe_load(open(run + "/params/agent.yaml"))["policy"]; pc.pop("class_name", None)
ents = [([int(a) for a in l.split("|")[0].split("+")], l.strip().split("|")[1]) for l in open(TD + "/teachers.txt") if "|" in l and not l.startswith("#")]
sd = torch.load(sorted(glob.glob(run + "/model_*.pt"), key=lambda f: int(f.split("_")[-1][:-3]))[-1], map_location=dev)
def mk(path):
    os.environ["GRAM_LEGSHARE"] = "1"; os.environ.pop("GRAM_MIRROR_AVG", None)
    ac = GRAMActorCritic(53, 53, 16, 30, **copy.deepcopy(pc)).to(dev)   # runner asserts num_critic_obs == 53 for teacher runs
    d = torch.load(path, map_location=dev); r = ac.load_state_dict(d["model_state_dict"], strict=False); ac.eval()
    assert not [k for k in list(r.missing_keys) + list(r.unexpected_keys) if k.startswith(("actor.", "log_std", "context_encoder"))]
    for p in ac.parameters(): p.requires_grad_(False)
    tn = EmpiricalNormalization(shape=[53], until=None).to(dev); tn.load_state_dict(d["obs_norm_state_dict"]); tn.eval(); ac.actor._norm[0] = tn
    return ac, tn
sn = EmpiricalNormalization(shape=[53], until=None).to(dev); sn.load_state_dict(sd["obs_norm_state_dict"]); sn.eval()
TL = TeachLoss(ents, sn, dev, 1.0, mk)
N = 24576; g = torch.Generator(device=dev).manual_seed(0)
obs = torch.randn(N, 53, device=dev, generator=g); ctx = torch.randn(N, 30, device=dev, generator=g) * 0.3
hl = pc.get("obs_history_length", 1); hist = torch.randn(N, 53 * hl if hl else 53, device=dev, generator=g); rm = torch.zeros(N, 1, device=dev)
sets = [s for s in TL.sets] + [m for m in TL.msets]
pick = torch.randint(0, len(sets) * 9, (N,), device=dev, generator=g)
for j, s in enumerate(sets):
    rows = pick == j; ctx[rows.nonzero()[:, 0][:, None], (14 + s.nonzero()[:, 0])[None, :]] = -2.0
mu = torch.randn(N, 16, device=dev, generator=g)

def fast(TL, obs_n, ctx, hist, rmask):
    Nn = obs_n.shape[0]; ms = TL.masks(ctx)
    M = torch.stack([torch.stack([d_, m_]) for d_, m_ in ms]).reshape(-1, Nn)
    nz = M.nonzero(); cl = M.sum(-1).tolist()
    sp = torch.split(nz[:, 1], cl); tgt = torch.zeros(Nn, 16, device=obs_n.device)
    raw = TL._raw(obs_n, TL.snorm)
    with torch.no_grad():
        for i in range(len(ms)):
            ac, tn = TL.acs[i], TL.tnorms[i]
            if cl[2 * i]:
                ix = sp[2 * i]; ac.act(TL._nrm(raw.index_select(0, ix), tn), ctx.index_select(0, ix), hist.index_select(0, ix), rmask.index_select(0, ix)); tgt[ix] = ac.action_mean
            if cl[2 * i + 1]:
                ix = sp[2 * i + 1]
                ac.act(TL._nrm(raw.index_select(0, ix)[:, TL.op] * TL.os, tn), ctx.index_select(0, ix)[:, TL.cp] * TL.cs, hist.index_select(0, ix), rmask.index_select(0, ix))
                tgt[ix] = ac.action_mean[:, TL.ap] * TL.as_
    sel = M.any(0)
    e = (mu - tgt).pow(2).sum(-1)
    pt = torch.stack([M.float() @ e, M.float().sum(-1)], -1).reshape(len(ms), 2, 2).cpu()
    return sel, tgt, pt

def old():
    sel, tgt = TL.targets(obs, ctx, hist, rm); pt = per_teacher_sums(mu, tgt, TL.masks(ctx)); return sel, tgt, pt
for f in (old, lambda: fast(TL, obs, ctx, hist, rm)): f()
torch.cuda.synchronize()
for name, f in (("old", old), ("fast", lambda: fast(TL, obs, ctx, hist, rm))):
    torch.manual_seed(1); torch.cuda.synchronize(); t0 = time.time()
    for _ in range(REPS): out = f()
    torch.cuda.synchronize(); print(f"{name}: {1000 * (time.time() - t0) / REPS:.1f} ms per minibatch ({len(ents)} teachers, {int(out[0].sum())} of {N} guided)")
a = old(); b = fast(TL, obs, ctx, hist, rm)
print("sel equal", torch.equal(a[0], b[0]), "| tgt max abs diff", (a[1] - b[1]).abs().max().item(), "| per-teacher sums max rel diff",
      ((a[2] - b[2]).abs() / a[2].abs().clamp_min(1e-9)).max().item())
t0 = time.time(); torch.cuda.synchronize()
with torch.no_grad():
    for _ in range(REPS): TL.acs[0].act(TL._nrm(obs[:200], TL.tnorms[0]), ctx[:200], hist[:200], rm[:200])
torch.cuda.synchronize(); print(f"one teacher forward on 200 samples: {1000 * (time.time() - t0) / REPS:.2f} ms")
