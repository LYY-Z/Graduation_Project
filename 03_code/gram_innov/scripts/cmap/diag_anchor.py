"""12-10 02:00 coordinator diagnostic: why is the first-minibatch anchor loss 5.24 when the student and the anchor are the same
checkpoint? Run like source.train from code/gram_wfam, with the fine-tune env (GRAM_TEACH=<bFL teachers dir>, GRAM_TEACH_ANCHOR=
pphpshare model_9999, GRAM_LEGSHARE=1 ...) and --load_run <pphpshare> --checkpoint model_9999.pt. New file; no author code changed.
One rollout (runner.learn, 1 iteration); inside the first update, at the first minibatch, BEFORE any optimiser step (TeachLoss.loss is
wrapped; the process exits from inside it), dumps:
 (a) |d|^2 (sum over 16 dims), d = student mean - anchor mean (teacher path), by sample type from the context health vector
     (no dead motor = healthy episode or pre-onset; k dead; guided sets) and by robust_mask;
 (b) mean d^2 per action dim;
 (c) inputs: max |obs_student - obs_anchor| in normalised units (student = stored obs, anchor = un/renormalised), ctx / hist / rmask
     identical by construction (same tensors) - checked; module attribute differences between the student's actor_critic and the
     freshly built anchor module (flags that change the forward path);
 (d) stored rollout mu (old_mu) vs the student's recomputed mean on the same minibatch;
 (e) obs normaliser of the student at update time vs the checkpoint (count, max |mean| / |var| drift);
 (f) "native" path: deepcopy of the student's own actor_critic with the anchor (and bFL) weights + their own normaliser, fed the same
     samples -> compared with the teacher-path output and with the student.
Output: DIAG_OUT.json + log."""
import copy, json, os, sys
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
from source.algs.gram import gram_ppo  # noqa: E402

OUT = os.environ["DIAG_OUT"]; res = {}
cfg_in = parse_custom_inputs_cfg(args_cli.task, args_cli.id_context, args_cli, eval_mode=False)
create_custom_env(args_cli.task, **cfg_in.to_dict())
env_cfg = parse_env_cfg(args_cli.task, device=args_cli.device, num_envs=args_cli.num_envs, use_fabric=True)
agent_cfg = parse_agent_cfg(args_cli.task, args_cli, eval_mode=False)
torch.manual_seed(agent_cfg.seed)
env = ContextRslRlVecEnvWrapper(gym.make(args_cli.task, cfg=env_cfg), cfg_in)
logdir = os.path.join(os.path.dirname(os.path.abspath(OUT)), "_diag_runner_anchor")
runner = GRAMOnPolicyRunner(env, legacy_runner_cfg(agent_cfg.to_dict()), log_dir=logdir, device=agent_cfg.device)
ck = get_checkpoint_path(os.path.abspath(os.path.join("logs", agent_cfg.experiment_name)), agent_cfg.load_run, agent_cfg.load_checkpoint)
runner.load(ck); res["ckpt"] = ck
env.seed(agent_cfg.seed)
alg = runner.alg; S = alg.actor_critic; TL = alg.teach; dev = runner.device
sdck = torch.load(ck, map_location=dev)
n0 = {k: v.clone() for k, v in runner.obs_normalizer.state_dict().items()}


def f(x):
    return round(float(x), 6)


# remember the last minibatch tuple the storage yields
_gen = alg.storage.mini_batch_generator
LAST = {}
def gen(*a, **k):
    for b in _gen(*a, **k):
        LAST["b"] = b; yield b
alg.storage.mini_batch_generator = gen


