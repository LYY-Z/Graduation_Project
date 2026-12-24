"""A1 unit tests U2-U5, U7, U9 (CPU). cwd = gram_wfam_c (or gram_w_c, same AC code). Prints PASS/FAIL per check; exit 1 on any failure."""
import os
import sys
import tempfile

import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ut_common import N, NA, NC, NO, build, inputs  # noqa: E402

FAIL = []


def chk(name, ok, info=""):
    print(("PASS " if ok else "FAIL ") + name + (("  | " + str(info)) if info != "" else ""), flush=True)
    if not ok:
        FAIL.append(name)


def mean_of(ac, obs, ctx, hist, rm, from_context=True):
    ac.act_from_context = from_context
    with torch.no_grad():
        ac.act(obs, ctx, hist, rm)
    ac.act_from_context = True
    return ac.action_mean.clone()


def mirror(ac, nrm, obs, ctx):
    sd = nrm._std + nrm.eps
    om = ((obs * sd + nrm._mean)[:, ac.ma_op] * ac.ma_os - nrm._mean) / sd
    return om, ctx[:, ac.ma_cp] * ac.ma_cs


obs, ctx, hist, rm, act, adv, ret = inputs()

# ---------------- U2 shapes ----------------
msym, _ = build("msym"); a1, nrm = build("a1"); a1i, _ = build("a1_in"); lsc, _ = build("lsc"); plain, _ = build("plain")
na = lambda m: sum(p.numel() for p in m.actor.parameters())
chk("U2 actor first layer in_features = 53 + 30 = 83 (A1)", a1.actor[0].in_features == 83, a1.actor[0].in_features)
chk("U2 actor first layer in_features = 53 + 8 = 61 (plain, mirror avg)", plain.actor[0].in_features == 61 and msym.actor[0].in_features == 61)
chk("U2 actor parameters A1 = 209,296", na(a1) == 209296, na(a1))
chk("U2 actor parameters plain/MSYM = 198,032, LSC = 208,260", na(plain) == na(msym) == 198032 and na(lsc) == 208260, (na(plain), na(msym), na(lsc)))
print("INFO actor parameter difference A1 vs LSC:", na(a1) - na(lsc), f"({(na(a1) - na(lsc)) / na(lsc) * 100:.2f} %); plain vs LSC {(na(lsc) - na(plain)) / na(lsc) * 100:.2f} %")
tot = lambda m: sum(p.numel() for p in m.parameters())
print("INFO whole-model parameters (incl. encoders, critic, log_std, history epinet): plain", tot(plain), "MSYM", tot(msym), "A1", tot(a1), "LSC", tot(lsc))
sa, sm = a1.state_dict(), msym.state_dict()
dk = sorted(k for k in set(sa) | set(sm) if k not in sa or k not in sm or sa[k].shape != sm[k].shape)
chk("U2 state_dict keys of A1 differ from MSYM only in actor.0.weight and log_std shape (robust actor / robust_log_std unchanged)", dk == ["actor.0.weight", "log_std"], dk)
chk("U2 A1 context_encoder / critic / history_encoder keep their shapes (encoder still exists, feeds the critic)", all(sa[k].shape == sm[k].shape for k in sa if k.startswith(("context_encoder", "critic", "history"))))
with tempfile.TemporaryDirectory() as td:
    pth = os.path.join(td, "m.pt")
    torch.save({"model_state_dict": a1.state_dict()}, pth)
    b, _ = build("a1", seed=999)
    chk("U2 fresh A1 model (other seed) differs before loading", not torch.equal(mean_of(b, obs, ctx, hist, rm), mean_of(a1, obs, ctx, hist, rm)))
    r = b.load_state_dict(torch.load(pth)["model_state_dict"], strict=True)
    chk("U2 strict load of the saved A1 state_dict; actions identical (bitwise) after reload", torch.equal(mean_of(b, obs, ctx, hist, rm), mean_of(a1, obs, ctx, hist, rm)), r)
    torch.save({"model_state_dict": msym.state_dict()}, pth)
    try:
        b.load_state_dict(torch.load(pth)["model_state_dict"], strict=True); ok = False
    except RuntimeError:
        ok = True
    chk("U2 an MSYM checkpoint is rejected by an A1 model (and vice versa): no silent mix-up", ok)

