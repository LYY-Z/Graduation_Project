"""12-10 §7.33 B (coordinator): is a front-back reflection or a 180-degree rotation an exact symmetry of the Go2-W env?
No training. Run from code/gram_wfam like source.train with the training CLI args + --load_run <run> --checkpoint <ckpt>.
New file; no author code changed. Env: DIAG_OUT=<prefix> (writes <prefix>.json).
 Part 1 (static, robot model at reset, env 0): joint names / default joint pos / joint limits, link masses, link positions in the
   base frame, whole-robot centre of mass in the base frame. Residuals for
   RX   = front-back reflection (x -> -x; FL<->RL, FR<->RR),
   R180 = 180-degree rotation about z (x,y -> -x,-y; FL<->RR, FR<->RL),
   on (a) every leg link position (front link vs reflected / rotated rear link), (b) link masses, (c) the centre of mass,
   (d) default joint pos and joint limits under the joint-sign map of the transform (hip +1, thigh / calf / wheel -1 for RX).
 Part 2 (dynamic, D1-style): healthy robots, pphpshare policy (deterministic mean), DIAG_STEPS steps (500 = 10 s): per dim mean / std of
   x and T x for actor obs, context, actions for T in M (control, known exact), RX, R180 and legshare S (leg swap, body signs kept);
   flags as D1 (|dmean| > 0.1 std or std ratio outside [0.9, 1.1]).
Map conventions (obs 53 = ang vel 3 | gravity 3 | cmd vx vy wz | 12 joint pos rel (hip, thigh, calf x 4 legs FL FR RL RR) |
16 joint vel | 16 last actions; context 30 = mass | friction | 12 joint bias | 16 motor):
 RX: ang vel (wx, -wy, -wz), gravity (-gx, gy, gz), cmd (-vx, vy, -wz); joints hip +1, thigh -1, calf -1, wheel -1 (axes along y flip).
 R180 = M after RX (M = legshare left-right map)."""
import json, os, sys
sys.path.insert(0, os.getcwd())
from source.launcher import args_cli, simulation_app  # noqa: E402
import gymnasium as gym  # noqa: E402
import isaaclab_tasks  # noqa: E402,F401
import torch  # noqa: E402
from isaaclab_tasks.utils import get_checkpoint_path, parse_env_cfg  # noqa: E402
from source.algs import GRAMOnPolicyRunner  # noqa: E402
from source.compat.runner_config import legacy_runner_cfg  # noqa: E402
from source.envs import create_custom_env  # noqa: E402
from source.envs.context_env_wrapper import ContextRslRlVecEnvWrapper  # noqa: E402
from source.algs.gram.legshare import _maps, _compose, _joint_map  # noqa: E402

OUT = os.environ["DIAG_OUT"]; res = {}
from source.utils.cli_utils import parse_agent_cfg, parse_custom_inputs_cfg  # noqa: E402
cfg_in = parse_custom_inputs_cfg(args_cli.task, args_cli.id_context, args_cli, eval_mode=False)
create_custom_env(args_cli.task, **cfg_in.to_dict())
env_cfg = parse_env_cfg(args_cli.task, device=args_cli.device, num_envs=args_cli.num_envs, use_fabric=True)
agent_cfg = parse_agent_cfg(args_cli.task, args_cli, eval_mode=False)
torch.manual_seed(agent_cfg.seed)
env = ContextRslRlVecEnvWrapper(gym.make(args_cli.task, cfg=env_cfg), cfg_in)
logdir = os.path.join(os.path.dirname(os.path.abspath(OUT)), "_diag_runner_fb")
runner = GRAMOnPolicyRunner(env, legacy_runner_cfg(agent_cfg.to_dict()), log_dir=logdir, device=agent_cfg.device)
ck = get_checkpoint_path(os.path.abspath(os.path.join("logs", agent_cfg.experiment_name)), agent_cfg.load_run, agent_cfg.load_checkpoint)
runner.load(ck); res["ckpt"] = ck
env.seed(agent_cfg.seed)
ac = runner.alg.actor_critic; dev = runner.device
R = lambda v, n=4: [round(float(x), n) for x in v]

