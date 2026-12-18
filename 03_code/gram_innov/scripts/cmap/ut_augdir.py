"""12-14 reviewer item 3 (augmentation-only arm R18AUG): for a policy that is exactly left-right equivariant, PPO with the mirrored copy
appended (GRAM_SYM_AUG path in GRAMPPO.update, = rsl-rl-lib 5.5.1 Symmetry.augment_batch) must give the same actor gradient as without it:
the mirrored sample's log-prob equals the original's (equivariant mean, mirror-symmetric std), old log-prob / advantage are copies, so the
surrogate over the doubled minibatch has the same mean. Real GRAMActorCritic (plain net, R18PHC config and model_5000, contextual_rl,
DEP_TRAIN context layout), real GRAMPPO.update(), first minibatch, gradients read before optimizer.step with the clip disabled
(max_grad_norm 1e9, so the clip cannot rescale the two runs differently). Equivariant policy = GRAM_MIRROR_AVG=1 (exact by construction)
with log std symmetrised over mirrored action pairs. Compared: actor MLP + log std (the critic and the shared context encoder also get
value-loss gradients, and the critic is not mirror-invariant, so they are reported but not tested).
Control: the same comparison for the plain (not equivariant) actor must differ (shows the test can fail).
Run from code/gram_wfam: python ut_augdir.py"""
import copy, glob, inspect, os, sys
import torch, yaml
sys.path.insert(0, os.getcwd())
for k in list(os.environ):
    if k.startswith("GRAM_"): os.environ.pop(k)
os.environ["GRAM_DEP_TRAIN"] = "1"
from source.algs.gram.gram_actor_critic import GRAMActorCritic
from source.algs.gram.gram_adversary import GRAMAdversary
from source.algs.gram.gram_ppo import GRAMPPO, SymLR
from rsl_rl.modules import EmpiricalNormalization
from rsl_rl.algorithms import PPO as _PPO
dev = "cuda:0"
RUN = glob.glob("/data3/robotic_dog/lyy_ws/gram_innov/runs/unitree_go2w_custom/*_go2w_r18phc_s1")[0]
CK = torch.load(RUN + "/model_5000.pt", map_location=dev)
AG = yaml.safe_load(open(RUN + "/params/agent.yaml"))
PC = AG["policy"]; PC.pop("class_name", None); ALG = dict(AG["algorithm"]); ALG.pop("class_name", None)
_acc = set(inspect.signature(_PPO.__init__).parameters); ALG = {k: v for k, v in ALG.items() if k in _acc}
print(f"config {RUN}: alg_name {AG['alg_name']}, act_from_context {PC.get('act_from_context')}, use_log_std {PC.get('use_log_std')}, "
      f"normalize_advantage_per_mini_batch {ALG.get('normalize_advantage_per_mini_batch', 'n/a')}", flush=True)
NE, T, HL = 512, 24, PC["obs_history_length"]
ok = True


def chk(name, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + name, flush=True)


def build(mavg, sym):
    if mavg: os.environ["GRAM_MIRROR_AVG"] = "1"
    else: os.environ.pop("GRAM_MIRROR_AVG", None)
    torch.manual_seed(0); torch.cuda.manual_seed(0)
    ac = GRAMActorCritic(53, 53, 16, 30, **copy.deepcopy(PC)).to(dev)
    ac.load_state_dict(CK["model_state_dict"])
    on = EmpiricalNormalization(shape=[53], until=None).to(dev); on.load_state_dict(CK["obs_norm_state_dict"]); on.eval()
    cn = EmpiricalNormalization(shape=[53], until=None).to(dev); cn.load_state_dict(CK["critic_obs_norm_state_dict"]); cn.eval()
    if mavg: ac._ma_norm[0] = on
    sl = SymLR(on, cn, dev)
    with torch.no_grad():   # mirror-symmetric std: average each joint's log std with its mirror partner's
        ac.log_std.copy_(0.5 * (ac.log_std + ac.log_std[sl.ap]))
    alg = GRAMPPO(ac, device=dev, **copy.deepcopy(ALG))
    alg.max_grad_norm = 1e9
    alg.init_storage(NE, T, HL, [53], [53], [16], [1])
    adv = GRAMAdversary(53, 1, **copy.deepcopy(PC)).to(dev)
    alg.init_extras(torch.zeros(NE, 60, device=dev), adv, None, False, AG["num_learning_epochs_finetune"], AG["history_loss_actions"],
                    AG["history_loss_robust_as_zeros"], AG["history_loss_adapt_only"], AG["history_loss_epinet_separate"], AG["history_lr"],
                    AG["adversary_update_every"])
    alg.context_true = torch.zeros(NE, 30, device=dev)
    if sym: alg.sym = sl
    fill(alg, ac)
    return alg, sl


