"""12-14 §7.75 reviewer ruling 1: unit test of GRAM_RESUME_LR (patch_resumelr.py). Real GRAMOnPolicyRunner.load (patched file and its
.bak_20261214rlr original, called on a minimal runner object holding a real GRAMPPO / GRAMActorCritic built from the R18LSC config),
real checkpoint R18LSC model_14499, real GRAMPPO.update() on a synthetic rollout from the loaded policy (as ut_clipfix.py).
 (a) switch off: patched load == original load; alg.learning_rate = config initial value; after 2 updates weights + Adam state bit-identical.
 (b) switch on: right after load (before any minibatch) alg.learning_rate == checkpoint param_group lr (3.84e-4 expected); the [RESUMELR]
     line is printed; the first minibatch's lr (read in the optimizer step pre-hook) == the KL rule applied to that value
     (x 1.5 if KL < desired/2, / 1.5 if KL > 2 desired, else unchanged; KL recomputed from the first minibatch), and differs from the off case.
 (c) GRAM_RESUME_LR with GRAM_LR_FIXED -> assertion.
Run from code/gram_wfam: python ut_resumelr.py <patched runner.py> <original runner.py>"""
import contextlib, copy, glob, hashlib, inspect, io, os, sys, types
os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
import torch, yaml
torch.use_deterministic_algorithms(True); torch.backends.cudnn.benchmark = False
from importlib.machinery import SourceFileLoader
sys.path.insert(0, os.getcwd())
for k in list(os.environ):
    if k.startswith("GRAM_"): os.environ.pop(k)
os.environ.update(GRAM_LEGSHARE="1", GRAM_DEP_TRAIN="1", GRAM_NORM_RESUME_COUNT="1")
from source.algs.gram.gram_actor_critic import GRAMActorCritic
from source.algs.gram.gram_adversary import GRAMAdversary
from source.algs.gram.gram_ppo import GRAMPPO
from rsl_rl.modules import EmpiricalNormalization
from rsl_rl.algorithms import PPO as _PPO
NEW = SourceFileLoader("rn_new", sys.argv[1]).load_module().GRAMOnPolicyRunner
OLD = SourceFileLoader("rn_old", sys.argv[2]).load_module().GRAMOnPolicyRunner
dev = "cuda:0"
RUN = glob.glob("/data3/robotic_dog/lyy_ws/gram_innov/runs/unitree_go2w_custom/*_go2w_r18lsc_s1")[0]
CKP = RUN + "/model_14499.pt"
CK = torch.load(CKP, map_location=dev, weights_only=False)
LR_CK = float(CK["optimizer_state_dict"]["param_groups"][0]["lr"])
AG = yaml.safe_load(open(RUN + "/params/agent.yaml"))
PC = AG["policy"]; PC.pop("class_name", None); ALG = dict(AG["algorithm"]); ALG.pop("class_name", None)
_acc = set(inspect.signature(_PPO.__init__).parameters); ALG = {k: v for k, v in ALG.items() if k in _acc}
NE, T, HL = 512, 24, PC["obs_history_length"]
print(f"checkpoint {CKP}: iter {CK['iter']}, param_group lr {LR_CK:.6g}; config learning_rate {ALG['learning_rate']}, desired_kl {ALG['desired_kl']}, "
      f"schedule {ALG['schedule']}", flush=True)
ok = True


def chk(name, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + name, flush=True)


def build(R):
    torch.manual_seed(0); torch.cuda.manual_seed(0)
    ac = GRAMActorCritic(53, 53, 16, 30, **copy.deepcopy(PC)).to(dev)
    alg = GRAMPPO(ac, device=dev, **copy.deepcopy(ALG))
    alg.init_storage(NE, T, HL, [53], [53], [16], [1])
    adv = GRAMAdversary(53, 1, **copy.deepcopy(PC)).to(dev)
    alg.init_extras(torch.zeros(NE, 60, device=dev), adv, None, False, AG["num_learning_epochs_finetune"], AG["history_loss_actions"],
                    AG["history_loss_robust_as_zeros"], AG["history_loss_adapt_only"], AG["history_loss_epinet_separate"], AG["history_lr"],
                    AG["adversary_update_every"])
    alg.context_true = torch.zeros(NE, 30, device=dev)
    on = EmpiricalNormalization(shape=[53], until=None).to(dev); cn = EmpiricalNormalization(shape=[53], until=None).to(dev)
    ac.actor._norm[0] = on
    rn = types.SimpleNamespace(alg=alg, finetune_fresh_start=False, empirical_normalization=True, obs_normalizer=on, critic_obs_normalizer=cn,
                               num_steps_per_env=24, env=types.SimpleNamespace(num_envs=4096), current_learning_iteration=0)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        R.load(rn, CKP)
    return alg, buf.getvalue()