# ---------------- maps
def rx_map():
    pm, sv = _joint_map([2, 3, 0, 1], [1, -1, -1, -1])
    glob = [1, -1, -1, -1, 1, 1, -1, 1, -1]
    op = list(range(9)) + [9 + i for i in pm[:12]] + [21 + i for i in pm] + [37 + i for i in pm]
    os_ = glob + sv[:12] + sv + sv
    cp = [0, 1] + [2 + i for i in pm[:12]] + [14 + i for i in pm]
    cs = [1, 1] + sv[:12] + [1] * 16
    return op, os_, cp, cs
m = _maps(); MAPS = {"M": m["M"], "S": m["S"], "RX": rx_map()}
o_, s_ = _compose((MAPS["RX"][0], MAPS["RX"][1]), (m["M"][0], m["M"][1])); c_, cs_ = _compose((MAPS["RX"][2], MAPS["RX"][3]), (m["M"][2], m["M"][3]))
MAPS["R180"] = (o_, s_, c_, cs_)
TM = {}
for k, (op, os_, cp, cs) in MAPS.items():
    T = lambda v, dt=None: torch.tensor(v, device=dev, dtype=dt)
    TM[k] = dict(op=T(op), os=T(os_, torch.float32), ap=T([i - 21 for i in op[21:37]]), as_=T(list(os_[21:37]), torch.float32), cp=T(cp), cs=T(cs, torch.float32))
def apply(k, kind, x):
    t = TM[k]
    if kind == "obs":
        return x[:, t["op"]] * t["os"]
    if kind == "ctx":
        return x[:, t["cp"]] * t["cs"]
    return x[:, t["ap"]] * t["as_"]

# ---------------- part 1: static
try:
    rob = env.unwrapped.scene["robot"]; d = rob.data
    jn = list(rob.joint_names); bn = list(rob.body_names); res["joint_names"] = jn; res["body_names"] = bn
    res["default_joint_pos"] = dict(zip(jn, R(d.default_joint_pos[0])))
    lim = getattr(d, "joint_pos_limits", None)
    if lim is None:
        lim = getattr(d, "default_joint_limits", None)
    if lim is not None:
        res["joint_limits"] = {n: R(lim[0, i]) for i, n in enumerate(jn)}
    sl = getattr(d, "soft_joint_pos_limits", None)
    if sl is not None:
        res["soft_joint_limits"] = {n: R(sl[0, i]) for i, n in enumerate(jn)}
    mass = rob.root_physx_view.get_masses()[0].float().cpu(); res["masses"] = dict(zip(bn, R(mass)))
    coms = rob.root_physx_view.get_coms()[0].float().cpu(); res["com_local"] = {n: R(coms[i, :3]) for i, n in enumerate(bn)}
    from isaaclab.utils.math import quat_apply_inverse
    q0 = d.root_quat_w[0:1].repeat(len(bn), 1); p = quat_apply_inverse(q0, d.body_pos_w[0] - d.root_pos_w[0:1]).cpu()
    res["body_pos_base"] = {n: R(p[i]) for i, n in enumerate(bn)}
    cw = getattr(d, "body_com_pos_w", None)
    if cw is not None:
        pc = quat_apply_inverse(q0, cw[0] - d.root_pos_w[0:1]).cpu()
    else:
        qb = d.body_quat_w[0]; pc = (quat_apply_inverse(q0, d.body_pos_w[0] - d.root_pos_w[0:1]) + quat_apply_inverse(q0, __import__("isaaclab.utils.math", fromlist=["quat_apply"]).quat_apply(qb, coms[:, :3].to(dev)))).cpu()
    res["robot_com_base"] = R((mass[:, None] * pc).sum(0) / mass.sum())
    res["base_link_com_local"] = R(coms[0, :3])
    # leg link groups by name pattern
    legs = ["FL", "FR", "RL", "RR"]
    def leg_links(L):
        return [i for i, n in enumerate(bn) if n.startswith(L + "_")]
    pair = {"RX": {"FL": "RL", "FR": "RR"}, "R180": {"FL": "RR", "FR": "RL"}}
    sg = {"RX": torch.tensor([-1.0, 1.0, 1.0]), "R180": torch.tensor([-1.0, -1.0, 1.0])}
    for k in ("RX", "R180"):
        rr = []; mr = []
        for a, b in pair[k].items():
            la, lb = leg_links(a), leg_links(b)
            for i, j in zip(la, lb):
                rr.append((bn[i], bn[j], R(p[i]), R(p[j] * sg[k]), round(float((p[i] - p[j] * sg[k]).norm()), 4)))
                mr.append((bn[i], bn[j], round(float(mass[i]), 4), round(float(mass[j]), 4)))
        res[f"{k}_link_pos_residual"] = rr; res[f"{k}_link_mass"] = mr
        res[f"{k}_max_link_pos_residual_m"] = max(x[-1] for x in rr) if rr else None
        c = torch.tensor(res["robot_com_base"]); res[f"{k}_com_residual_m"] = round(float((c - c * sg[k]).norm()), 4)
    # joint-level: default pos and limits under RX signs (hip +1, thigh/calf/wheel -1); R180 adds the M hip sign
    def jidx(t, L):
        for i, n in enumerate(jn):
            if n.startswith(L + "_") and t in n:
                return i
        return None
    out = []
    for k, pr_, sgn in (("RX", pair["RX"], {"hip": 1, "thigh": -1, "calf": -1}), ("R180", pair["R180"], {"hip": -1, "thigh": -1, "calf": -1})):
        for a, b in pr_.items():
            for t, s in sgn.items():
                i, j = jidx(t, a), jidx(t, b)
                if i is None or j is None:
                    continue
                da = float(d.default_joint_pos[0, i]); db = float(d.default_joint_pos[0, j])
                row = {"T": k, "joint": f"{jn[i]} vs {s:+d}*{jn[j]}", "default": [round(da, 4), round(s * db, 4)], "default_residual": round(abs(da - s * db), 4)}
                if lim is not None:
                    la = [float(x) for x in lim[0, i]]; lb = sorted(float(x) * s for x in lim[0, j])
                    ov = max(0.0, min(la[1], lb[1]) - max(la[0], lb[0])); row["limits"] = [R(la), R(lb)]
                    row["limit_overlap_frac"] = round(ov / max(la[1] - la[0], 1e-9), 3)
                out.append(row)
    res["joint_rows"] = out
    print("[FB] static done", flush=True)
