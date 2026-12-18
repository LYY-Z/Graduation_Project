"""12-13 plan item 23: unit test of GRAM_CLIP_FIX / GRAM_CLIP_MAXNORM / GRAM_GRADNORM_LOG (patch_clipfix.py + clipfix.py).
Real GRAMActorCritic from the BBASEX config (shared-leg actor, robust_as_zeros false) loaded from BBASEX model_14497 (model + Adam state),
real GRAMPPO.update() on a synthetic rollout (actions / log-probs / values from the loaded policy, dep-train context layout
actor 30 + critic 30), 4 minibatches x 5 epochs per update as in training.
Run from code/gram_wfam: python ut_clipfix.py <patched gram_ppo.py> <original gram_ppo.py>
 (a) switches off: patched == original bit for bit (md5 of all weights + Adam state after N updates), plain and with teacher
     (TEACH_FAST, V-rho 0.3); GRAM_GRADNORM_LOG=1 (every update) also bit-identical (read only).
 (b) GRAM_CLIP_FIX=1: groups == the constructor's three iterators (same tensors, same order); after the clip of every minibatch
     each group's norm <= bound and == min(pre, bound) (clip_grad_norm_ semantics); bound = max_grad_norm (1.0) by default,
     and = GRAM_CLIP_MAXNORM for 0.3 and 5.0; the original code's post-clip norms shown for comparison.
 (c) why ac_robust_params "received 17 tensors and returned 0": grad state of each group after the real loss's backward.
 (d) GRAM_CLIP_FIX=1 together with GRAM_TEACH (5 P1 teachers) + GRAM_TEACH_FAST=1 + GRAM_TEACH_PERT=1 + V-rho (0.3 and inf) +
     GRAM_LEGSHARE=1: runs, bound holds, weights finite."""
import copy, glob, hashlib, os, sys
if os.environ.get("UT_DET", "0") == "1":   # deterministic CUDA kernels (must be set before CUDA init)
    os.environ["CUBLAS_WORKSPACE_CONFIG"] = ":4096:8"
import torch, yaml
from importlib.machinery import SourceFileLoader
sys.path.insert(0, os.getcwd())
for k in ("GRAM_CLIP_FIX", "GRAM_CLIP_MAXNORM", "GRAM_GRADNORM_LOG", "GRAM_GRADNORM_EVERY", "GRAM_TEACH_FAST", "GRAM_TEACH_PERT",
          "GRAM_TEACH_LIST", "GRAM_TEACH_SELFMIR", "GRAM_SYM_AUG", "GRAM_PAN_OFFICIAL", "GRAM_MIRROR_AVG", "GRAM_LS_NOBIT"):
    os.environ.pop(k, None)
os.environ["GRAM_LEGSHARE"] = "1"
from source.algs.gram.gram_actor_critic import GRAMActorCritic
from source.algs.gram.gram_adversary import GRAMAdversary
from source.algs.gram import clipfix as CF
from rsl_rl.modules import EmpiricalNormalization
NEW = SourceFileLoader("gp_new", sys.argv[1]).load_module()
OLD = SourceFileLoader("gp_old", sys.argv[2]).load_module()
dev = "cuda:0"
if os.environ.get("UT_DET", "0") == "1":
    torch.use_deterministic_algorithms(True); torch.backends.cudnn.benchmark = False
print(f"deterministic algorithms: {torch.are_deterministic_algorithms_enabled()}", flush=True)
RUN = glob.glob("/data3/robotic_dog/lyy_ws/gram_innov/runs/unitree_go2w_custom/*_go2w_bbasex_s1")[0]
CK = torch.load(RUN + "/model_14497.pt", map_location=dev)
AG = yaml.safe_load(open(RUN + "/params/agent.yaml"))
PC = AG["policy"]; PC.pop("class_name", None); ALG = dict(AG["algorithm"]); ALG.pop("class_name", None)
import inspect
from rsl_rl.algorithms import PPO as _PPO
_acc = set(inspect.signature(_PPO.__init__).parameters)
DROP = sorted(k for k in ALG if k not in _acc); ALG = {k: v for k, v in ALG.items() if k in _acc}
print(f"algorithm keys not accepted by this rsl_rl PPO.__init__ (dropped, as the runner's version must): {DROP}", flush=True)
TEACH = "/data3/robotic_dog/lyy_ws/gram_innov/tmp/teach_p1"
NE, T, HL = 512, 24, PC["obs_history_length"]
ok = True


