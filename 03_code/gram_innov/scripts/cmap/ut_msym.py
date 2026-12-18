"""12-15 PART B (coordinator; referee T1): unit tests for R18MSYM = plain network made exactly left-right equivariant by frame averaging,
using the EXISTING default-off switches GRAM_MIRROR_AVG=1 (actor mean = 1/2 [pi(o, enc(c)) + M pi(M o, enc(M c))], gram_actor_critic.py
_ma_mean, 12-09 S7.23) and GRAM_SIGMA_TIE=1 (log std of each mirrored joint pair gets the summed gradient = one shared parameter per pair,
12-11 S7.47 E3, ReLimb). Real GRAMActorCritic with the R18PHC config (runs/.../go2w_r18phc_s1/params/agent.yaml), CPU, the real call
path of training (ac.act(obs_normalized, actor ctx, history, robust_masks = 0)).
T1 exact equivariance: mean(M o, M c) == M mean(o, c), std(M) == M std, log-prob of the mirrored triple == original; for random init and
   for R18PHC model_9999 weights; mirror maps = SymLR (training-side, normalized obs) AND, independently, the evaluation-side P8 'lr' maps
   copied from code/gram_w/source/ca_eval.py (raw obs).
T1b sigma tie: log std pairs equal at init, and still equal after 20 Adam steps on a random loss over the action log-prob.
T2 switch off: the network built without the switches, with R18PHC model_9999 loaded, gives an actor mean bit-identical (torch.equal) to
   a hand-written forward of the checkpoint tensors (Linear/ELU chain on [normalized obs | context-encoder latent]).
T3 parameter count: switches on == off == R18PHC checkpoint (state_dict numel, same keys and shapes; strict load works).
Run from code/gram_wfam: python ut_msym.py"""
import copy, glob, os, sys
import torch, yaml
sys.path.insert(0, os.getcwd())
for k in list(os.environ):
    if k.startswith("GRAM_"): os.environ.pop(k)
os.environ["GRAM_DEP_TRAIN"] = "1"
from source.algs.gram.gram_actor_critic import GRAMActorCritic
from source.algs.gram.gram_ppo import SymLR
from rsl_rl.modules import EmpiricalNormalization
dev = "cpu"
RUN = glob.glob("/data3/robotic_dog/lyy_ws/gram_innov/runs/unitree_go2w_custom/*_go2w_r18phc_s1")[0]
CK = torch.load(RUN + "/model_9999.pt", map_location=dev)
AG = yaml.safe_load(open(RUN + "/params/agent.yaml")); PC = AG["policy"]; PC.pop("class_name", None)
HL = PC["obs_history_length"]; N = 4096
ok = True


def chk(name, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + name, flush=True)


def build(on, load):
    for k in ("GRAM_MIRROR_AVG", "GRAM_SIGMA_TIE"):
        if on: os.environ[k] = "1"
        else: os.environ.pop(k, None)
    torch.manual_seed(0)
    ac = GRAMActorCritic(53, 53, 16, 30, **copy.deepcopy(PC)).to(dev)
    if load: ac.load_state_dict(CK["model_state_dict"], strict=True)
    on_ = EmpiricalNormalization(shape=[53], until=None).to(dev); on_.load_state_dict(CK["obs_norm_state_dict"]); on_.eval()
    cn = EmpiricalNormalization(shape=[53], until=None).to(dev); cn.load_state_dict(CK["critic_obs_norm_state_dict"]); cn.eval()
    if on: ac._ma_norm[0] = on_
    return ac, on_, cn


# independent evaluation-side maps (code/gram_w/source/ca_eval.py, P8 'lr'), raw obs / ctx / action
lp_, sg_, ang_, grav_, cmd_ = [1, 0, 3, 2], [-1, 1, 1, 1], [-1, 1, -1], [1, -1, 1], [1, -1, -1]
pm = [T * 4 + lp_[L] for T in range(4) for L in range(4)]; sv = [sg_[T] for T in range(4) for L in range(4)]
P8 = dict(op=torch.tensor(list(range(9)) + [9 + i for i in pm[:12]] + [21 + i for i in pm] + [37 + i for i in pm]),
          os=torch.tensor(ang_ + grav_ + cmd_ + sv[:12] + sv + sv).float(), cp=torch.tensor([0, 1] + [2 + i for i in pm[:12]] + [14 + i for i in pm]),
          cs=torch.tensor([1, 1] + sv[:12] + [1] * 16).float(), ap=torch.tensor(pm), as_=torch.tensor(sv).float())
g = torch.Generator().manual_seed(1)


def inputs(on_):
    raw = on_._mean + on_._std * torch.randn(N, 53, generator=g)                   # raw obs with the checkpoint's statistics
    ctx = torch.randn(N, 30, generator=g) * 0.3
    dead = torch.rand(N, 16, generator=g) < 0.2; ctx[:, 14:] = torch.where(dead, torch.full_like(ctx[:, 14:], -5.0), torch.zeros_like(ctx[:, 14:]))
    return raw, ctx, torch.randn(N, HL, 53, generator=g), torch.zeros(N, 1)


def mean_std(ac, on_, raw, ctx, hist, rm):
    with torch.no_grad():
        ac.act(on_(raw), ctx, hist, rm)
        return ac.action_mean.clone(), ac.action_std.clone()