except Exception as ex:
    import traceback; traceback.print_exc(); res["static_error"] = repr(ex)

# ---------------- part 2: dynamic, D1-style
runner.eval_mode()
obs, ext = env.get_observations()
S = int(os.environ.get("DIAG_STEPS", "500")); acc = {}
def put(T, kind, x):
    x = x.float(); y = apply(T, kind, x)
    a = acc.setdefault((T, kind), [0, 0, 0, 0, 0])
    a[0] += x.shape[0]; a[1] = a[1] + x.sum(0); a[2] = a[2] + (x * x).sum(0); a[3] = a[3] + y.sum(0); a[4] = a[4] + (y * y).sum(0)
zm = torch.zeros(env.num_envs, 1, device=dev)
with torch.inference_mode():
    for t in range(S):
        ctx = env.get_context().to(dev).float()
        on = runner.obs_normalizer(obs.to(dev))
        ac.act(on, ctx, None, zm); a = ac.action_mean
        for T in TM:
            put(T, "obs", obs.to(dev)); put(T, "ctx", ctx); put(T, "act", a)
        obs, rew, dones, ext = env.step(a)
summ = {}
for (T, kind), a in acc.items():
    n = a[0]; m1 = a[1] / n; s1 = (a[2] / n - m1 ** 2).clamp(min=0).sqrt(); m2 = a[3] / n; s2 = (a[4] / n - m2 ** 2).clamp(min=0).sqrt()
    f = []; z = []
    for i in range(len(m1)):
        sd = float(s1[i])
        if sd < 1e-6:
            if abs(float(m1[i] - m2[i])) > 1e-4:
                f.append((i, "const", round(float(m1[i]), 4), round(float(m2[i]), 4)))
            continue
        dm = abs(float(m1[i] - m2[i])) / sd; r = float(s2[i]) / sd; z.append(dm)
        if dm > 0.1 or r < 0.9 or r > 1.1:
            f.append((i, round(dm, 3), round(r, 3), round(float(m1[i]), 4), round(float(m2[i]), 4), round(sd, 4)))
    summ[f"{T}_{kind}"] = {"n_dims": len(m1), "n_flagged": len(f), "max_dmean_over_std": round(max(z), 3) if z else None, "flags": f}
    print(f"[FB] {T} {kind}: {len(f)} / {len(m1)} flagged, max |dmean|/std {summ[f'{T}_{kind}']['max_dmean_over_std']}", flush=True)
res["dynamic"] = summ
json.dump(res, open(OUT + ".json", "w"), indent=1, default=str)
print("[FB] done", flush=True)
os._exit(0)