def chk(name, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + name, flush=True)


def mk_teacher(path):
    ac = GRAMActorCritic(53, 53, 16, 30, **copy.deepcopy(PC)).to(dev)
    d = torch.load(path, map_location=dev); ac.load_state_dict(d["model_state_dict"], strict=False); ac.eval()
    for p_ in ac.parameters(): p_.requires_grad_(False)
    tn = EmpiricalNormalization(shape=[53], until=None).to(dev); tn.load_state_dict(d["obs_norm_state_dict"]); tn.eval(); ac.actor._norm[0] = tn
    return ac, tn


def build(MOD, teach=None):
    torch.manual_seed(0); torch.cuda.manual_seed(0)
    ac = GRAMActorCritic(53, 53, 16, 30, **copy.deepcopy(PC)).to(dev)
    ac.load_state_dict(CK["model_state_dict"])
    on = EmpiricalNormalization(shape=[53], until=None).to(dev); on.load_state_dict(CK["obs_norm_state_dict"]); on.eval(); ac.actor._norm[0] = on
    alg = MOD.GRAMPPO(ac, device=dev, **copy.deepcopy(ALG))
    alg.init_storage(NE, T, HL, [53], [53], [16], [1])
    adv = GRAMAdversary(53, 1, **copy.deepcopy(PC)).to(dev)
    alg.init_extras(torch.zeros(NE, 60, device=dev), adv, None, False, AG["num_learning_epochs_finetune"], AG["history_loss_actions"],
                    AG["history_loss_robust_as_zeros"], AG["history_loss_adapt_only"], AG["history_loss_epinet_separate"], AG["history_lr"],
                    AG["adversary_update_every"])
    alg.optimizer.load_state_dict(copy.deepcopy(CK["optimizer_state_dict"]))   # deep copy: Adam.load_state_dict keeps same-device tensors by reference and steps them in place
    alg.context_true = torch.zeros(NE, 30, device=dev)   # as GRAM_DEP_TRAIN=1: storage context = [actor 30 | critic 30]
    if teach is not None:
        ents = [([int(a) for a in l.split("|")[0].split("+")], l.strip().split("|")[1]) for l in open(TEACH + "/teachers.txt") if "|" in l and not l.startswith("#")]
        alg.teach = MOD.TeachLoss(ents, on, dev, 1.0, mk_teacher)
        if teach != "none":
            from source.algs.gram.vrho import VRho
            alg.vrho = VRho(alg, teach)
    fill(alg, ac)
    return alg


def fill(alg, ac):
    g = torch.Generator(device=dev).manual_seed(1); s = alg.storage; B = T * NE
    obs = torch.randn(B, 53, device=dev, generator=g); hist = torch.randn(B, HL, 53, device=dev, generator=g)
    ctx = torch.randn(B, 30, device=dev, generator=g) * 0.3; ctx[:, -16:] = 0.5
    sets = [[8, 12], [4, 8], [3, 4, 6, 11], [1, 6, 13], [4, 8, 11], [2], [5, 9], [0, 3, 7, 10]]
    pick = torch.randint(0, 3 * len(sets), (B,), device=dev, generator=g)
    for j, st in enumerate(sets):
        r = (pick == j).nonzero()[:, 0]; ctx[r[:, None], (14 + torch.tensor(st, device=dev))[None, :]] = -2.0
    rm = torch.zeros(B, 1, device=dev)
    with torch.no_grad():
        a = ac.act(obs, ctx, hist, rm); lp = ac.get_actions_log_prob(a); mu = ac.action_mean; sg = ac.action_std
        v = ac.evaluate(obs, ctx, hist, rm)
    ret = v + 0.3 * torch.randn(v.shape, device=dev, generator=g); A = ret - v; A = (A - A.mean()) / (A.std() + 1e-8)
    sh = lambda x: x.reshape(T, NE, *x.shape[1:]).clone()
    s.observations.copy_(sh(obs)); s.observations_history.copy_(sh(hist))
    if getattr(s, "privileged_observations", None) is not None: s.privileged_observations.copy_(sh(obs))
    s.actions.copy_(sh(a)); s.actions_log_prob.copy_(sh(lp.reshape(-1, 1))); s.mu.copy_(sh(mu)); s.sigma.copy_(sh(sg))
    s.values.copy_(sh(v)); s.returns.copy_(sh(ret)); s.advantages.copy_(sh(A)); s.rewards.zero_(); s.dones.zero_()
    s.context = sh(torch.cat([ctx, ctx], -1)); s.robust_masks.zero_()