def diag(mu, obs_n, ctx, hist, rmask):
    b = LAST["b"]; old_mu = b[10]
    with torch.no_grad():
        mu = mu.detach()
        # (e) normaliser drift
        sn = runner.obs_normalizer; ckn = sdck["obs_norm_state_dict"]
        try:
            res["e_norm_keys"] = list(ckn.keys())
            g = lambda d_, k_: d_[k_] if k_ in d_ else None
            cm, cv, cc = g(ckn, "_mean"), g(ckn, "_var"), g(ckn, "count")
            res["e_norm"] = {"count_ck": f(cc) if cc is not None else None, "count_now": f(getattr(sn, "count", float("nan"))),
                             "max_abs_mean_drift": f((sn._mean - cm).abs().max()) if cm is not None else None,
                             "max_rel_var_drift": f(((sn._var - cv).abs() / cv.clamp(min=1e-8)).max()) if cv is not None else None,
                             "max_abs_std_drift_rel": f(((sn._std - ckn["_std"]).abs() / ckn["_std"].clamp(min=1e-8)).max()) if "_std" in ckn else None,
                             "training_mode": bool(sn.training)}
        except Exception as ex:
            res["e_norm"] = repr(ex)
        # (d) stored mu vs recomputed
        res["d_stored_vs_student"] = {"mean_sq_sum": f((old_mu - mu).pow(2).sum(-1).mean()), "max_abs": f((old_mu - mu).abs().max())}
        # teacher path (as TeachLoss does) for the anchor, on ALL samples
        raw = TL._raw(obs_n, TL.snorm); a_in = TL._nrm(raw, TL.atn)
        res["c_obs_in_max_abs_diff_norm_units"] = f((a_in - obs_n).abs().max())
        res["c_obs_in_mean_abs_diff_norm_units"] = f((a_in - obs_n).abs().mean())
        TL.anchor.act(a_in, ctx, hist, rmask); am = TL.anchor.action_mean.clone()
        d = mu - am; q = d.pow(2).sum(-1)
        res["d_stored_vs_anchorpath"] = f((old_mu - am).pow(2).sum(-1).mean())
        # (a) by type
        dead = ctx[:, -16:] < -1.5; k = dead.sum(-1); sel, _ = TL.targets(obs_n, ctx, hist, rmask)
        rm = rmask.reshape(-1) > 0.5
        grp = {"no dead (healthy or pre-onset)": (k == 0) & ~sel}
        for kk in (1, 2, 3, 4):
            grp[f"{kk} dead, not guided"] = (k == kk) & ~sel
        grp["5+ dead"] = k >= 5; grp["guided (8+12 / 9+13)"] = sel; grp["robust_mask 1"] = rm; grp["robust_mask 0"] = ~rm; grp["all"] = torch.ones_like(sel)
        res["a_by_type"] = {g: {"n": int(m.sum()), "mean_sq_sum": f(q[m].mean()) if m.any() else None} for g, m in grp.items()}
        # (b) per dim
        res["b_per_dim_mean_sq"] = [f(v) for v in d.pow(2).mean(0)]
        res["b_per_dim_mean_sq_rm0"] = [f(v) for v in d[~rm].pow(2).mean(0)] if (~rm).any() else None
        # dims of dead motors vs alive, on faulted non-guided samples
        fm = (k > 0) & ~sel
        if fm.any():
            dd = d[fm].pow(2); dm = dead[fm]
            res["b_dead_dims_vs_alive_dims"] = {"dead": f(dd[dm].mean()), "alive": f(dd[~dm].mean())}
        # (c) module attribute differences student vs anchor
        diffs = {}
        for kk, v in vars(S).items():
            if isinstance(v, (bool, int, float, str)) and kk in vars(TL.anchor) and vars(TL.anchor)[kk] != v:
                diffs[kk] = [v, vars(TL.anchor)[kk]]
        for kk, v in vars(S.actor).items():
            if isinstance(v, (bool, int, float, str)) and kk in vars(TL.anchor.actor) and vars(TL.anchor.actor)[kk] != v:
                diffs["actor." + kk] = [v, vars(TL.anchor.actor)[kk]]
        res["c_module_attr_diffs"] = {k_: [str(x) for x in v] for k_, v in diffs.items()}
        res["c_training_flags"] = {"student": bool(S.training), "anchor": bool(TL.anchor.training)}
        sw = S.state_dict(); aw = TL.anchor.state_dict()
        res["c_weight_max_abs_diff"] = f(max((sw[k_].float() - aw[k_].float()).abs().max() for k_ in sw if k_ in aw and sw[k_].shape == aw[k_].shape))
        res["c_weight_keys_only_student"] = [k_ for k_ in sw if k_ not in aw][:20]
        # (f) native path: the student's OWN module object, loaded with the anchor / bFL weights (no deepcopy), own normaliser
        S.act(obs_n, ctx, hist, rmask)
        res["f_student_recompute_vs_mu"] = f((S.action_mean - mu).pow(2).sum(-1).mean())
        snorm_obj = S.actor._norm[0]
        try:
            S.load_state_dict(sdck["model_state_dict"], strict=False); S.actor._norm[0] = TL.atn
            S.act(a_in, ctx, hist, rmask); nm = S.action_mean.clone()
            res["f_anchor_native_vs_anchorpath"] = f((nm - am).pow(2).sum(-1).mean())
            res["f_anchor_native_vs_student"] = f((nm - mu).pow(2).sum(-1).mean())
            tp = TL.acs[0]; tn = TL.tnorms[0]; bin_ = TL._nrm(raw, tn)
            tp.act(bin_, ctx, hist, rmask); tpm = tp.action_mean.clone()
            bpath = [l_.strip().split("|")[1] for l_ in open(os.path.join(os.environ["GRAM_TEACH"], "teachers.txt")) if l_.strip() and not l_.startswith("#")][0]
            bsd = torch.load(bpath, map_location=dev); S.load_state_dict(bsd["model_state_dict"], strict=False); S.actor._norm[0] = tn
            S.act(bin_, ctx, hist, rmask); bnm = S.action_mean.clone()
            res["f_bFL_native_vs_teacherpath_all"] = f((bnm - tpm).pow(2).sum(-1).mean())
            res["f_bFL_native_vs_teacherpath_guided"] = f((bnm - tpm)[sel].pow(2).sum(-1).mean()) if sel.any() else None
            res["f_bFL_native_vs_student_guided"] = f((bnm - mu)[sel].pow(2).sum(-1).mean()) if sel.any() else None
            res["f_bFL_teacherpath_vs_student_guided"] = f((tpm - mu)[sel].pow(2).sum(-1).mean()) if sel.any() else None
        except Exception as ex:
            import traceback; res["f_error"] = traceback.format_exc()[-600:]
        res["rmask_fraction"] = f(rm.float().mean()); res["N"] = int(mu.shape[0])
    json.dump(res, open(OUT + ".json", "w"), indent=1)
    print("[DIAG-ANCHOR]", json.dumps(res), flush=True)
    os._exit(0)


_loss = TL.loss
def loss(mu, obs_n, ctx, hist, rmask):
    diag(mu, obs_n, ctx, hist, rmask)
    return _loss(mu, obs_n, ctx, hist, rmask)
TL.loss = loss
runner.learn(num_learning_iterations=1, init_at_random_ep_len=True)
