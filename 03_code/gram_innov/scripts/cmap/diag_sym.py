"""12-09 22:05 coordinator diagnostics for the augmentation failures (§7.21). Run from code/gram_wfam like source.train, with the
training CLI args + --load_run <run> --checkpoint <ckpt>. New file; no author code changed. Env: DIAG_MODE=d1|d2, DIAG_OUT=<prefix>.
 d1: is M a symmetry of the env for every tensor the augmentation touches? Healthy robots (set GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets
     GRAM_FF_SETS=""), the given policy (deterministic mean), DIAG_STEPS (500 = 10 s) steps, training command sampler. Per dimension:
     mean / std of x and of M x for actor obs, critic obs, context, actions (raw, not normalized); flags |mean(x)-mean(Mx)| > 0.1 std(x)
     or std(Mx)/std(x) outside [0.9, 1.1]. Also prints the command ranges and the event (domain randomisation) terms of the env cfg.
 d2: B's code (GRAM_SYM_AUG=1 GRAM_SYM_AUG_ISFIX=1, mid64hp env) with the loaded checkpoint: one rollout (runner.learn, 1 iteration),
     then inside the first update: z = |a - mu|/sigma per action dim on the first minibatch before any step, original half vs mirrored
     half, mirrored half split by "mirrored dead set in the trained list (GRAM_FF_SETS) or not"; and max |log ratio| per minibatch
     (original / mirrored half) for the first DIAG_NMB minibatches (minibatch 2 = after one optimiser step). Exits after the update."""
import json, os, sys
sys.path.insert(0, os.getcwd())
from source.launcher import args_cli, simulation_app  # noqa: E402
import gymnasium as gym  # noqa: E402
import isaaclab_tasks  # noqa: E402,F401
import torch  # noqa: E402
from isaaclab_tasks.utils import get_checkpoint_path, parse_env_cfg  # noqa: E402
from source.algs import GRAMOnPolicyRunner  # noqa: E402
from source.compat.runner_config import legacy_runner_cfg  # noqa: E402
from source.envs import CUSTOM_ENVS, create_custom_env  # noqa: E402
from source.envs.context_env_wrapper import ContextRslRlVecEnvWrapper  # noqa: E402
from source.utils.cli_utils import parse_agent_cfg, parse_custom_inputs_cfg  # noqa: E402
from source.algs.gram.gram_ppo import SymLR  # noqa: E402

MODE = os.environ["DIAG_MODE"]; OUT = os.environ["DIAG_OUT"]; res = {"mode": MODE}
cfg_in = parse_custom_inputs_cfg(args_cli.task, args_cli.id_context, args_cli, eval_mode=False)
create_custom_env(args_cli.task, **cfg_in.to_dict())
env_cfg = parse_env_cfg(args_cli.task, device=args_cli.device, num_envs=args_cli.num_envs, use_fabric=True)
agent_cfg = parse_agent_cfg(args_cli.task, args_cli, eval_mode=False)
torch.manual_seed(agent_cfg.seed)
env = ContextRslRlVecEnvWrapper(gym.make(args_cli.task, cfg=env_cfg), cfg_in)
logdir = os.path.join(os.path.dirname(os.path.abspath(OUT)), "_diag_runner_" + MODE)
runner = GRAMOnPolicyRunner(env, legacy_runner_cfg(agent_cfg.to_dict()), log_dir=logdir, device=agent_cfg.device)
ck = get_checkpoint_path(os.path.abspath(os.path.join("logs", agent_cfg.experiment_name)), agent_cfg.load_run, agent_cfg.load_checkpoint)
FRESH = os.environ.get("DIAG_FRESH", "0") == "1"   # d2: fresh-initialised policy (no checkpoint)
if not FRESH:
    runner.load(ck)
res["ckpt"] = "fresh init" if FRESH else ck
env.seed(agent_cfg.seed)
ac = runner.alg.actor_critic; dev = runner.device
M = SymLR(object(), object(), dev, frame="M")   # no statistics -> raw-space maps (the maps the augmentation uses)


def lst(x):
    return [round(float(v), 4) for v in x]