for load in (False, True):
    tag = "R18PHC model_9999 weights" if load else "random init"
    ac, on_, cn = build(True, load)
    if not load:   # default init has a near-zero last layer (|mean| ~ 1e-3); widen the actor weights so the test is not trivially small
        with torch.no_grad():
            for p_ in ac.actor.parameters(): p_.normal_(0.0, 0.15, generator=g)
    with torch.no_grad():   # loaded plain weights have an unsymmetric log std; the tie keeps a symmetric start symmetric -> symmetrise once
        ac.log_std.copy_(0.5 * (ac.log_std + ac.log_std[P8["ap"]]))
    raw, ctx, hist, rm = inputs(on_)
    a, s = mean_std(ac, on_, raw, ctx, hist, rm)
    # (i) evaluation-side raw maps
    am, sm = mean_std(ac, on_, raw[:, P8["op"]] * P8["os"], ctx[:, P8["cp"]] * P8["cs"], hist, rm)
    e1 = float((am - a[:, P8["ap"]] * P8["as_"]).abs().max()); e1s = float((sm - s[:, P8["ap"]]).abs().max())
    chk(f"T1 [{tag}] P8 raw maps: max |mean(Mo, Mc) - M mean(o, c)| = {e1:.2e} (<= 1e-5; |mean| max {float(a.abs().max()):.2f}); "
        f"max |std(M) - M std| = {e1s:.1e}", e1 <= 1e-5 * max(1.0, float(a.abs().max())) and e1s == 0.0)
    # (ii) training-side SymLR maps (normalized obs)
    sl = SymLR(on_, cn, dev); on_n = on_(raw)
    with torch.no_grad():
        ac.act(on_n, ctx, hist, rm); a0 = ac.action_mean.clone(); act = ac.distribution.sample(); lp0 = ac.get_actions_log_prob(act)
        ac.act(sl.obs(on_n, "a"), sl.ctx(ctx), hist, rm); a1 = ac.action_mean.clone(); lp1 = ac.get_actions_log_prob(sl.act(act))
    e2 = float((a1 - sl.act(a0)).abs().max()); e3 = float((lp1 - lp0).abs().max())
    chk(f"T1 [{tag}] SymLR maps: max |mean(Mo, Mc) - M mean(o, c)| = {e2:.2e} (<= 1e-5); log-prob of mirrored triple - original max {e3:.2e} (<= 1e-4)",
        e2 <= 1e-5 and e3 <= 1e-4)
    if load:   # control: the plain actor (switches off, same R18PHC weights) must fail the same test
        acp, onp, _ = build(False, True)
        b, _ = mean_std(acp, onp, raw, ctx, hist, rm); bm, _ = mean_std(acp, onp, raw[:, P8["op"]] * P8["os"], ctx[:, P8["cp"]] * P8["cs"], hist, rm)
        e4 = float((bm - b[:, P8["ap"]] * P8["as_"]).abs().max())
        chk(f"T1 control: plain actor (switches off) is NOT equivariant: max error {e4:.2e} (> 1e-2)", e4 > 1e-2)
# T1b sigma tie under optimisation
ac, on_, cn = build(True, False); raw, ctx, hist, rm = inputs(on_)
e0 = float((ac.log_std - ac.log_std[P8["ap"]]).abs().max())
opt = torch.optim.Adam(ac.parameters(), lr=1e-2)
for i in range(20):
    ac.act(on_(raw[:512]), ctx[:512], hist[:512], rm[:512]); w = torch.randn(512, 16, generator=g)
    loss = (ac.get_actions_log_prob(ac.action_mean.detach() + w) * torch.randn(512, generator=g)).mean()
    opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(ac.parameters(), 1.0); opt.step()
e5 = float((ac.log_std - ac.log_std[P8["ap"]]).abs().max()); mv = float((ac.log_std.detach() - build(True, False)[0].log_std.detach()).abs().max())
chk(f"T1b sigma tie: log std pair difference at init {e0:.1e}, after 20 Adam steps {e5:.1e} (== 0; log std moved by {mv:.2e} > 0)", e0 == 0 and e5 == 0 and mv > 0)
# T2 switch off: bit-identical to a hand-written forward of the R18PHC checkpoint
ac, on_, cn = build(False, True); raw, ctx, hist, rm = inputs(on_)
a, _ = mean_std(ac, on_, raw, ctx, hist, rm)
sd = CK["model_state_dict"]; act_fn = type(ac.actor[1])
def mlp(x, pre, n):
    for i in range(n):
        x = torch.nn.functional.linear(x, sd[f"{pre}.{2 * i}.weight"], sd[f"{pre}.{2 * i}.bias"])
        if i < n - 1: x = act_fn()(x)
    return x
with torch.no_grad():
    lat = mlp(ctx, "context_encoder", 3)
    if getattr(ac, "context_encoder_clamp", False): lat = lat.clamp(-ac.context_encoder_clamp_value, ac.context_encoder_clamp_value)
    ref = mlp(torch.cat([on_(raw), lat], -1), "actor", 4).clamp(-20.0, 20.0)
chk(f"T2 switches off: actor mean bit-identical to the hand-written forward of R18PHC model_9999 (torch.equal {torch.equal(a, ref)}, "
    f"max diff {float((a - ref).abs().max()):.1e}; activation {act_fn.__name__})", torch.equal(a, ref))
# T3 parameter count
n_on = sum(v.numel() for v in build(True, True)[0].state_dict().values()); n_off = sum(v.numel() for v in build(False, True)[0].state_dict().values())
n_ck = sum(v.numel() for v in sd.values())
k_on = {k: tuple(v.shape) for k, v in build(True, False)[0].state_dict().items()}; k_ck = {k: tuple(v.shape) for k, v in sd.items()}
n_act = sum(p.numel() for p in build(True, False)[0].actor.parameters())
chk(f"T3 parameter count: on {n_on} == off {n_off} == R18PHC checkpoint {n_ck}; same keys/shapes {k_on == k_ck}; actor {n_act}", n_on == n_off == n_ck and k_on == k_ck)
print("ALL PASS" if ok else "SOME FAIL")