# ---------------- same 30 numbers as LSC ----------------
cap = {}
a1.actor.register_forward_pre_hook(lambda m, i: cap.setdefault("a1", []).append(i[0].clone()))
lsc.actor.net.register_forward_pre_hook(lambda m, i: cap.setdefault("lsc", []).append(i[0].clone()))
with torch.no_grad():
    a1.act(obs, ctx, hist, rm); lsc.act(obs, ctx, hist, rm)
x_a1, x_ls = cap["a1"][0], cap["lsc"][0]
chk("INPUT A1 actor reads cat[normalised obs, ctx] with the 30 context columns bitwise equal to the raw ctx", torch.equal(x_a1[:, NO:], ctx) and torch.equal(x_a1[:, :NO], obs))
chk("INPUT the 30 columns A1 reads == the 30 columns the shared-leg (LSC) actor reads in its own-leg frame (frame FL, bitwise)", torch.equal(x_a1[:, NO:], x_ls[0, :, NO:NO + NC]), tuple(x_ls.shape))
chk("INPUT the mirrored branch of A1 reads the left-right mirrored raw ctx (== LSC frame FR columns, bitwise)", torch.equal(cap["a1"][1][:, NO:], x_ls[1, :, NO:NO + NC]))

# ---------------- U3 left-right equivariance ----------------
for net in ("a1", "a1_in", "msym"):
    ac, nrm = build(net)
    # independent check of the maps: involutions
    chk(f"U3[{net}] maps are involutions (obs, ctx, action)", bool((ac.ma_op[ac.ma_op] == torch.arange(NO)).all() and (ac.ma_cp[ac.ma_cp] == torch.arange(NC)).all() and (ac.ma_ap[ac.ma_ap] == torch.arange(NA)).all()
                                                                    and (ac.ma_os[ac.ma_op] * ac.ma_os == 1).all() and (ac.ma_cs[ac.ma_cp] * ac.ma_cs == 1).all() and (ac.ma_as[ac.ma_ap] * ac.ma_as == 1).all()))
    # flag swap checked by hand: flags are ctx[:, 14 + T*4 + L], legs FL, FR, RL, RR; mirror swaps L 0<->1, 2<->3, sign +1
    lp = [1, 0, 3, 2]
    exp_c = ctx.clone()
    for T in range(4):
        for L in range(4):
            exp_c[:, 14 + T * 4 + L] = ctx[:, 14 + T * 4 + lp[L]]
    exp_c[:, 2:14] = ctx[:, 2:14][:, [T * 4 + lp[L] for T in range(3) for L in range(4)]] * torch.tensor([-1.0] * 4 + [1.0] * 8)
    om, cm = mirror(ac, nrm, obs, ctx)
    chk(f"U3[{net}] ctx mirror: motor flags swapped FL<->FR, RL<->RR (sign +1), 12 offsets mirrored with hip sign -1", torch.equal(cm[:, 14:], exp_c[:, 14:]) and torch.equal(cm[:, :2], ctx[:, :2]) and torch.allclose(cm[:, 2:14], exp_c[:, 2:14]))
    mu = mean_of(ac, obs, ctx, hist, rm)
    mu_m = mean_of(ac, om, cm, hist, rm)
    err = (mu_m - mu[:, ac.ma_ap] * ac.ma_as).abs().max().item()
    chk(f"U3[{net}] equivariance |mean(M o, M c) - M mean(o, c)| < 1e-5", err < 1e-5, f"{err:.2e}")
    if net == "a1":
        sd = ac.action_std
        chk("U3[a1] std equivariant: std[M action index] == std", torch.equal(sd[:, ac.ma_ap], sd))
    # with random dead flags only on one side: output must differ from healthy-all and be equivariant
    c2 = ctx.clone(); c2[:, 14:] = 1.0; c2[:, 14 + 0] = -2.0   # FL hip dead
    om2, cm2 = mirror(ac, nrm, obs, c2)
    err2 = (mean_of(ac, om2, cm2, hist, rm) - mean_of(ac, obs, c2, hist, rm)[:, ac.ma_ap] * ac.ma_as).abs().max().item()
    chk(f"U3[{net}] equivariance with a single FL fault flag", err2 < 1e-5, f"{err2:.2e}")

