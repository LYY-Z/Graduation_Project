"""w_play: watch a Go2-W / Go2 GRAM policy and disturb it by hand, or record scripted clips (new file, 12-05).

Reuses the fault / payload / friction / wrench / command mechanisms of w_eval.py (not imported, w_eval is untouched).
Runs from the gram_w worktree as `python -m source.w_play ...` (see play.sh / record.sh).

Three ways to run
  --record SCEN_FILE   headless, offscreen camera -> one mp4 per scenario line (overlay: model, scenario, command, faults)
  --port P             headless, live MJPEG video + command box in a browser page at http://127.0.0.1:P (via SSH tunnel)
  --gui                Isaac Sim window on $DISPLAY (VNC desktop); keyboard keys in the window
In the two interactive ways, commands also come from stdin (typed in the launching terminal) and from the control
file --ctl (default <play_dir>/ctl.txt; `wctl.sh` appends to it from a second SSH window).

Command language (same for scenario files, stdin, control file, web page; `help` prints it):
  cmd VX VY WZ           velocity command: forward m/s, left m/s, yaw rate rad/s (counter-clockwise +)
  kill A [B ...]         actuator torque = 0 (dead motor, joint swings freely)
  weak A S               actuator torque x S (0..1)
  lock A [B ...]         hard lock: torque 0 and joint held at its current angle (stuck gearbox)
  heal [A ...]           remove faults (no argument = all)
  killrand N             N distinct random actuators dead (per robot)
     actuator names A: FL_hip FL_thigh FL_calf FL_wheel (legs FL FR RL RR), or a whole leg "FL",
     or a joint type on all legs "hip" "thigh" "calf" "wheel"
  mass KG                payload added to the trunk (0 = none)
  fric M                 friction multiplier of the feet/wheels (1 = normal, 0.1 = ice)
  push DIR N [SEC]       short push on the trunk: DIR = x -x y -y z -z in the robot's heading frame
                         (x forward, y left), N newton, default 0.2 s; velocity change ~ N*SEC/mass
  force FX FY FZ         constant force on the trunk (heading frame, newton); `force 0 0 0` stops it
  flip [side|back]       tip the robot over (turns `nofall on` automatically)
  nofall on|off          on = a fallen robot is NOT reset (needed to watch recovery attempts)
  reset                  put the robot(s) back standing (faults / payload / friction stay)
  mode gram|zero|full    which latent the policy uses: gram = deployed (estimated from history),
                         zero = latent zeroed ("robust" policy), full = true simulator parameters (oracle)
  follow K | view NAME   camera on robot K | camera preset: near side back front top far
  status | help | quit
  @K <command>           apply only to robot K (default: all robots)
"""
import argparse
import math
import os
import queue
import random
import re
import sys
import threading
import time

import numpy as np

LEGS = ["FL", "FR", "RL", "RR"]
KINDS = ["hip", "thigh", "calf", "wheel"]
VIEWS = {"near": ((1.6, 2.4, 1.0), (0.0, 0.0, 0.0)), "side": ((0.0, 3.0, 0.7), (0.0, 0.0, 0.0)),
         "back": ((-3.0, 0.6, 1.2), (0.5, 0.0, 0.0)), "front": ((3.0, 0.6, 1.0), (0.0, 0.0, 0.0)),
         "top": ((0.01, 0.0, 4.5), (0.0, 0.0, 0.0)), "far": ((3.5, 5.5, 3.0), (0.0, 0.0, 0.0))}
MODELS = {"nofault": "go2w_gram_nofault_s1", "fault": "2026-11-30_21-45-47_go2w_gram_fault_s1",
          "wfam": "go2w_wfam_ft_s1"}


def build_args():
    from isaaclab.app import AppLauncher

    from source.utils.cli_utils import create_parser

    p = create_parser()
    g = p.add_argument_group("w_play")
    g.add_argument("--policy", default="fault", help="model alias (nofault | fault | wfam) or a run folder name")
    g.add_argument("--latent_mode", default="gram", choices=["gram", "zero", "full"])
    g.add_argument("--record", default=None, help="scenario file: one clip per line")
    g.add_argument("--only", default=None, help="comma list: record only these scenario names")
    g.add_argument("--out_dir", default=None, help="where mp4 files go (record mode)")
    g.add_argument("--port", type=int, default=0, help="live view + command page on 127.0.0.1:PORT (headless)")
    g.add_argument("--gui", action="store_true", help="open the Isaac Sim window on $DISPLAY")
    g.add_argument("--ctl", default=None, help="control file polled for commands")
    g.add_argument("--play_dir", default="/data3/robotic_dog/lyy_ws/gram_innov/play")
    g.add_argument("--fps", type=int, default=0, help="video frames per second (default 25 record, 12 web)")
    g.add_argument("--res", default="", help="video size WxH (default 1280x720 record, 960x540 web)")
    g.add_argument("--render_every", type=int, default=0, help="GUI: draw the window every k control steps (default 2)")
    g.add_argument("--view", default="near", choices=list(VIEWS))
    g.add_argument("--startup", default="", help="commands run at start, separated by ';'")
    g.add_argument("--fast", action="store_true", help="interactive: do not slow down to real time")
    AppLauncher.add_app_launcher_args(p)
    p.set_defaults(num_envs=1, task="Isaac-Velocity-Custom-Unitree-Go2W-v0", alg_name="gram", seed=1)
    a = p.parse_args()
    a.headless = not a.gui
    a.enable_cameras = True
    return a, AppLauncher


def u_cam(env):
    return getattr(env.unwrapped, "viewport_camera_controller", None)


def quiet_physx(on):
    """Wheel joints are continuous: PhysX rejects their (infinite) limits on every limit write and prints an error
    (the leg limits are applied). Mute that channel during our own limit writes only."""
    try:
        import carb
        carb.settings.get_settings().set("/log/channels/omni.physx.plugin", "fatal" if on else "warning")
    except Exception:
        pass


def resolve_run(name, root):
    name = MODELS.get(name, name)
    runs = sorted(d for d in os.listdir(root) if os.path.isdir(os.path.join(root, d)) and (d == name or d.endswith("_" + name)))
    if not runs:
        raise SystemExit(f"[PLAY] no run folder matching '{name}' under {root}")
    return runs[-1]