if MODE == "d1":
    try:
        c = env_cfg.commands.base_velocity
        res["cmd_ranges"] = {k: str(getattr(c.ranges, k, None)) for k in ("lin_vel_x", "lin_vel_y", "ang_vel_z", "heading")}
        res["cmd_heading_command"] = str(getattr(c, "heading_command", None))
    except Exception as ex:
        res["cmd_ranges"] = repr(ex)
    try:
        ev = env_cfg.events
        res["events"] = {k: str(getattr(v, "params", None))[:400] for k, v in vars(ev).items() if v is not None and hasattr(v, "params")}
    except Exception as ex:
        res["events"] = repr(ex)
    runner.eval_mode()
    obs, ext = env.get_observations()
    S = int(os.environ.get("DIAG_STEPS", "500")); acc = {}
    def put(k, x):
        x = x.float(); mx = {"obs": lambda y: M.obs(y, "a"), "critic": lambda y: M.obs(y, "c"), "ctx": M.ctx, "act": M.act}[k](x)
        a = acc.setdefault(k, [0, 0, 0, 0, 0])
        a[0] += x.shape[0]; a[1] = a[1] + x.sum(0); a[2] = a[2] + (x * x).sum(0); a[3] = a[3] + mx.sum(0); a[4] = a[4] + (mx * mx).sum(0)
    zm = torch.zeros(env.num_envs, 1, device=dev)
    with torch.inference_mode():
        for t in range(S):
            ctx = env.get_context().to(dev).float()
            on = runner.obs_normalizer(obs.to(dev))
            ac.act(on, ctx, None, zm); a = ac.action_mean
            put("obs", obs.to(dev)); put("ctx", ctx); put("act", a)
            cr = ext.get("observations", {}).get("critic") if isinstance(ext, dict) else None
            put("critic", (cr if cr is not None else obs).to(dev))
            obs, rew, dones, ext = env.step(a)
    res["critic_is_obs"] = cr is None
    flags = {}
    for k, a in acc.items():
        n = a[0]; m1 = a[1] / n; s1 = (a[2] / n - m1 ** 2).clamp(min=0).sqrt(); m2 = a[3] / n; s2 = (a[4] / n - m2 ** 2).clamp(min=0).sqrt()
        res[k] = {"mean": lst(m1), "std": lst(s1), "mean_M": lst(m2), "std_M": lst(s2)}
        f = []
        for i in range(len(m1)):
            sd = float(s1[i])
            if sd < 1e-6:
                if abs(float(m1[i] - m2[i])) > 1e-4:
                    f.append((i, "const dim, means differ", round(float(m1[i]), 4), round(float(m2[i]), 4)))
                continue
            dm = abs(float(m1[i] - m2[i])) / sd; r = float(s2[i]) / sd
            if dm > 0.1 or r < 0.9 or r > 1.1:
                f.append((i, round(dm, 3), round(r, 3), round(float(m1[i]), 4), round(float(m2[i]), 4), round(sd, 4)))
        flags[k] = f
    res["flags"] = flags
    for k in ("obs", "critic", "ctx", "act"):
        print(f"[D1] {k}: {len(flags.get(k, []))} flagged dims (dim, |dmean|/std, std ratio, mean x, mean Mx, std x): {flags.get(k)}", flush=True)
    print("[D1] command ranges", res.get("cmd_ranges"), flush=True)
elif MODE == "d3":
    # 12-09 22:30 reference for the mirror-loss rule (coordinator): the [MLOSS] metric of the plain policy on its own rollouts,
    # MSE(mean(M o, M c) - M mean(o, c)) over all samples and the 16 actions, obs normalized with the checkpoint's statistics and
    # mirrored the way SymLR does (raw space, renormalized). Actions are sampled as in training. DIAG_STEPS steps (default 240).
    runner.eval_mode()
    Mn = SymLR(runner.obs_normalizer, runner.critic_obs_normalizer, dev, frame="M")
    obs, ext = env.get_observations(); zm = torch.zeros(env.num_envs, 1, device=dev); s_ = 0.0; n_ = 0; per = []
    with torch.inference_mode():
        for t in range(int(os.environ.get("DIAG_STEPS", "240"))):
            ctx = env.get_context().to(dev).float(); on = runner.obs_normalizer(obs.to(dev))
            a = ac.act(on, ctx, None, zm); mu = ac.action_mean.clone()
            ac.act(Mn.obs(on, "a"), Mn.ctx(ctx), None, zm); v = (ac.action_mean - Mn.act(mu)).pow(2).mean()
            s_ += float(v); n_ += 1; per.append(round(float(v), 5))
            obs, rew, dones, ext = env.step(a)
    res["mirror_metric_mean"] = s_ / n_; res["per_step_first20"] = per[:20]; res["steps"] = n_
    print(f"[D3] mirror metric (MLOSS definition) mean over {n_} steps x {env.num_envs} robots: {s_ / n_:.5f}", flush=True)