# ---------------- U4 encoder not read ----------------
for net in ("a1", "a1_in"):
    ac, _ = build(net)
    m0 = mean_of(ac, obs, ctx, hist, rm)
    with torch.no_grad():
        for p in ac.context_encoder.parameters():
            p.copy_(torch.randn_like(p) * 3)
    m1 = mean_of(ac, obs, ctx, hist, rm)
    chk(f"U4[{net}] re-randomising the context-encoder weights leaves the action mean bitwise unchanged", torch.equal(m0, m1))
    with torch.no_grad():
        for p in ac.context_encoder.parameters():
            p.zero_()
    chk(f"U4[{net}] zeroing the context encoder leaves the action mean bitwise unchanged", torch.equal(m0, mean_of(ac, obs, ctx, hist, rm)))
    chk(f"U4[{net}] history-latent path (act_from_context=False, used by validation) gives the same action (actor reads ctx, not latent)", torch.equal(m0, mean_of(ac, obs, ctx, hist, rm, from_context=False)))
    c_h = ctx.clone(); c_h[:, 14:] = 1.0
    c_d = c_h.clone(); c_d[:, 14 + 5] = -2.0
    chk(f"U4[{net}] flipping one motor flag from healthy to dead changes the action", not torch.equal(mean_of(ac, obs, c_h, hist, rm), mean_of(ac, obs, c_d, hist, rm)))
ac, _ = build("mavg")
m0 = mean_of(ac, obs, ctx, hist, rm)
with torch.no_grad():
    for p in ac.context_encoder.parameters():
        p.copy_(torch.randn_like(p) * 3)
chk("U4[control: MSYM without the switch] changing the encoder DOES change the action", not torch.equal(m0, mean_of(ac, obs, ctx, hist, rm)))

# ---------------- robust branch ----------------
rm1 = torch.ones(N, 1)
rmh = (torch.rand(N, 1) < 0.5).float()
for label, kw in (("real config robust_as_zeros=False (separate robust actor, obs only)", {}), ("variant robust_as_zeros=True (robust = same module, 30 zeros)", {"robust_as_zeros": True})):
    ac, _ = build("a1", kw=kw)
    with torch.no_grad():
        ac.act(obs, ctx, hist, rm1)
        r_mean = ac.action_mean.clone(); r_std = ac.action_std.clone()
        ref = ac.robust_actor(obs) if not kw else ac.actor(torch.cat([obs, torch.zeros(N, NC)], -1))
        ac.act(obs, ctx, hist, rmh)
        mixed = ac.action_mean.clone(); mstd = ac.action_std.clone()
        a_m = mean_of(ac, obs, ctx, hist, rm)
    chk(f"ROBUST[{label}] mask=1 gives the robust actor output", torch.equal(r_mean, ref.clamp(-20, 20)))
    chk(f"ROBUST[{label}] mixed masks: mask-1 rows = robust output, mask-0 rows = adapt output (reads ctx); std shape (N,16)",
        torch.equal(mixed[rmh[:, 0] == 1], r_mean[rmh[:, 0] == 1]) and torch.equal(mixed[rmh[:, 0] == 0], a_m[rmh[:, 0] == 0]) and mstd.shape == (N, NA) and r_std.shape == (N, NA))
    print("INFO robust_log_std shape", tuple(ac.robust_log_std.shape), "log_std shape", tuple(ac.log_std.shape))

