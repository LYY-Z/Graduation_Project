"""12-14 reviewer item 2: unit test of GRAM_CLIP_FIX on the domain_rand algorithm path (R18RJMm: --alg_name domain_rand
--no_robust_use_latent_critic, plain net, no LEGSHARE). Same method as ut_clipfix.py, but:
  real GRAMActorCritic from the go2w_rjmm_s1 config (alg_name domain_rand, robust_as_zeros false, robust_use_latent_actor / critic false)
  loaded from go2w_rjmm_s1 model_9999 (model + Adam state); robust_masks = 1 as the runner sets them with robust_train_only (runner
  _update_robust_masks), so the robust branch is the one that learns.
 (a) switch off: patched gram_ppo.py == original bit for bit (md5 of weights + Adam state after N updates); GRAM_GRADNORM_LOG=1 also.
 (b) groups == the constructor's three iterators (same tensors, same order, disjoint, all in Adam) -> the patch covers this path;
     GRAM_CLIP_FIX=1: every minibatch, every group's post-clip norm <= bound and == min(pre, bound).
 (c) which groups get gradients on this path (robust expected nonzero, adapt expected zero), and the original code's post-clip norms.
Run from code/gram_wfam: python ut_clipfix_dr.py <patched gram_ppo.py> <original gram_ppo.py>"""
import copy, glob, hashlib, inspect, os, sys
import torch, yaml
from importlib.machinery import SourceFileLoader
sys.path.insert(0, os.getcwd())
for k in list(os.environ):
    if k.startswith("GRAM_"): os.environ.pop(k)
os.environ["GRAM_DEP_TRAIN"] = "1"
from source.algs.gram.gram_actor_critic import GRAMActorCritic
from source.algs.gram.gram_adversary import GRAMAdversary
from source.algs.gram import clipfix as CF
from rsl_rl.modules import EmpiricalNormalization
from rsl_rl.algorithms import PPO as _PPO
NEW = SourceFileLoader("gp_new", sys.argv[1]).load_module()
OLD = SourceFileLoader("gp_old", sys.argv[2]).load_module()
dev = "cuda:0"
RUN = glob.glob("/data3/robotic_dog/lyy_ws/gram_innov/runs/unitree_go2w_custom/*_go2w_rjmm_s1")[0]
CK = torch.load(RUN + "/model_9999.pt", map_location=dev)
AG = yaml.safe_load(open(RUN + "/params/agent.yaml"))
print(f"config {RUN}/params/agent.yaml: alg_name {AG['alg_name']}, robust_train_only {AG['robust_train_only']}, adapt_train_only {AG['adapt_train_only']}, "
      f"robust_as_zeros {AG['policy']['robust_as_zeros']}, robust_use_latent_actor {AG['policy']['robust_use_latent_actor']}, "
      f"robust_use_latent_critic {AG['policy']['robust_use_latent_critic']}, max_grad_norm {AG['algorithm']['max_grad_norm']}", flush=True)
PC = AG["policy"]; PC.pop("class_name", None); ALG = dict(AG["algorithm"]); ALG.pop("class_name", None)
_acc = set(inspect.signature(_PPO.__init__).parameters); ALG = {k: v for k, v in ALG.items() if k in _acc}
NE, T, HL = 512, 24, PC["obs_history_length"]
ok = True


def chk(name, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + name, flush=True)


def build(MOD):
    torch.manual_seed(0); torch.cuda.manual_seed(0)
    ac = GRAMActorCritic(53, 53, 16, 30, **copy.deepcopy(PC)).to(dev)
    ac.load_state_dict(CK["model_state_dict"])
    assert not hasattr(ac.actor, "_norm")   # plain net: obs normalisation lives in the runner, not in the actor (nothing to attach)
    alg = MOD.GRAMPPO(ac, device=dev, **copy.deepcopy(ALG))
    alg.init_storage(NE, T, HL, [53], [53], [16], [1])
    adv = GRAMAdversary(53, 1, **copy.deepcopy(PC)).to(dev)
    alg.init_extras(torch.zeros(NE, 60, device=dev), adv, None, False, AG["num_learning_epochs_finetune"], AG["history_loss_actions"],
                    AG["history_loss_robust_as_zeros"], AG["history_loss_adapt_only"], AG["history_loss_epinet_separate"], AG["history_lr"],
                    AG["adversary_update_every"])
    alg.optimizer.load_state_dict(copy.deepcopy(CK["optimizer_state_dict"]))
    alg.context_true = torch.zeros(NE, 30, device=dev)
    fill(alg, ac)
    return alg


def fill(alg, ac):
    g = torch.Generator(device=dev).manual_seed(1); s = alg.storage; B = T * NE
    obs = torch.randn(B, 53, device=dev, generator=g); hist = torch.randn(B, HL, 53, device=dev, generator=g)
    ctx = torch.randn(B, 30, device=dev, generator=g) * 0.3; ctx[:, -16:] = 0.5
    rm = torch.ones(B, 1, device=dev)   # robust_train_only: runner sets every mask to 1
    with torch.no_grad():
        a = ac.act(obs, ctx, hist, rm); lp = ac.get_actions_log_prob(a); mu = ac.action_mean; sg = ac.action_std
        v = ac.evaluate(obs, ctx, hist, rm)
    ret = v + 0.3 * torch.randn(v.shape, device=dev, generator=g); A = ret - v; A = (A - A.mean()) / (A.std() + 1e-8)
    sh = lambda x: x.reshape(T, NE, *x.shape[1:]).clone()
    s.observations.copy_(sh(obs)); s.observations_history.copy_(sh(hist))
    if getattr(s, "privileged_observations", None) is not None: s.privileged_observations.copy_(sh(obs))
    s.actions.copy_(sh(a)); s.actions_log_prob.copy_(sh(lp.reshape(-1, 1))); s.mu.copy_(sh(mu)); s.sigma.copy_(sh(sg))
    s.values.copy_(sh(v)); s.returns.copy_(sh(ret)); s.advantages.copy_(sh(A)); s.rewards.zero_(); s.dones.zero_()
    s.context = sh(torch.cat([ctx, ctx], -1)); s.robust_masks.fill_(1.0)