def run(alg, n, post=None):
    """n updates; post(alg) is called right before every optimizer.step (after the clip calls)."""
    if post is not None:
        h = alg.optimizer.register_step_pre_hook(lambda opt, args, kw: post(alg))
    for k in range(n):
        torch.manual_seed(100 + k); torch.cuda.manual_seed(100 + k)
        if getattr(alg, "teach", None) is not None: alg.teach.set_iter(k)
        alg.update()
    if post is not None: h.remove()
    return alg


def md5(alg):
    h = hashlib.md5()
    for k, v in alg.actor_critic.state_dict().items():
        h.update(k.encode()); h.update(v.detach().cpu().contiguous().numpy().tobytes())
    for i, st in sorted(alg.optimizer.state_dict()["state"].items()):
        for kk in sorted(st):
            t = st[kk]; h.update(f"{i}{kk}".encode()); h.update(t.detach().cpu().contiguous().numpy().tobytes() if torch.is_tensor(t) else str(t).encode())
    return h.hexdigest()


def gn(ps):
    gs = [p.grad for p in ps if p.grad is not None]
    return 0.0 if not gs else float(torch.linalg.vector_norm(torch.stack([torch.linalg.vector_norm(x) for x in gs])))


def norms_recorder(store):
    def post(alg):
        store.append([gn(p) for _, p in CF._build_view(alg)])
    return post


N = 4   # 4 updates = 80 minibatches
# ---------------- (a) switches off: bit-identical
def sdiff(a, b):
    sa, sb = a.actor_critic.state_dict(), b.actor_critic.state_dict()
    return max(float((sa[k].float() - sb[k].float()).abs().max()) for k in sa)


for teach in (None, "0.3"):
    if teach: os.environ["GRAM_TEACH_FAST"] = "1"; os.environ["GRAM_TEACH_PERT"] = "1"
    o1 = run(build(OLD, teach), N); o2 = run(build(OLD, teach), N); n1 = run(build(NEW, teach), N)
    mo, mo2, mn = md5(o1), md5(o2), md5(n1)
    chk(f"(a) control, teacher {teach}: original run twice -> same md5 ({mo} / {mo2}; max abs weight diff {sdiff(o1, o2):.3e})", mo == mo2)
    chk(f"(a) off, teacher {teach}: patched == original after {N} updates (md5 {mn}; max abs weight diff {sdiff(o1, n1):.3e})", mo == mn)
    os.environ["GRAM_GRADNORM_LOG"] = "1"; os.environ["GRAM_GRADNORM_EVERY"] = "1"
    l1 = run(build(NEW, teach), N)
    chk(f"(a) GRAM_GRADNORM_LOG=1 (every update), teacher {teach}: == original (read only; max abs weight diff {sdiff(o1, l1):.3e})", md5(l1) == mo)
    del o1, o2, n1, l1
    for k in ("GRAM_GRADNORM_LOG", "GRAM_GRADNORM_EVERY", "GRAM_TEACH_FAST", "GRAM_TEACH_PERT"): os.environ.pop(k, None)
# ---------------- (c) grad state of each group after the real loss (first minibatch, original code, before its clip calls)
alg = build(OLD); ac = alg.actor_critic; st = {}
def first(alg_, st=st):
    if st: return
    for n, ps in CF._build_view(alg_):
        st[n] = (len(ps), sum(p.grad is None for p in ps), sum(p.grad is not None and not bool(p.grad.any()) for p in ps),
                 sum(p.grad is not None and bool(p.grad.any()) for p in ps))
torch.manual_seed(100); h = alg.optimizer.register_step_pre_hook(lambda o, a, k: first(alg)); alg.update(); h.remove()
for n, (tot, none, zero, nz) in st.items():
    print(f"  (c) group {n}: {tot} tensors; grad None {none}, grad exactly 0 {zero}, grad nonzero {nz}")
ids = lambda ps: [id(p) for p in ps]
fresh = build(OLD)
chk("(c) robust group: every grad exactly zero or None (robust branch used with robust_masks = 0)", st["robust"][3] == 0)
print(f"  (c) robust_as_zeros {ac.robust_as_zeros}; robust_log_std is log_std: {ac.robust_log_std is ac.log_std}; "
      f"original iterators after one update: ac_adapt_params {len(list(ac.ac_adapt_params))}, ac_robust_params {len(list(ac.ac_robust_params))}, "
      f"context_params {len(list(ac.context_params))} tensors left")