def parse_scenarios(path):
    """Scenario line: name | seconds | t: command ; t: command ; ...   ('#' starts a comment)."""
    out = []
    for ln in open(path, encoding="utf-8"):
        ln = ln.split("#", 1)[0].strip()
        if not ln:
            continue
        parts = [x.strip() for x in ln.split("|")]
        name, dur = parts[0], float(parts[1])
        ev = []
        for item in (parts[2] if len(parts) > 2 else "").split(";"):
            item = item.strip()
            if item:
                t, c = item.split(":", 1)
                ev.append((float(t), c.strip()))
        out.append({"name": name, "dur": dur, "events": sorted(ev, key=lambda e: e[0]), "desc": parts[3] if len(parts) > 3 else ""})
    return out


# ---------------------------------------------------------------- web page (live view + command box)
PAGE = """<!doctype html><html><head><meta charset="utf-8"><title>Go2-W play</title>
<style>body{font-family:sans-serif;background:#222;color:#eee;margin:8px}img{max-width:100%;border:1px solid #555}
button{margin:2px;padding:6px 10px}input{width:420px;padding:6px;font-size:15px}pre{background:#111;padding:6px;white-space:pre-wrap}
.row{display:flex;gap:12px;flex-wrap:wrap}</style></head><body>
<div class="row"><div><img id="v" src="/stream"></div><div style="min-width:380px">
<form onsubmit="send(document.getElementById('c').value);document.getElementById('c').select();return false">
<input id="c" placeholder="e.g. kill FL_calf   (Enter to send, 'help' for all)" autofocus></form>
<div>
<button onclick="send('cmd 1 0 0')">forward 1</button><button onclick="send('cmd 0 0.5 0')">left 0.5</button>
<button onclick="send('cmd 0 -0.5 0')">right 0.5</button><button onclick="send('cmd 0 0 1')">turn</button>
<button onclick="send('cmd 0 0 0')">stop</button><br>
<button onclick="send('kill FL_calf')">kill FL_calf</button><button onclick="send('kill FL_thigh')">kill FL_thigh</button>
<button onclick="send('kill FL_wheel')">kill FL_wheel</button><button onclick="send('lock FL_calf')">lock FL_calf</button>
<button onclick="send('killrand 4')">4 random dead</button><button onclick="send('heal')">heal all</button><br>
<button onclick="send('push y 150')">push left</button><button onclick="send('push -y 250')">push right (strong)</button>
<button onclick="send('mass 9')">payload 9 kg</button><button onclick="send('mass 0')">payload 0</button>
<button onclick="send('fric 0.1')">ice</button><button onclick="send('fric 1')">normal ground</button><br>
<button onclick="send('flip')">flip</button><button onclick="send('reset')">reset</button>
<button onclick="send('mode gram')">mode gram</button><button onclick="send('mode zero')">mode zero</button>
<button onclick="send('mode full')">mode full</button><button onclick="send('view side')">side view</button>
<button onclick="send('view near')">3/4 view</button></div>
<pre id="s">...</pre></div></div>
<script>
function send(c){fetch('/cmd',{method:'POST',body:c}).then(r=>r.text()).then(t=>{document.getElementById('s').textContent=t})}
setInterval(()=>fetch('/state').then(r=>r.text()).then(t=>{document.getElementById('s').textContent=t}),700)
</script></body></html>"""