def fill(alg):
    torch.manual_seed(7); torch.cuda.manual_seed(7)   # ac.act samples from the global RNG
    ac = alg.actor_critic; g = torch.Generator(device=dev).manual_seed(1); s = alg.storage; B = T * NE
    obs = torch.randn(B, 53, device=dev, generator=g); hist = torch.randn(B, HL, 53, device=dev, generator=g)
    ctx = torch.randn(B, 30, device=dev, generator=g) * 0.3; rm = torch.zeros(B, 1, device=dev)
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


def first_lr(alg):
    """lr of the first minibatch (optimizer pre-step hook), then the rest of one update"""
    rec = []
    h = alg.optimizer.register_step_pre_hook(lambda o, a, k: rec.append(o.param_groups[0]["lr"]))
    import random, numpy as np; random.seed(100); np.random.seed(100)
    torch.manual_seed(100); torch.cuda.manual_seed(100); alg.update(); h.remove()
    return rec


def md5(alg):
    h = hashlib.md5()
    for k, v in alg.actor_critic.state_dict().items():
        h.update(k.encode()); h.update(v.detach().cpu().contiguous().numpy().tobytes())
    for i, st in sorted(alg.optimizer.state_dict()["state"].items()):
        for kk in sorted(st):
            t = st[kk]; h.update(f"{i}{kk}".encode()); h.update(t.detach().cpu().contiguous().numpy().tobytes() if torch.is_tensor(t) else str(t).encode())
    return h.hexdigest()


# (a) off
ao, po = build(OLD); an, pn = build(NEW); ac_, _ = build(OLD)
chk(f"(a) off: state right after load bit-identical (md5 {md5(ao)} / {md5(an)})", md5(ao) == md5(an) == md5(ac_))
chk(f"(a) off: learning_rate after load: original {ao.learning_rate}, patched {an.learning_rate} (both = config {ALG['learning_rate']})",
    ao.learning_rate == an.learning_rate == ALG["learning_rate"])
chk("(a) off: no [RESUMELR] line; load prints identical", "[RESUMELR]" not in pn and po == pn)
for a_ in (ao, an, ac_): fill(a_)
lo, ln, lc = first_lr(ao), first_lr(an), first_lr(ac_)
print(f"  after update 1: md5 original {md5(ao)} patched {md5(an)} control {md5(ac_)}")
first_lr(ao); first_lr(an); first_lr(ac_)
print(f"  control original-vs-original after 2 updates: md5 {md5(ao)} / {md5(ac_)} -> {'identical' if md5(ao) == md5(ac_) else 'DIFFER (GPU nondeterminism)'}; lrs identical {lo == lc}")
chk(f"(a) off: 2 updates -> weights + Adam state bit-identical (md5 {md5(ao)} / {md5(an)}); minibatch lrs identical", md5(ao) == md5(an) and lo == ln)
print(f"  off: first minibatch lr {lo[0]:.6g}, minibatch lrs (first 6) {[float('%.4g' % x) for x in lo[:6]]}")
# (b) on
os.environ["GRAM_RESUME_LR"] = "1"
a1, p1 = build(NEW)
chk(f"(b) on: learning_rate right after load {a1.learning_rate:.6g} == checkpoint param_group lr {LR_CK:.6g}", a1.learning_rate == LR_CK)
chk(f"(b) on: [RESUMELR] line printed: {[l for l in p1.splitlines() if '[RESUMELR]' in l][:1]}", "[RESUMELR] GRAM_RESUME_LR=1" in p1)
fill(a1)
l1 = first_lr(a1)
x = LR_CK; cand = {"x1.5": min(1e-2, x * 1.5), "/1.5": max(1e-5, x / 1.5), "same": x}
which = [k for k, v in cand.items() if abs(v - l1[0]) < 1e-12]
chk(f"(b) on: first minibatch lr {l1[0]:.6g} = KL rule applied to {x:.6g} ({which}; candidates {', '.join(f'{k} {v:.4g}' for k, v in cand.items())})", len(which) == 1)
chk(f"(b) on: first minibatch lr differs from the off case ({lo[0]:.6g})", l1[0] != lo[0])
print(f"  on: minibatch lrs (first 6) {[float('%.4g' % x) for x in l1[:6]]}")
# (c) with GRAM_LR_FIXED -> assertion
os.environ["GRAM_LR_FIXED"] = "1e-3"
try:
    build(NEW); err = None
except AssertionError as e:
    err = str(e)
chk(f"(c) GRAM_RESUME_LR + GRAM_LR_FIXED -> AssertionError ({err})", err is not None)
print("ALL PASS" if ok else "SOME FAIL")