# ---------------- (b) groups == the constructor's iterators (fresh model, iterators not consumed yet)
fa = fresh.actor_critic; vw = dict(CF._build_view(fresh))
chk("(b) adapt group == ac_adapt_params (same tensors, same order)", ids(vw["adapt"]) == ids(list(fa.ac_adapt_params)))
chk("(b) robust group == ac_robust_params", ids(vw["robust"]) == ids(list(fa.ac_robust_params)))
chk("(b) context group == context_params", ids(vw["context"]) == ids(list(fa.context_params)))
allp = [set(ids(v)) for v in vw.values()]
chk("(b) groups pairwise disjoint", all(not (allp[i] & allp[j]) for i in range(3) for j in range(i + 1, 3)))
optp = set(id(p) for g_ in fresh.optimizer.param_groups for p in g_["params"])
chk(f"(b) every grouped tensor is in the optimizer ({sum(map(len, allp))} grouped, {len(optp)} in Adam)", set().union(*allp) <= optp)
# original code: post-clip norms per minibatch (for comparison)
rec = []; run(build(OLD), 1, norms_recorder(rec))
print(f"  (b) original code, update 1: post-clip adapt norm minibatch 1 {rec[0][0]:.4f}, minibatches 2..20 max {max(r[0] for r in rec[1:]):.4f} "
      f"min {min(r[0] for r in rec[1:]):.4f}; context max {max(r[2] for r in rec):.4f}")
for bound in (None, "0.3", "5.0"):
    os.environ["GRAM_CLIP_FIX"] = "1"
    if bound: os.environ["GRAM_CLIP_MAXNORM"] = bound
    m = float(bound) if bound else float(ALG["max_grad_norm"])
    pre = []; _orig = CF.clip_all
    def wrap(alg_, _o=_orig):
        r = _o(alg_); pre.append([float(x) for x in r]); return r
    CF.clip_all = wrap; post = []
    run(build(NEW), N, norms_recorder(post)); CF.clip_all = _orig
    nmb = len(post); worst = max(max(r) for r in post)
    sem = all(abs(q - min(p, m)) <= 1e-4 * max(1.0, min(p, m)) for pr, po in zip(pre, post) for p, q in zip(pr, po))
    act = [sum(p[j] > m for p in pre) for j in range(3)]
    chk(f"(b) CLIP_FIX bound {m:g} ({'GRAM_CLIP_MAXNORM ' + bound if bound else 'default = max_grad_norm'}): {nmb} minibatches, every group <= bound "
        f"after clip (max {worst:.6f}); pre-clip > bound in {act} minibatches (adapt, robust, context)", nmb == 4 * 5 * N and worst <= m * (1 + 1e-5))
    chk(f"(b) bound {m:g}: post-clip norm == min(pre-clip, bound) for every group and minibatch", sem)
    os.environ.pop("GRAM_CLIP_FIX", None); os.environ.pop("GRAM_CLIP_MAXNORM", None)
# ---------------- (d) CLIP_FIX + teacher + TEACH_FAST + TEACH_PERT + V-rho + LEGSHARE
os.environ.update(GRAM_CLIP_FIX="1", GRAM_TEACH_FAST="1", GRAM_TEACH_PERT="1", GRAM_GRADNORM_LOG="1", GRAM_GRADNORM_EVERY="2")
for rho in ("0.3", "inf"):
    post = []
    try:
        a_ = run(build(NEW, rho), N, norms_recorder(post)); err = None
    except Exception as ex:   # noqa
        err = repr(ex); a_ = None
    fin = a_ is not None and all(bool(torch.isfinite(v).all()) for v in a_.actor_critic.state_dict().values())
    chk(f"(d) CLIP_FIX + TEACH_FAST + TEACH_PERT + V-rho {rho} + LEGSHARE + GRADNORM_LOG: no error ({err}), weights finite, "
        f"{len(post)} minibatches all groups <= 1.0 (max {max(max(r) for r in post) if post else float('nan'):.6f})",
        err is None and fin and len(post) == 4 * 5 * N and max(max(r) for r in post) <= 1.0 + 1e-5)
print("ALL PASS" if ok else "SOME FAIL")