def fill(alg, ac):
    g = torch.Generator(device=dev).manual_seed(1); s = alg.storage; B = T * NE
    obs = torch.randn(B, 53, device=dev, generator=g); hist = torch.randn(B, HL, 53, device=dev, generator=g)
    ctx = torch.randn(B, 30, device=dev, generator=g) * 0.3
    ctx_c = torch.randn(B, 30, device=dev, generator=g) * 0.3
    rm = torch.zeros(B, 1, device=dev)
    with torch.no_grad():
        a = ac.act(obs, ctx, hist, rm); lp = ac.get_actions_log_prob(a); mu = ac.action_mean; sg = ac.action_std
        v = ac.evaluate(obs, ctx_c, hist, rm)
    ret = v + 0.3 * torch.randn(v.shape, device=dev, generator=g); A = ret - v; A = (A - A.mean()) / (A.std() + 1e-8)
    sh = lambda x: x.reshape(T, NE, *x.shape[1:]).clone()
    s.observations.copy_(sh(obs)); s.observations_history.copy_(sh(hist))
    if getattr(s, "privileged_observations", None) is not None: s.privileged_observations.copy_(sh(obs))
    s.actions.copy_(sh(a)); s.actions_log_prob.copy_(sh(lp.reshape(-1, 1))); s.mu.copy_(sh(mu)); s.sigma.copy_(sh(sg))
    s.values.copy_(sh(v)); s.returns.copy_(sh(ret)); s.advantages.copy_(sh(A)); s.rewards.zero_(); s.dones.zero_()
    s.context = sh(torch.cat([ctx, ctx_c], -1)); s.robust_masks.zero_()


def grads_first_mb(alg):
    ac = alg.actor_critic; out = {}
    groups = {"actor": list(ac.actor.parameters()), "logstd": [ac.log_std], "critic": list(ac.critic.parameters()),
              "context_encoder": list(ac.context_encoder.parameters())}
    def hook(o, a, k):
        if not out:
            for n, ps in groups.items():
                out[n] = torch.cat([(p.grad if p.grad is not None else torch.zeros_like(p)).flatten() for p in ps]).clone()
    h = alg.optimizer.register_step_pre_hook(hook)
    torch.manual_seed(100); torch.cuda.manual_seed(100); alg.update(); h.remove()
    return out


def cmp(a, b):
    cos = float(torch.nn.functional.cosine_similarity(a, b, dim=0)); rel = float((a - b).norm() / (a.norm() + 1e-30))
    return cos, rel


for mavg in (True, False):
    g0 = grads_first_mb(build(mavg, False)[0]); g1 = grads_first_mb(build(mavg, True)[0])
    res = {n: cmp(g0[n], g1[n]) for n in g0}
    for n, (c, r) in res.items():
        print(f"  {'equivariant (MIRROR_AVG)' if mavg else 'plain actor (control)'}: {n}: cosine {c:.8f}, |g_aug - g|/|g| {r:.3e}, |g| {float(g0[n].norm()):.4e}")
    c, r = res["actor"]
    if mavg:
        chk(f"equivariant policy: actor MLP gradient with augmentation == without (cosine {c:.8f} >= 0.99999, rel diff {r:.2e} <= 1e-4)", c >= 0.99999 and r <= 1e-4)
        # log std: the mirrored sample uses the partner joint's log std, so its gradient lands on the partner index:
        # expected g_aug = 1/2 (g + g[partner]) (the loss is a mean over the doubled minibatch)
        ap = build(True, False)[1].ap
        exp_ = 0.5 * (g0["logstd"] + g0["logstd"][ap]); cs, rs = cmp(exp_, g1["logstd"])
        print(f"  log std gradient: without aug {[round(x, 5) for x in g0['logstd'].tolist()]}\n  with aug {[round(x, 5) for x in g1['logstd'].tolist()]}")
        chk(f"equivariant policy: log std gradient with augmentation == 1/2 (g + g[mirror partner]) (rel diff {rs:.2e} <= 1e-4)", rs <= 1e-4)
    else:
        chk(f"control, plain actor: actor gradient changes with augmentation (rel diff {r:.2e} > 1e-3)", r > 1e-3)
# mirror twice = identity on this data and log-prob of mirrored pair (equivariant policy)
alg, sl = build(True, False); ac = alg.actor_critic; st = alg.storage
o = st.observations.flatten(0, 1)[:4096]; c2 = st.context.flatten(0, 1)[:4096]; c = c2[:, :30]; cc = c2[:, 30:]; a = st.actions.flatten(0, 1)[:4096]
h = st.observations_history.flatten(0, 1)[:4096]; rm = torch.zeros(4096, 1, device=dev)
e = [float((sl.obs(sl.obs(o, "a"), "a") - o).abs().max()), float((sl.obs(sl.obs(o, "c"), "c") - o).abs().max()),
     float((sl.act(sl.act(a)) - a).abs().max()), float((sl.ctx(sl.ctx(c)) - c).abs().max()), float((sl.ctx(sl.ctx(cc)) - cc).abs().max())]
chk(f"mirror twice = identity (obs actor / obs critic / actions / actor ctx / critic ctx max abs err {['%.1e' % x for x in e]})", max(e) < 1e-4)
with torch.no_grad():
    ac.act(o, c, h, rm); lp0 = ac.get_actions_log_prob(a)
    ac.act(sl.obs(o, "a"), sl.ctx(c), h, rm); lp1 = ac.get_actions_log_prob(sl.act(a))
chk(f"equivariant policy: log-prob of mirrored (obs, ctx, action) == original (max abs diff {float((lp0 - lp1).abs().max()):.2e})", float((lp0 - lp1).abs().max()) < 1e-3)
print("ALL PASS" if ok else "SOME FAIL")