# ---------------- U5 evaluation-path emulation (ca_eval lines ~1139-1146) ----------------
for net in ("a1",):
    ac, _ = build(net)
    with torch.no_grad():
        direct = ac.act_inference_from_mask(obs, ctx, hist, rm, deterministic=True).clone()
        ac._ma_ctx = ctx.float(); ac._ma_fromctx = True
        z = ac.encode_context(ctx)
        ac.update_distribution(obs, z, rm); via_eval = ac.action_mean.clone()
        ac.update_distribution(obs, torch.zeros_like(z), rm); via_eval_z0 = ac.action_mean.clone()
        ctx_hat = ctx.clone(); ctx_hat[:, 14 + 3] = -2.0   # deployable estimate differs from the truth
        ac._ma_ctx = ctx_hat.float(); ac.update_distribution(obs, z, rm); dep = ac.action_mean.clone()
        direct_hat = ac.act_inference_from_mask(obs, ctx_hat, hist, rm, deterministic=True).clone()
    chk("U5 ca_eval-style path (set _ma_ctx = ctx, update_distribution) == act_inference_from_mask, bitwise", torch.equal(direct, via_eval))
    chk("U5 the latent z passed by ca_eval is ignored (z=0 gives the same action)", torch.equal(via_eval, via_eval_z0))
    chk("U5 W_P0_MAVG_DEP-style: _ma_ctx = deployable ctx_hat -> actor reads ctx_hat (== act_inference_from_mask(ctx_hat)); differs from truth", torch.equal(dep, direct_hat) and not torch.equal(dep, direct))
    ac._ma_ctx = None
    try:
        ac.update_distribution(obs, z, rm); ok = False
    except RuntimeError:
        ok = True
    chk("U5 no raw context -> RuntimeError (no silent fallback to the plain mean)", ok)
    ac._ma_ctx = ctx[:5]
    try:
        ac.update_distribution(obs, z, rm); ok = False
    except RuntimeError:
        ok = True
    chk("U5 wrong batch size of the raw context -> RuntimeError", ok)

# ---------------- U7 noise ----------------
ac, _ = build("a1")
lsc_, _ = build("lsc")
n_noise = sum(p.numel() for n_, p in ac.named_parameters() if n_ == "log_std")
print("INFO other noise tensor: robust_log_std", tuple(ac.robust_log_std.shape), "(only used where robust_mask = 1; unchanged and identical in MSYM / LSC)", "; LSC robust_log_std", tuple(lsc_.robust_log_std.shape))
chk("U7 number of learnable noise parameters = 4 (A1)", n_noise == 4 and ac.log_std.shape == (4,), n_noise)
chk("U7 initial log_std equals LSC's initial log_std (bitwise) = log(init_noise_std)", torch.equal(ac.log_std, lsc_.log_std), ac.log_std.tolist())
chk("U7 type map equals LSC's type_idx element by element", torch.equal(ac.sigma_type_idx, lsc_.actor.type_idx), ac.sigma_type_idx.tolist())
with torch.no_grad():
    ac.log_std.copy_(torch.tensor([-0.5, -0.2, 0.1, 0.4]))
    ac.act(obs, ctx, hist, rm)
sd = ac.action_std
exp = torch.exp(torch.tensor([-0.5, -0.2, 0.1, 0.4])).repeat_interleave(4)
chk("U7 16-dim std = exp(log_std) per joint type, same for the 4 legs (index T*4+L)", torch.allclose(sd, exp.expand_as(sd), atol=0, rtol=1e-7) and sd.shape == (N, NA))
chk("U7 get_std() has shape (4,); entropy has shape (N,) and equals 4 * sum over types of the per-dim entropy", ac.get_std().shape == (4,) and ac.entropy.shape == (N,)
    and torch.allclose(ac.entropy, (0.5 + 0.5 * torch.log(torch.tensor(2 * torch.pi)) + torch.tensor([-0.5, -0.2, 0.1, 0.4])).sum() * 4 * torch.ones(N), atol=1e-4))