def run(alg, n, post=None):
    if post is not None:
        h = alg.optimizer.register_step_pre_hook(lambda opt, args, kw: post(alg))
    for k in range(n):
        torch.manual_seed(100 + k); torch.cuda.manual_seed(100 + k); alg.update()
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


N = 4
# (a) off
o1 = run(build(OLD), N); o2 = run(build(OLD), N); n1 = run(build(NEW), N)
chk(f"(a) control: original twice -> same md5 ({md5(o1)} / {md5(o2)})", md5(o1) == md5(o2))
chk(f"(a) off: patched == original after {N} updates ({md5(n1)})", md5(o1) == md5(n1))
os.environ["GRAM_GRADNORM_LOG"] = "1"; os.environ["GRAM_GRADNORM_EVERY"] = "1"
l1 = run(build(NEW), N)
chk("(a) GRAM_GRADNORM_LOG=1 (every update): == original (read only)", md5(l1) == md5(o1))
os.environ.pop("GRAM_GRADNORM_LOG"); os.environ.pop("GRAM_GRADNORM_EVERY"); del o1, o2, n1, l1
# (c) which groups get gradients (original code, first minibatch)
alg = build(OLD); st = {}
def first(alg_):
    if st: return
    for n, ps in CF._build_view(alg_):
        st[n] = (len(ps), sum(p.grad is None for p in ps), sum(p.grad is not None and not bool(p.grad.any()) for p in ps),
                 sum(p.grad is not None and bool(p.grad.any()) for p in ps), gn(ps))
torch.manual_seed(100); h = alg.optimizer.register_step_pre_hook(lambda o, a, k: first(alg)); alg.update(); h.remove()
for n, (tot, none, zero, nz, nrm) in st.items():
    print(f"  (c) group {n}: {tot} tensors; grad None {none}, exactly 0 {zero}, nonzero {nz}; post-clip norm (original, minibatch 1) {nrm:.4f}")
chk("(c) robust group has nonzero gradients on this path (it is the branch being trained)", st["robust"][3] > 0)
# (b) groups == iterators
fresh = build(OLD); fa = fresh.actor_critic; vw = dict(CF._build_view(fresh)); ids = lambda ps: [id(p) for p in ps]
chk(f"(b) group names {list(vw)} == [adapt, robust, context]", list(vw) == ["adapt", "robust", "context"])
chk("(b) adapt group == ac_adapt_params", ids(vw["adapt"]) == ids(list(fa.ac_adapt_params)))
chk("(b) robust group == ac_robust_params", ids(vw["robust"]) == ids(list(fa.ac_robust_params)))
chk("(b) context group == context_params", ids(vw["context"]) == ids(list(fa.context_params)))
allp = [set(ids(v)) for v in vw.values()]
optp = set(id(p) for g_ in fresh.optimizer.param_groups for p in g_["params"])
chk("(b) groups pairwise disjoint", all(not (allp[i] & allp[j]) for i in range(3) for j in range(i + 1, 3)))
chk(f"(b) every grouped tensor is in Adam ({sum(map(len, allp))} grouped, {len(optp)} in Adam)", set().union(*allp) <= optp)
rec = []; run(build(OLD), 1, norms_recorder(rec))
print(f"  (b) original code, update 1: robust post-clip norm minibatch 1 {rec[0][1]:.4f}, minibatches 2..20 max {max(r[1] for r in rec[1:]):.4f} "
      f"min {min(r[1] for r in rec[1:]):.4f}")
for bound in (None, "0.3"):
    os.environ["GRAM_CLIP_FIX"] = "1"
    if bound: os.environ["GRAM_CLIP_MAXNORM"] = bound
    m = float(bound) if bound else float(ALG["max_grad_norm"])
    pre = []; _orig = CF.clip_all
    def wrap(alg_, _o=_orig):
        r = _o(alg_); pre.append([float(x) for x in r]); return r
    CF.clip_all = wrap; post = []
    a_ = run(build(NEW), N, norms_recorder(post)); CF.clip_all = _orig
    worst = max(max(r) for r in post)
    sem = all(abs(q - min(p, m)) <= 1e-4 * max(1.0, min(p, m)) for pr, po in zip(pre, post) for p, q in zip(pr, po))
    act = [sum(p[j] > m for p in pre) for j in range(3)]
    fin = all(bool(torch.isfinite(v).all()) for v in a_.actor_critic.state_dict().values())
    chk(f"(b) CLIP_FIX bound {m:g}: {len(post)} minibatches, every group <= bound after clip (max {worst:.6f}); pre-clip > bound in {act} "
        f"minibatches (adapt, robust, context); weights finite", len(post) == 4 * 5 * N and worst <= m * (1 + 1e-5) and fin)
    chk(f"(b) bound {m:g}: post-clip == min(pre-clip, bound) for every group and minibatch", sem)
    os.environ.pop("GRAM_CLIP_FIX", None); os.environ.pop("GRAM_CLIP_MAXNORM", None)
print("ALL PASS" if ok else "SOME FAIL")