def start_web(port, q, shared):
    import http.server
    import socketserver

    class H(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _txt(self, s, ctype="text/plain; charset=utf-8"):
            b = s.encode("utf-8")
            self.send_response(200); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(b)))
            self.end_headers(); self.wfile.write(b)

        def do_GET(self):
            if self.path.startswith("/stream"):
                self.send_response(200)
                self.send_header("Content-Type", "multipart/x-mixed-replace; boundary=frame")
                self.end_headers()
                last = -1
                try:
                    while True:
                        with shared["lock"]:
                            k, jpg = shared["k"], shared["jpg"]
                        if jpg is None or k == last:
                            time.sleep(0.02); continue
                        last = k
                        self.wfile.write(b"--frame\r\nContent-Type: image/jpeg\r\nContent-Length: %d\r\n\r\n" % len(jpg))
                        self.wfile.write(jpg); self.wfile.write(b"\r\n")
                except (BrokenPipeError, ConnectionResetError):
                    return
            elif self.path.startswith("/frame.jpg"):
                with shared["lock"]:
                    jpg = shared["jpg"]
                if jpg is None:
                    self._txt("no frame yet"); return
                self.send_response(200); self.send_header("Content-Type", "image/jpeg"); self.send_header("Content-Length", str(len(jpg)))
                self.end_headers(); self.wfile.write(jpg)
            elif self.path.startswith("/state"):
                self._txt(shared["state"])
            else:
                self._txt(PAGE, "text/html; charset=utf-8")

        def do_POST(self):
            n = int(self.headers.get("Content-Length", "0"))
            c = self.rfile.read(n).decode("utf-8", "replace").strip()
            if c:
                q.put(("web", c))
            time.sleep(0.3)
            self._txt(shared["state"])

    class S(socketserver.ThreadingMixIn, http.server.HTTPServer):
        daemon_threads = True
        allow_reuse_address = True

    srv = S(("127.0.0.1", port), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    print(f"[PLAY] web page on http://127.0.0.1:{port}  (tunnel this port to your PC)", flush=True)


def main():
    args, AppLauncher = build_args()
    pidf = os.path.join(args.play_dir, "session.pid")
    if args.record is None:            # one interactive session at a time (they share the control file)
        os.makedirs(args.play_dir, exist_ok=True)
        try:
            old = int(open(pidf).read().strip())
            with open(f"/proc/{old}/cmdline", "rb") as f_:      # stale pid file / reused pid -> ignore
                if b"w_play" not in f_.read():
                    raise ProcessLookupError
            raise SystemExit(f"[PLAY] another interactive session is running (pid {old}). Stop it first "
                             f"(type quit there, or: kill -INT {old}).")
        except (FileNotFoundError, ValueError, ProcessLookupError, PermissionError):
            pass
        if args.port:
            import socket
            so = socket.socket()
            try:
                so.bind(("127.0.0.1", args.port))
            except OSError:
                raise SystemExit(f"[PLAY] port {args.port} is already in use. Pick another one, e.g. {args.port + 1}.")
            finally:
                so.close()
        open(pidf, "w").write(str(os.getpid()))
    if not args.res:
        args.res = "960x540" if args.port else "1280x720"
    if not args.fps:
        args.fps = 12 if args.port else 25
    W, H = [int(x) for x in args.res.split("x")]
    app = AppLauncher(args).app

    import cv2
    import gymnasium as gym
    import isaaclab_tasks  # noqa: F401
    import torch
    from isaaclab.utils.math import quat_from_euler_xyz
    from isaaclab_tasks.utils import get_checkpoint_path, parse_env_cfg

    from source.algs import GRAMOnPolicyRunner
    from source.compat.runner_config import legacy_runner_cfg
    from source.envs import create_custom_env
    from source.envs.context_env_wrapper import ContextRslRlVecEnvWrapper
    from source.utils.cli_utils import parse_agent_cfg, parse_custom_inputs_cfg

    os.makedirs(args.play_dir, exist_ok=True)
    exp_root = os.path.abspath(os.path.join("logs", "unitree_go2w_custom" if "Go2W" in args.task else "unitree_go2_custom"))
    run = resolve_run(args.policy, exp_root)
    args.load_run = run
    short = {v: k for k, v in MODELS.items()}.get(MODELS.get(args.policy, args.policy), args.policy)

    cfg_in = parse_custom_inputs_cfg(args.task, args.id_context, args, eval_mode=True)
    create_custom_env(args.task, **cfg_in.to_dict())
    env_cfg = parse_env_cfg(args.task, device=args.device, num_envs=args.num_envs, use_fabric=not args.disable_fabric)
    eye, look = VIEWS[args.view]
    env_cfg.viewer.origin_type = "asset_root"
    env_cfg.viewer.asset_name = "robot"
    env_cfg.viewer.env_index = 0
    env_cfg.viewer.eye, env_cfg.viewer.lookat = eye, look
    env_cfg.viewer.resolution = (W, H)
    env_cfg.commands.base_velocity.debug_vis = True       # green arrow = command, blue arrow = actual velocity
    env_cfg.scene.env_spacing = 3.0
    if args.gui:   # the VNC window does not need 50 frames/s; fewer renders keep the simulation near real time
        env_cfg.sim.render_interval = env_cfg.decimation * (args.render_every or 2)
    agent_cfg = parse_agent_cfg(args.task, args, eval_mode=True)
    agent_cfg.device = args.device          # policy on the same device as the simulation (cpu is fine for <= 4 robots)
    env = ContextRslRlVecEnvWrapper(gym.make(args.task, cfg=env_cfg, render_mode="rgb_array"), cfg_in)
    runner = GRAMOnPolicyRunner(env, legacy_runner_cfg(agent_cfg.to_dict()), log_dir=os.path.join(args.play_dir, "_runner_tmp"),
                                device=agent_cfg.device)
    ckpt = get_checkpoint_path(exp_root, run, agent_cfg.load_checkpoint)
    runner.load(ckpt)
    env.seed(agent_cfg.seed)
    runner.eval_mode()
    if u_cam(env) is not None:
        u_cam(env).update_view_to_asset_root("robot")    # the Isaac Lab UI panel resets the camera to "World"
    print(f"[PLAY] model={short} run={run} ckpt={os.path.basename(ckpt)} envs={env.num_envs}", flush=True)

    ac, dev, n, u = runner.alg.actor_critic, runner.device, env.num_envs, env.unwrapped
    robot = u.scene["robot"]
    dt = u.step_dt
    every = max(1, round(1.0 / (args.fps * dt)))
    fps = 1.0 / (every * dt)

    def jidx(a):
        j = a.joint_indices
        return torch.arange(robot.num_joints, device=dev)[j] if isinstance(j, slice) else torch.as_tensor(j, device=dev)

    legs = robot.actuators["base_legs"]
    wheels = robot.actuators.get("wheels", None)
    leg_j = jidx(legs)
    wheel_j = jidx(wheels) if wheels is not None else torch.zeros(0, dtype=torch.long, device=dev)
    act_j = torch.cat([leg_j, wheel_j])
    raw = [robot.joint_names[i] for i in act_j.tolist()]
    names = [r[:2] + "_" + next((k for k in KINDS[:3] if k in r), "wheel") for r in raw]   # e.g. FL_foot_joint -> FL_wheel
    nl, nact = len(leg_j), len(act_j)
    print("[PLAY] actuators:", list(zip(names, raw)), flush=True)
    base_id = torch.tensor(robot.find_bodies("base")[0], device=dev, dtype=torch.int32)
    vterm = u.command_manager.get_term("base_velocity")
    print("[PLAY] command ranges used in training/eval config:", vterm.cfg.ranges, flush=True)
    orig_lim = robot.data.joint_pos_limits.clone()
    orig_soft = robot.data.soft_joint_pos_limits.clone()
    orig_def = robot.data.default_joint_pos.clone()
    # mass / friction handles (same terms the training randomisation uses)
    mterm = u.event_manager.get_term_cfg("add_base_mass").params["asset_cfg"]
    mass_bids = mterm.body_ids if not isinstance(mterm.body_ids, slice) else list(range(robot.num_bodies))
    default_mass = robot.data.default_mass.clone().cpu()
    fcfg = u.event_manager.get_term_cfg("physics_material").params["asset_cfg"]
    shapes = []
    for lp in robot.root_physx_view.link_paths[0]:
        shapes.append(robot._physics_sim_view.create_rigid_body_view(lp).max_shapes)
    fric_rng = []
    fb = fcfg.body_ids if not isinstance(fcfg.body_ids, slice) else list(range(robot.num_bodies))
    for b in fb:
        s0 = sum(shapes[:b]); fric_rng.append((s0, s0 + shapes[b]))

    # ------------------------------------------------------------ state
    with torch.inference_mode():
        S = argparse.Namespace()
        S.cmd = torch.zeros(n, 3, device=dev)
        S.scale = torch.ones(n, nact, device=dev)
        S.lock = torch.zeros(n, nact, dtype=torch.bool, device=dev)
        S.q0 = torch.zeros(n, nact, device=dev)
        S.nofall = torch.zeros(n, dtype=torch.bool, device=dev)
        S.no_timeout = torch.ones(n, dtype=torch.bool, device=dev)
        S.force_reset = torch.zeros(n, dtype=torch.bool, device=dev)
        S.cforce = torch.zeros(n, 3, device=dev)        # constant force, heading frame
        S.pforce = torch.zeros(n, 3, device=dev)        # push force, world frame
        S.push_until = torch.zeros(n, device=dev)
        S.mass = torch.zeros(n); S.fric = torch.ones(n)
        S.mode = args.latent_mode
        S.t = 0.0; S.follow = 0; S.quit = False; S.ctx_dirty = True; S.lock_dirty = False
        S.rbuf = torch.full((n, 150), float("nan"), device=dev); S.ri = 0     # last 3 s of tracking reward (150 steps)
        S.score_ema = torch.zeros(n, device=dev); S.score_sum = torch.zeros(n, device=dev); S.score_cnt = torch.zeros(n, device=dev)
        S.falls = torch.zeros(n, dtype=torch.long, device=dev)
        S.banner = []                                    # (until_t, text)
        S.alpha = torch.ones(n, device=dev); S.unc = torch.zeros(n, device=dev); S.lat_err = torch.zeros(n, device=dev)
        S.rec = None
        S.scen = ""
        S.lim_touched = False
        S.speed = 0.0; S.prof = [0.0, 0.0, 0, 0]       # step seconds, render seconds, steps, renders

    # command term override: the velocity command is exactly S.cmd (no heading controller, no resampling)
    _res0 = vterm._resample_command

    def _res(env_ids):
        _res0(env_ids)
        vterm.vel_command_b[env_ids] = S.cmd[env_ids]

    def _upd():
        vterm.vel_command_b[:] = S.cmd

    vterm._resample_command, vterm._update_command = _res, _upd
    # termination override: nofall masks falls, time-outs disabled, force_reset triggers a reset through the time-out term
    tm = u.termination_manager
    for nm, tc in zip(tm._term_names, tm._term_cfgs):
        f0 = tc.func
        if tc.time_out:
            tc.func = (lambda f0: lambda e, **kw: (f0(e, **kw) & ~S.no_timeout) | S.force_reset)(f0)
        else:
            tc.func = (lambda f0: lambda e, **kw: f0(e, **kw) & ~S.nofall)(f0)
    print("[PLAY] termination terms:", tm._term_names, flush=True)

    # ------------------------------------------------------------ physical effects
    def apply_locks():
        lim = orig_lim.clone()
        st = torch.zeros((n, robot.num_joints), device=dev); dm = torch.zeros_like(st)
        e, a = S.lock.nonzero(as_tuple=True)
        j = act_j[a]
        legmask = a < nl
        if legmask.any():
            lim[e[legmask], j[legmask], 0] = S.q0[e[legmask], a[legmask]] - 0.005
            lim[e[legmask], j[legmask], 1] = S.q0[e[legmask], a[legmask]] + 0.005
        if len(e):
            st[e, j] = 1e5; dm[e, j] = 1e3
        # position limits only for leg joints (wheel joints are continuous: PhysX rejects |limit| > 2 pi; the drive holds them)
        if legmask.any() or S.lim_touched:
            quiet_physx(True)
            robot.write_joint_position_limit_to_sim(lim[:, leg_j], joint_ids=leg_j.tolist(), warn_limit_violation=False)
            quiet_physx(False)
            S.lim_touched = bool(legmask.any())
        robot.data.soft_joint_pos_limits[:] = orig_soft
        robot.data.default_joint_pos[:] = orig_def
        robot.write_joint_stiffness_to_sim(st)
        robot.write_joint_damping_to_sim(dm)
        tgt = robot.data.joint_pos.clone()
        if len(e):
            tgt[e, j] = S.q0[e, a]
        robot.root_physx_view.set_dof_position_targets(tgt, robot._ALL_INDICES)
        robot.root_physx_view.set_dof_velocity_targets(torch.zeros_like(tgt), robot._ALL_INDICES)

    def set_mass(ids, kg):
        m = robot.root_physx_view.get_masses()
        for i in ids:
            S.mass[i] = kg
            for b in mass_bids:
                m[i, b] = default_mass[i, b] + kg
        robot.root_physx_view.set_masses(m, torch.as_tensor(ids, dtype=torch.long))
        S.ctx_dirty = True

    def set_fric(ids, mult):
        mat = robot.root_physx_view.get_material_properties()
        for i in ids:
            S.fric[i] = mult
            for s0, s1 in fric_rng:
                mat[i, s0:s1, 0] = 0.8 * mult
                mat[i, s0:s1, 1] = 0.6 * mult
        robot.root_physx_view.set_material_properties(mat, torch.as_tensor(ids, dtype=torch.long))
        u._gram_friction_mult = S.fric.clone()
        S.ctx_dirty = True

    def yaw_of():
        qw, qx, qy, qz = robot.data.root_quat_w.unbind(-1)
        return torch.atan2(2 * (qw * qz + qx * qy), 1 - 2 * (qy * qy + qz * qz))

    def heading_to_world(v, yaw):
        c, s = torch.cos(yaw), torch.sin(yaw)
        return torch.stack([c * v[..., 0] - s * v[..., 1], s * v[..., 0] + c * v[..., 1], v[..., 2]], -1)

    def flip(ids, how):
        ids_t = torch.as_tensor(ids, device=dev)
        pos = robot.data.root_pos_w[ids_t].clone(); pos[:, 2] = 0.30
        yaw = yaw_of()[ids_t]
        roll = torch.full_like(yaw, math.pi if how == "back" else math.pi / 2)
        quat = quat_from_euler_xyz(roll, torch.zeros_like(yaw), yaw)
        robot.write_root_pose_to_sim(torch.cat([pos, quat], -1), ids_t)
        robot.write_root_velocity_to_sim(torch.zeros(len(ids), 6, device=dev), ids_t)
        S.nofall[ids_t] = True

    # ------------------------------------------------------------ command parser
    def resolve(tok):
        t = tok.replace("_joint", "")
        if t.upper() in LEGS:
            return [i for i, nm in enumerate(names) if nm.startswith(t.upper())]
        if t.lower() in KINDS:
            return [i for i, nm in enumerate(names) if nm.endswith(t.lower())]
        m = re.match(r"^([A-Za-z]{2})_(\w+)$", t)
        if m:
            key = m.group(1).upper() + "_" + m.group(2).lower()
            if key in names:
                return [names.index(key)]
        raise ValueError(f"unknown actuator '{tok}' (examples: FL_hip, RR_calf, FL_wheel, FL, calf)")

    def banner(txt):
        S.banner.append((S.t + 3.0, f"t={S.t:.1f}s: {txt}"))

    def run_cmd(line, src="script"):
        line = line.strip()
        if not line:
            return "ok"
        tgt = list(range(n))
        m = re.match(r"^@(\d+)\s+(.*)$", line)
        if m:
            k = int(m.group(1))
            if k >= n:
                return f"no robot {k} (there are {n})"
            tgt, line = [k], m.group(2)
        tk = line.split()
        c, a = tk[0].lower(), tk[1:]
        T = torch.as_tensor(tgt, device=dev)
        try:
            if c == "cmd":
                v = [float(x) for x in (a + ["0", "0", "0"])[:3]]
                S.cmd[T] = torch.tensor(v, device=dev)
                vterm.vel_command_b[:] = S.cmd
            elif c in ("kill", "lock"):
                ids = sorted({i for x in a for i in resolve(x)})
                if not ids:
                    return "which actuator? e.g. kill FL_calf"
                for i in ids:
                    S.scale[T, i] = 0.0
                    if c == "lock":
                        S.lock[T, i] = True
                        S.q0[T, i] = robot.data.joint_pos[T, act_j[i]]
                if c == "lock":
                    S.lock_dirty = True
                S.ctx_dirty = True
                banner(f"{c} {' '.join(names[i] for i in ids)}")
            elif c == "weak":
                s = float(a[-1]); ids = sorted({i for x in a[:-1] for i in resolve(x)})
                for i in ids:
                    S.scale[T, i] = s
                S.ctx_dirty = True; banner(f"weak {' '.join(names[i] for i in ids)} x{s}")
            elif c == "killrand":
                k = int(a[0]) if a else 1
                for e in tgt:
                    for i in random.sample(range(nact), min(k, nact)):
                        S.scale[e, i] = 0.0
                S.ctx_dirty = True; banner(f"{k} random motors dead")
            elif c == "heal":
                ids = list(range(nact)) if not a or a[0] == "all" else sorted({i for x in a for i in resolve(x)})
                for i in ids:
                    S.scale[T, i] = 1.0
                    S.lock[T, i] = False
                S.lock_dirty = True; S.ctx_dirty = True; banner("heal " + ("all" if len(ids) == nact else " ".join(names[i] for i in ids)))
            elif c == "mass":
                set_mass(tgt, float(a[0])); banner(f"payload {float(a[0]):g} kg")
            elif c == "fric":
                set_fric(tgt, float(a[0])); banner(f"friction x{float(a[0]):g}")
            elif c == "push":
                d, f = a[0].lower(), float(a[1]); dur = float(a[2]) if len(a) > 2 else 0.2
                vec = {"x": (1, 0, 0), "-x": (-1, 0, 0), "y": (0, 1, 0), "-y": (0, -1, 0), "z": (0, 0, 1), "-z": (0, 0, -1)}[d]
                fh = torch.tensor(vec, device=dev, dtype=torch.float32).expand(len(tgt), 3) * f
                S.pforce[T] = heading_to_world(fh, yaw_of()[T])
                S.push_until[T] = S.t + dur
                banner(f"push {d} {f:g} N for {dur:g} s")
            elif c == "force":
                v = [float(x) for x in (a + ["0", "0", "0"])[:3]]
                S.cforce[T] = torch.tensor(v, device=dev)
                banner("force off" if not any(v) else f"constant force {v} N")
            elif c == "flip":
                flip(tgt, a[0] if a else "side"); banner("flipped over (nofall on)")
            elif c == "nofall":
                S.nofall[T] = (a[0].lower() in ("on", "1", "true")) if a else True
            elif c == "reset":
                S.force_reset[T] = True; banner("reset")
            elif c == "mode":
                if a[0] not in ("gram", "zero", "full"):
                    return "mode must be gram | zero | full"
                S.mode = a[0]; banner(f"mode {a[0]}")
            elif c == "follow":
                S.follow = min(int(a[0]), n - 1)
                if u.viewport_camera_controller is not None:
                    u.viewport_camera_controller.set_view_env_index(S.follow)
                    u.viewport_camera_controller.update_view_to_asset_root("robot")
            elif c == "view":
                e_, l_ = VIEWS[a[0]]
                if u.viewport_camera_controller is not None:
                    u.viewport_camera_controller.update_view_location(e_, l_)
            elif c == "status":
                pass
            elif c == "help":
                return __doc__.split("Command language", 1)[1]
            elif c in ("quit", "exit"):
                S.quit = True
            elif c == "rec":
                if a and a[0] == "start":
                    S.rec = start_writer(os.path.join(args.play_dir, "clips", (a[1] if len(a) > 1 else time.strftime("clip_%H%M%S")) + ".mp4"))
                elif S.rec is not None:
                    S.rec[0].close(); print("[PLAY] saved", S.rec[1], flush=True); S.rec = None
            else:
                return f"unknown command '{c}' (type help)"
        except Exception as ex:   # bad input must never kill the session
            return f"error in '{line}': {ex}"
        return "ok: " + line

    # ------------------------------------------------------------ overlay, status, writers
    def faults_of(e):
        out = []
        for i in range(nact):
            if S.lock[e, i]:
                out.append(names[i] + ":locked")
            elif S.scale[e, i] == 0:
                out.append(names[i] + ":dead")
            elif S.scale[e, i] < 1:
                out.append(f"{names[i]}:x{S.scale[e, i].item():.2f}")
        return out

    def status_text():
        e = S.follow
        d = robot.data
        v = d.root_lin_vel_b[e]; w = d.root_ang_vel_b[e, 2]
        lines = [f"model {short}  mode {S.mode}  t={S.t:6.1f}s  robots {n}  following #{e}  speed {S.speed:.2f}x real time",
                 f"command  vx {S.cmd[e,0]:+.2f}  vy {S.cmd[e,1]:+.2f}  wz {S.cmd[e,2]:+.2f}",
                 f"actual   vx {v[0]:+.2f}  vy {v[1]:+.2f}  wz {w:+.2f}   height {d.root_pos_w[e,2]:.2f} m",
                 f"tracking score: last 3 s {S.score_ema[e]:.2f}   since reset {(S.score_sum[e]/S.score_cnt[e].clamp(min=1)):.2f}   falls {int(S.falls[e])}",
                 f"GRAM alpha {S.alpha[e]:.2f} (1=trusts its estimate, 0=falls back to robust)  uncertainty {S.unc[e]:.3f}  |est-true latent| {S.lat_err[e]:.2f}",
                 f"payload {S.mass[e]:g} kg  friction x{S.fric[e]:g}  const force {S.cforce[e].tolist()}  nofall {bool(S.nofall[e])}",
                 "faults: " + (", ".join(faults_of(e)) or "none")]
        if n > 1:
            for k in range(n):
                if k != e:
                    lines.append(f"  robot #{k}: faults " + (", ".join(faults_of(k)) or "none") + f"  score {S.score_ema[k]:.2f}")
        return "\n".join(lines)

    def overlay(img):
        img = np.ascontiguousarray(img[..., :3])
        z = W / 1280.0                                   # scale all overlay sizes with the frame width
        e = S.follow
        d = robot.data
        txt = [f"{short} | mode {S.mode} | {S.scen}", f"t = {S.t:5.1f} s",
               f"cmd   vx {S.cmd[e,0]:+.2f} vy {S.cmd[e,1]:+.2f} wz {S.cmd[e,2]:+.2f}",
               f"actual vx {d.root_lin_vel_b[e,0]:+.2f} vy {d.root_lin_vel_b[e,1]:+.2f} wz {d.root_ang_vel_b[e,2]:+.2f}",
               f"score(3s) {S.score_ema[e]:.2f}  alpha {S.alpha[e]:.2f}  falls {int(S.falls[e])}"]
        extra = []
        if S.mass[e] != 0: extra.append(f"payload {S.mass[e]:g}kg")
        if S.fric[e] != 1: extra.append(f"friction x{S.fric[e]:g}")
        if S.cforce[e].abs().sum() > 0: extra.append(f"force {[round(x) for x in S.cforce[e].tolist()]}N")
        if S.t < S.push_until[e]: extra.append("PUSH")
        if extra: txt.append(" ".join(extra))
        ov = img.copy()
        cv2.rectangle(ov, (0, 0), (int(560 * z), int((28 + 26 * len(txt)) * z)), (0, 0, 0), -1)
        img = cv2.addWeighted(ov, 0.5, img, 0.5, 0)
        for k, s in enumerate(txt):
            cv2.putText(img, s, (10, int((26 + 26 * k) * z)), cv2.FONT_HERSHEY_SIMPLEX, 0.62 * z, (255, 255, 255), 1, cv2.LINE_AA)
        # fault map: rows FL FR RL RR, columns hip thigh calf wheel
        x0, y0, cw, ch = W - int(270 * z), H - int(150 * z), int(62 * z), int(28 * z)
        cv2.rectangle(img, (x0 - int(50 * z), y0 - int(30 * z)), (W - 6, H - 8), (0, 0, 0), -1)
        for c_, kd in enumerate(KINDS):
            cv2.putText(img, kd, (x0 + c_ * cw + 4, y0 - int(10 * z)), cv2.FONT_HERSHEY_SIMPLEX, 0.45 * z, (230, 230, 230), 1, cv2.LINE_AA)
        for r_, lg in enumerate(LEGS):
            cv2.putText(img, lg, (x0 - int(44 * z), y0 + r_ * ch + int(20 * z)), cv2.FONT_HERSHEY_SIMPLEX, 0.5 * z, (230, 230, 230), 1, cv2.LINE_AA)
            for c_, kd in enumerate(KINDS):
                nm = f"{lg}_{kd}"
                if nm not in names:
                    continue
                i = names.index(nm)
                col = (60, 170, 60)
                if S.lock[e, i]: col = (40, 90, 230)
                elif S.scale[e, i] == 0: col = (220, 40, 40)
                elif S.scale[e, i] < 1: col = (240, 150, 30)
                cv2.rectangle(img, (x0 + c_ * cw, y0 + r_ * ch), (x0 + c_ * cw + cw - 4, y0 + r_ * ch + ch - 4), col, -1)
        cv2.putText(img, "green ok  red dead  orange weak  blue locked", (x0 - int(46 * z), H - 12), cv2.FONT_HERSHEY_SIMPLEX, 0.38 * z, (230, 230, 230), 1, cv2.LINE_AA)
        act = [b for b in S.banner if b[0] > S.t]
        for k, (_, s) in enumerate(act[-3:]):
            (tw, th), _ = cv2.getTextSize(s, cv2.FONT_HERSHEY_SIMPLEX, 0.8 * z, 2)
            y = H // 2 - int((120 - 36 * k) * z)
            cv2.rectangle(img, (W // 2 - tw // 2 - 8, y - th - 8), (W // 2 + tw // 2 + 8, y + 8), (200, 30, 30), -1)
            cv2.putText(img, s, (W // 2 - tw // 2, y), cv2.FONT_HERSHEY_SIMPLEX, 0.8 * z, (255, 255, 255), 2, cv2.LINE_AA)
        return img

    def start_writer(path):
        import imageio
        os.makedirs(os.path.dirname(path), exist_ok=True)
        print("[PLAY] recording ->", path, flush=True)
        return (imageio.get_writer(path, fps=fps, codec="libx264", quality=7, macro_block_size=8), path)

    # ------------------------------------------------------------ input channels
    q = queue.Queue()
    shared = {"lock": threading.Lock(), "jpg": None, "k": 0, "state": "starting..."}
    interactive = args.record is None
    ctl = args.ctl or os.path.join(args.play_dir, "ctl.txt")
    state_file = os.path.join(args.play_dir, "state.txt")
    if interactive:
        open(ctl, "w").close()
        ctl_pos = [0]
        if args.port:
            start_web(args.port, q, shared)
        if sys.stdin is not None and sys.stdin.isatty():
            def _stdin():
                for ln in sys.stdin:
                    q.put(("stdin", ln))
            threading.Thread(target=_stdin, daemon=True).start()
        print(f"[PLAY] control file: {ctl}   state file: {state_file}", flush=True)
    kb_sub = None
    ui_label = None
    if args.gui:
        try:
            import carb
            import omni.appwindow
            KEYMAP = {"UP": "dvx 0.25", "DOWN": "dvx -0.25", "LEFT": "dvy 0.2", "RIGHT": "dvy -0.2", "Z": "dwz 0.3", "X": "dwz -0.3",
                      "S": "cmd 0 0 0", "K": "killrand 1", "H": "heal", "R": "reset", "F": "flip", "P": "push y 150",
                      "O": "push -y 250", "M": "nextmode", "N": "togglenofall", "KEY_1": "follow 0", "KEY_2": "follow 1",
                      "KEY_3": "follow 2", "KEY_4": "follow 3"}

            def _kb(ev, *a_):
                if ev.type == carb.input.KeyboardEventType.KEY_PRESS and ev.input.name in KEYMAP:
                    q.put(("key", KEYMAP[ev.input.name]))
                return True
            kb_sub = carb.input.acquire_input_interface().subscribe_to_keyboard_events(
                omni.appwindow.get_default_app_window().get_keyboard(), _kb)
            print("[PLAY] keyboard: arrows = forward/back/left/right, Z/X = turn, S stop, K kill random, H heal, "
                  "R reset, F flip, P/O push, M mode, N nofall, 1-4 follow", flush=True)
        except Exception as ex:
            print("[PLAY] keyboard not available:", ex, flush=True)
        try:
            import omni.ui as ui
            ui_win = ui.Window("W-Play status", width=640, height=250)
            ui_win.position_x, ui_win.position_y = 130, 600    # over the content browser, not the 3D view
            with ui_win.frame:
                ui_label = ui.Label("", word_wrap=True, style={"font_size": 16})
        except Exception as ex:
            print("[PLAY] status window not available:", ex, flush=True)

    def key_cmd(c):
        e = S.follow
        if c.startswith("dvx") or c.startswith("dvy") or c.startswith("dwz"):
            k = {"dvx": 0, "dvy": 1, "dwz": 2}[c[:3]]
            v = S.cmd[e].tolist(); v[k] = round(v[k] + float(c.split()[1]), 2)
            return f"cmd {v[0]} {v[1]} {v[2]}"
        if c == "nextmode":
            return "mode " + {"gram": "zero", "zero": "full", "full": "gram"}[S.mode]
        if c == "togglenofall":
            return "nofall " + ("off" if bool(S.nofall[e]) else "on")
        return c

    def poll_inputs():
        if not interactive:
            return
        try:
            with open(ctl, "r", encoding="utf-8") as f:
                f.seek(ctl_pos[0]); data = f.read(); ctl_pos[0] = f.tell()
            for ln in data.splitlines():
                q.put(("file", ln))
        except FileNotFoundError:
            pass
        while not q.empty():
            src, ln = q.get()
            if src == "key":
                ln = key_cmd(ln)
            r = run_cmd(ln, src)
            print(f"[PLAY] <{src}> {ln.strip()} -> {r if not r.startswith('ok') else 'ok'}", flush=True)
            if ln.strip().split()[:1] in (["status"], ["help"]) or not r.startswith("ok"):
                print(r if not r.startswith("ok") else status_text(), flush=True)

    # ------------------------------------------------------------ episode loop
    zero_mask = torch.zeros((n, 1), device=dev)
    ar = torch.arange(n, device=dev)

    def full_reset():
        S.cmd.zero_(); S.scale.fill_(1.0); S.lock.zero_(); S.lock_dirty = True
        S.cforce.zero_(); S.pforce.zero_(); S.push_until.zero_(); S.nofall.zero_(); S.banner = []
        set_mass(list(range(n)), 0.0); set_fric(list(range(n)), 1.0)
        S.mode = args.latent_mode; S.t = 0.0
        S.rbuf.fill_(float("nan")); S.ri = 0; S.score_ema.zero_(); S.score_sum.zero_(); S.score_cnt.zero_(); S.falls.zero_()
        random.seed(args.seed)
        obs, _ = env.reset()
        apply_locks(); S.lock_dirty = False
        env._set_context(); S.ctx_dirty = False
        obs = runner.obs_normalizer(obs).to(dev)
        oh = torch.zeros((n, runner.obs_history_length, obs.shape[1]), device=dev)
        oh = runner._update_observation_history(oh, obs, ar)
        return obs, oh

    def step(obs, oh, ctx):
        legs._effort_scale[:] = S.scale[:, :nl]
        if wheels is not None:
            wheels._effort_scale[:] = S.scale[:, nl:]
        F = heading_to_world(S.cforce, yaw_of()) + S.pforce * (S.t < S.push_until).float()[:, None]
        robot.permanent_wrench_composer.set_forces_and_torques(forces=F.unsqueeze(1), torques=torch.zeros_like(F).unsqueeze(1),
                                                               body_ids=base_id, is_global=True)
        unc = ac.calculate_uncertainty_metric(oh)
        if S.mode == "gram":
            a = ac.act_inference(obs, ctx, oh, unc, deterministic=True)
        else:
            lat = ac.encode_context(ctx)
            if S.mode == "zero":
                lat = torch.zeros_like(lat)
            ac.update_distribution(obs, lat, zero_mask)
            a = ac.action_mean
        if ac.history_epinet:
            lb, _, _, alpha = ac.calculate_epinet_metrics(oh)
            S.alpha = alpha.reshape(n, -1).mean(-1)
            _, lbase, _ = ac.encode_history_epinet(oh)
            S.lat_err = (lbase - ac.encode_context(ctx)).norm(dim=-1)
        S.unc = unc
        obs, rew, dones, _ = env.step(a)
        S.force_reset[:] = False
        obs = runner.obs_normalizer(obs).to(dev)
        rid = u.reset_buf.nonzero(as_tuple=False).squeeze(-1)
        oh = runner._update_observation_history(oh, obs, rid)
        if len(rid):
            S.falls[rid] += u.termination_manager.terminated[rid].long()
            S.score_sum[rid] = 0; S.score_cnt[rid] = 0
            if S.lock[rid].any():                 # re-grab locked joints at the new (reset) angle
                S.q0[rid] = robot.data.joint_pos[rid][:, act_j]
                S.lock_dirty = True
        d = robot.data
        r = (torch.exp(-((S.cmd[:, :2] - d.root_lin_vel_b[:, :2]) ** 2).sum(-1) / 0.25)
             + 0.5 * torch.exp(-(S.cmd[:, 2] - d.root_ang_vel_b[:, 2]) ** 2 / 0.25)) / 1.5
        S.rbuf[:, S.ri % 150] = r; S.ri += 1
        S.score_ema = torch.nanmean(S.rbuf, dim=1)
        S.score_sum += r; S.score_cnt += 1
        S.t += dt
        return obs, oh

    def frame():
        return overlay(u.render())

    def publish(img, k):
        ok, jpg = cv2.imencode(".jpg", cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 65])
        with shared["lock"]:
            shared["jpg"], shared["k"] = jpg.tobytes(), k

    with torch.inference_mode():
        if not args.gui:
            for _ in range(5):      # renderer warm-up (first frames are often empty)
                u.render()
        if not interactive:
            scen = parse_scenarios(args.record)
            if args.only:
                keep = set(args.only.split(","))
                scen = [s for s in scen if s["name"] in keep]
            out_dir = args.out_dir or os.path.join(args.play_dir, "videos")
            os.makedirs(out_dir, exist_ok=True)
            for sc in scen:
                obs, oh = full_reset()
                S.scen = sc["name"]
                ev = list(sc["events"])
                path = os.path.join(out_dir, f"{short}_{sc['name']}_{args.latent_mode}.mp4")
                wr = start_writer(path)
                steps = int(round(sc["dur"] / dt))
                t0 = time.time()
                for k in range(steps):
                    while ev and ev[0][0] <= S.t + 1e-6:
                        r = run_cmd(ev.pop(0)[1])
                        if not r.startswith("ok"):
                            print("[PLAY] scenario command failed:", r, flush=True)
                    if S.lock_dirty:
                        apply_locks(); S.lock_dirty = False
                    if S.ctx_dirty:
                        env._set_context(); S.ctx_dirty = False
                    ctx = env.get_context().to(dev).clone()
                    if k == 0:
                        for _ in range(3):
                            u.render()
                    obs, oh = step(obs, oh, ctx)
                    if S.lock_dirty:
                        apply_locks(); S.lock_dirty = False
                    if k % every == 0:
                        wr[0].append_data(frame())
                wr[0].close()
                e = 0
                print(f"[PLAY] saved {path}  ({time.time()-t0:.0f}s wall)  final score(3s)={S.score_ema[e]:.2f} "
                      f"mean={S.score_sum[e]/S.score_cnt[e].clamp(min=1):.2f} falls={int(S.falls[e])} height={robot.data.root_pos_w[e,2]:.2f}",
                      flush=True)
        else:
            obs, oh = full_reset()
            S.scen = "interactive"
            for c in [x for x in args.startup.split(";") if x.strip()]:
                print("[PLAY] startup:", c, "->", run_cmd(c), flush=True)
            print("[PLAY] READY. Type commands here, in the web page, or with wctl.sh (help = list).", flush=True)
            k = 0
            last_status = 0.0; S.t_last = 0.0; S.last_prof = time.time()
            try:
                while not S.quit and app.is_running():
                    t_wall = time.time()
                    poll_inputs()
                    if S.lock_dirty:
                        apply_locks(); S.lock_dirty = False
                    if S.ctx_dirty:
                        env._set_context(); S.ctx_dirty = False
                    ctx = env.get_context().to(dev).clone()
                    t1 = time.time()
                    obs, oh = step(obs, oh, ctx)
                    S.prof[0] += time.time() - t1; S.prof[2] += 1
                    if S.lock_dirty:
                        apply_locks(); S.lock_dirty = False
                    need_frame = (args.port and not args.gui) or S.rec is not None
                    if need_frame and k % every == 0:
                        t1 = time.time()
                        img = frame()
                        S.prof[1] += time.time() - t1; S.prof[3] += 1
                        if args.port and not args.gui:
                            publish(img, k)
                        if S.rec is not None:
                            S.rec[0].append_data(img)
                    if time.time() - last_status > 0.5:
                        if time.time() - S.last_prof > 15 and S.prof[2]:
                            S.last_prof = time.time()
                            print(f"[PLAY] timing: control step {1000*S.prof[0]/S.prof[2]:.0f} ms, frame {1000*S.prof[1]/max(S.prof[3],1):.0f} ms, "
                                  f"speed {S.speed:.2f}x real time", flush=True)
                            S.prof = [0.0, 0.0, 0, 0]
                        S.speed = (S.t - S.t_last) / max(time.time() - last_status, 1e-3) if last_status else 0.0
                        S.t_last = S.t
                        last_status = time.time()
                        st = status_text()
                        shared["state"] = st
                        if ui_label is not None:
                            ui_label.text = st
                        with open(state_file, "w") as f:
                            f.write(st + "\n")
                    k += 1
                    if not args.fast:
                        rest = dt - (time.time() - t_wall)
                        if rest > 0:
                            time.sleep(rest)
            except KeyboardInterrupt:
                print("[PLAY] Ctrl+C: stopping", flush=True)
            if S.rec is not None:
                S.rec[0].close()
    if args.record is None:
        try:
            os.remove(pidf)
        except OSError:
            pass
    print("[PLAY] bye", flush=True)
    env.close()
    app.close()


if __name__ == "__main__":
    # an exception would leave Isaac Sim hanging (process never exits): print it and exit hard
    try:
        main()
    except BaseException as ex:  # noqa: B902
        import traceback
        if not isinstance(ex, SystemExit):
            traceback.print_exc()
        else:
            print(ex, flush=True)
        sys.stdout.flush(); sys.stderr.flush()
        os._exit(0 if isinstance(ex, SystemExit) and ex.code in (None, 0) else 1)
    sys.stdout.flush()
    os._exit(0)