with torch.no_grad():
    ac.log_std.copy_(torch.tensor([-10.0, 0.0, 5.0, 0.0]))
ac.enforce_minimum_std()
chk("U7 enforce_minimum_std keeps shape (4,) and clamps to [log 1e-2, log 10]", ac.log_std.shape == (4,) and abs(ac.log_std[0].item() - torch.log(torch.tensor(1e-2)).item()) < 1e-6 and abs(ac.log_std[2].item() - torch.log(torch.tensor(10.0)).item()) < 1e-6)
ac.log_std.grad = None
ac.act(obs, ctx, hist, rm)
(-ac.get_actions_log_prob(act).mean()).backward()
chk("U7 gradient of the log-prob reaches all 4 log_std entries", ac.log_std.grad is not None and ac.log_std.grad.shape == (4,) and bool((ac.log_std.grad != 0).all()))
for combo in ({"GRAM_SIGMA_TIE": "1"},):
    try:
        build("a1", extra=combo); ok = False
    except AssertionError:
        ok = True
    chk("U7 GRAM_SIGMA_TYPE together with GRAM_SIGMA_TIE is rejected (assertion)", ok)
for net, env in (("plain", {"GRAM_ACT_RAW30": "1"}), ("lsc", {"GRAM_ACT_RAW30": "1"}), ("lsc", {"GRAM_SIGMA_TYPE": "1"})):
    try:
        build(net, extra=env); ok = False
    except AssertionError:
        ok = True
    chk(f"U7 invalid combination {net}+{env} is rejected", ok)
chk("U7 SIGMA_TYPE alone (no RAW30): 4 params, MSYM-style actor 61 inputs", build("a1_sig")[0].log_std.shape == (4,) and build("a1_sig")[0].actor[0].in_features == 61)
# equivariance with std at the same time: log-prob invariance under the mirror (mean, std, action all mirrored)
ac, nrm = build("a1")
with torch.no_grad():
    ac.log_std.copy_(torch.tensor([-0.5, -0.2, 0.1, 0.4]))
om, cm = mirror(ac, nrm, obs, ctx)
with torch.no_grad():
    ac.act(obs, ctx, hist, rm); lp0 = ac.get_actions_log_prob(act).clone()
    ac.act(om, cm, hist, rm); lp1 = ac.get_actions_log_prob(act[:, ac.ma_ap] * ac.ma_as).clone()
err = (lp0 - lp1).abs().max().item()
chk("U7 A1 (both switches): log-prob of an action under (o, c) == log-prob of its mirror under (M o, M c), < 1e-4 (sum over 16 dims)", err < 1e-4, f"{err:.2e}")

# ---------------- U9 encoder gradient only from the value loss ----------------
def enc_grad(ac, which):
    for p in ac.parameters():
        p.grad = None
    ac.act(obs, ctx, hist, rm)
    pol = -(ac.get_actions_log_prob(act) * adv).mean() - 0.01 * ac.entropy.mean()
    val = 0.5 * (ac.evaluate(obs, ctx, hist, rm) - ret).pow(2).mean()
    (pol if which == "policy" else val).backward()
    return [p.grad for p in ac.context_encoder.parameters()]

for net, expect_zero in (("a1", True), ("lsc", True), ("mavg", False)):
    ac, _ = build(net)
    g = enc_grad(ac, "policy")
    allzero = all(x is None or bool((x == 0).all()) for x in g)
    chk(f"U9[{net}] policy loss -> encoder gradient {'is zero/None' if expect_zero else 'is non-zero (control)'}", allzero == expect_zero)
    if net == "a1":
        ac, _ = build(net)
        g = enc_grad(ac, "value")
        chk("U9[a1] value loss -> encoder gradient is non-zero (encoder still trained through the critic)", all(x is not None for x in g) and any(bool((x != 0).any()) for x in g))

print("\nRESULT:", "ALL PASS" if not FAIL else f"{len(FAIL)} FAIL: {FAIL}")
sys.exit(1 if FAIL else 0)