else:
    A = SymLR; st = {"first": True, "mb": 0, "lr": [], "lpm": None, "upd": 0, "kl": [], "chk_l": [], "kl2": []}
    sets = [s for s in os.environ.get("GRAM_FF_SETS", "").split(";")]
    tr = torch.zeros((len(set(sets)), 16), dtype=torch.bool, device=dev)
    for i, s in enumerate(sorted(set(sets))):
        for x in (s.split("+") if s else []):
            tr[i, int(x)] = True
    om = A.old_logp_mirror
    def old_logp_mirror(self_, *a, **k):
        st["in_old"] = True
        ac_, osd_, obs_m, ctx_m, hist_, masks_, act_m = a
        sd0 = {kk: v.detach().clone() for kk, v in ac_.state_dict().items()}
        r = om(self_, *a, **k)
        st["old_m"] = (ac_.action_mean.detach().clone(), ac_.action_std.detach().clone(), self_)   # snapshot policy at M o
        dsd = max(float((v - sd0[kk]).abs().max()) if v.dtype.is_floating_point else 0.0 for kk, v in ac_.state_dict().items())
        # check: old parameters on the ORIGINAL half (mirror back) must reproduce the rollout log-prob
        lpo = om(self_, ac_, osd_, self_.obs(obs_m, "a"), self_.ctx(ctx_m), hist_, masks_, self_.act(act_m)).detach().reshape(-1)
        st["in_old"] = False; st["lpm"] = r.detach().reshape(-1); st["chk"] = (dsd, lpo)
        if st["mb"] == 0:   # input magnitudes: normalised obs of the original half vs its mirror (same stats)
            oo = self_.obs(obs_m, "a"); n_ = self_.norms["a"]
            st.setdefault("inp", []).append([st["upd"], round(float(oo.abs().max()), 2), round(float(obs_m.abs().max()), 2),
                [round(float(v), 1) for v in obs_m.abs().max(0).values], [round(float(v), 1) for v in oo.abs().max(0).values],
                [round(float(v), 4) for v in n_._std.reshape(-1)], [round(float(v), 3) for v in n_._mean.reshape(-1)]])
        return r
    A.old_logp_mirror = old_logp_mirror
    oact = ac.act
    def act(o, c, h, m, **k):
        if not st.get("in_old"):
            st["ctx"] = c.detach()
        return oact(o, c, h, m, **k)
    ac.act = act
    oglp = ac.get_actions_log_prob
    def glp(actions):
        r = oglp(actions)
        if st.get("in_old") or not st.get("in_upd"):
            return r
        mu, sd = ac.action_mean.detach(), ac.action_std.detach(); B = actions.shape[0] // 2
        if st["first"]:
            st["first"] = False
            z = ((actions - mu) / sd).abs(); ctx = st["ctx"]
            dead = ctx[:, -16:] < -1.5
            intr = (dead[:, None, :] == tr[None]).all(-1).any(-1)
            def q(v):
                v = v.reshape(-1).float()
                return {"n": int(v.numel()), "median": round(float(v.median()), 3), "p95": round(float(v.quantile(0.95) if v.numel() < 16e6 else v[:16000000].quantile(0.95)), 3),
                        "p99": round(float(v[:16000000].quantile(0.99)), 3), "max": round(float(v.max()), 3)} if v.numel() else {"n": 0}
            res["z_real"] = q(z[:B]); res["z_mirror_trained"] = q(z[B:][intr[B:]]); res["z_mirror_untrained"] = q(z[B:][~intr[B:]])
            res["frac_mirror_untrained"] = round(float((~intr[B:]).float().mean()), 4); res["frac_real_untrained"] = round(float((~intr[:B]).float().mean()), 4)
            res["sigma"] = lst(sd[0])
        lp = r.detach().reshape(-1); old = st["old"]
        if st["lpm"] is None:   # ISFIX off (A): the mirrored half reuses the original old log-prob
            st["lpm"] = old[B:] if old.numel() == 2 * B else old
        lr_o = (lp[:B] - old[:B]).abs().max(); lr_m = (lp[B:] - st["lpm"]).abs().max() if st["lpm"] is not None else torch.tensor(float("nan"))
        ro, rm = (lp[:B] - old[:B]).exp(), (lp[B:] - st["lpm"]).exp()
        st["lr"].append([st["upd"], st["mb"], round(float(lr_o), 4), round(float(lr_m), 4), round(float((ro - 1).abs().mean()), 4), round(float((rm - 1).abs().mean()), 4),
                         round(float(((rm - 1).abs() > 0.2).float().mean()), 4)])
        omu, osd = st["omu"], st["osd"]
        pf = torch.cat([q.detach().reshape(-1) for q in ac.parameters()])
        dp = float((pf - st["pf"]).abs().max()) if st.get("pf") is not None and st["mb"] > 0 else 0.0
        st["pf"] = pf
        if "chk" in st:
            dsd, lpo = st.pop("chk")
            st["lr"][-1] += [] 
            st["chk_l"].append([st["upd"], st["mb"], float(runner.alg.learning_rate), round(dp, 6), round(dsd, 8),
                                round(float((lpo - old[:B]).abs().max()), 5), round(float((lpo - old[:B]).abs().mean()), 6)])
        KL = lambda m1, s1, m0, s0: (torch.log(s1 / s0 + 1e-5) + (s0.pow(2) + (m0 - m1).pow(2)) / (2 * s1.pow(2)) - 0.5).sum(-1).mean()
        kl = KL(mu[:B], sd[:B], omu, osd)   # what gram_ppo's adaptive schedule computes (original half vs stored rollout mean/std)
        if "old_m" in st:
            mo, so, S_ = st.pop("old_m")
            st["kl2"].append([st["upd"], st["mb"], float(runner.alg.learning_rate), round(float(kl), 5),
                              round(float(KL(mu[B:], sd[B:], S_.act(omu), osd[:, S_.ap])), 5),   # mirrored half vs stored mirrored copy M mu_old(o)
                              round(float(KL(mu[B:], sd[B:], mo, so)), 5),                       # mirrored half vs snapshot at M o
                              round(float(KL(mo, so, S_.act(omu), osd[:, S_.ap])), 5)])          # equivariance gap of the old policy
        st["kl"].append([st["upd"], st["mb"], float(runner.alg.learning_rate), round(float(kl), 5),
                         round(float((lp[:B] - old[:B]).exp().sub(1).abs().mean()), 4), round(float(sd[0].mean()), 4),
                         round(float(mu[:B].abs().mean()), 3), round(float(mu[:B].abs().max()), 2), round(float(mu[B:].abs().max()), 2),
                         round(float(torch.cat([q.detach().reshape(-1) for q in ac.parameters()]).norm()), 2),
                         {nm: round(float(q.detach().norm()), 2) for nm, q in ac.named_parameters() if q.dim() == 2 and ("actor" in nm or "context" in nm)}])
        st["lpm"] = None
        st["mb"] += 1
        return r
    ac.get_actions_log_prob = glp
    oev = ac.evaluate
    def evaluate(*a, **k):
        v = oev(*a, **k)
        if st.get("in_upd") and not st.get("in_old") and st["lr"] and len(st["lr"][-1]) == 7:
            vv = v.detach().reshape(-1); B = vv.shape[0] // 2; rt = st["ret"]
            st["lr"][-1] += [round(float((vv[:B] - rt).pow(2).mean()), 4), round(float((vv[B:] - rt).pow(2).mean()), 4)]
        return v
    ac.evaluate = evaluate
    og = runner.alg.storage.mini_batch_generator
    def gen(*a, **k):
        for b in og(*a, **k):
            st["old"] = b[9].detach().reshape(-1)   # old_actions_log_prob_batch (10th item of the batch tuple, gram_ppo.update)
            st["ret"] = b[8].detach().reshape(-1)   # returns_batch
            st["omu"], st["osd"] = b[10].detach(), b[11].detach()   # old_mu_batch, old_sigma_batch (fixed index)
            yield b
    runner.alg.storage.mini_batch_generator = gen
    ou = runner.alg.update
    def upd(*a, **k):
        st["in_upd"] = True; st["mb"] = 0
        r = ou(*a, **k)
        st["in_upd"] = False; st["upd"] += 1
        if st["upd"] < int(os.environ.get("DIAG_NUPD", "1")):
            print(f"[D2] update {st['upd']} done; surrogate {r[1] if isinstance(r, tuple) else ''}", flush=True)
            return r
        res["check (upd, mb, lr, max|param change since previous minibatch|, max|state change by old_logp_mirror|, max / mean |old-param logp on original half - rollout logp|)"] = st["chk_l"]
        res["inputs (upd, max|obs| orig, max|obs| mirror, per-dim max mirror, per-dim max orig, norm std, norm mean)"] = st.get("inp")
        res["kl2 (upd, mb, lr, KL orig vs stored [= schedule], KL mirror vs stored mirrored copy, KL mirror vs snapshot at Mo, KL snapshot-at-Mo vs mirrored copy)"] = st["kl2"]
        res["kl_per_minibatch (upd, mb, lr used this step, KL orig half before step, mean|ratio-1| orig, mean std)"] = st["kl"]
        res["per_minibatch (upd, mb, max|lr| orig, max|lr| mirror, mean|ratio-1| orig, mean|ratio-1| mirror, frac mirror |ratio-1|>0.2, vloss orig, vloss mirror)"] = st["lr"]
        json.dump(res, open(OUT + ".json", "w"), indent=1)
        print("[D2]", json.dumps({k: v for k, v in res.items() if k != "sigma"}), flush=True)
        os._exit(0)
    runner.alg.update = upd
    runner.learn(num_learning_iterations=int(os.environ.get("DIAG_NUPD", "1")), init_at_random_ep_len=True)
json.dump(res, open(OUT + ".json", "w"), indent=1)
print("[DIAG] done", OUT, flush=True)
os._exit(0)
