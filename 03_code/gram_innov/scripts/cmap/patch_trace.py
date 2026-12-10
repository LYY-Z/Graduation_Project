# -*- coding: utf-8 -*-
"""12-10 S7.35: default-off W_TRACE=<path.npz> in the eval tree's ca_eval.py (backup .bak_1210trace). First mode only, every
step t (post-step state; the action is the one sent at t), all n robots, saved at t = T-1:
  h (base height above env origin), rp (roll, pitch from projected gravity, rad), wz (yaw rate, body), v (base lin vel x, y, body),
  cmd (command vx, vy, wz), q / dq / tau (16 actuators in actuator order hip x4, thigh x4, calf x4, wheel x4; legs FL FR RL RR),
  act (16 policy actions as sent), fz (wheel normal force, net_forces_w z, legs FL FR RL RR), cont (13 body-contact flags:
  head bodies (Head_*), hip x4, thigh x4, calf x4; names in cont_bodies; max-over-history |F| > 1 N as the eval's illegal-contact rule), feet (wheel centres minus base
  position, heading frame x / y, 4 legs), com (whole-body CoM minus base position, heading frame x / y), wl (alive and not reset),
  term (terminated this step). fp16 except wl / term (uint8)."""
import shutil, sys

F = sys.argv[1] if len(sys.argv) > 1 else "code/gram_w/source/ca_eval.py"
s = open(F, encoding="utf-8").read()
assert "W_TRACE" not in s
A1 = '    DUMP = E("W_DUMP", ""); DUMP_PRE = int(E("W_DUMP_PRE", "100")); DUMP_POST = int(E("W_DUMP_POST", "60"))\n'
B1 = A1 + '    TRACE = E("W_TRACE", "")   # 12-10 §7.35 per-step trace (first mode), default off\n'
A2 = '                if os.environ.get("W_BEHAV", "0") == "1" and t >= 400:   # 12-08 §6.12: 8-20 s, weighted by upright & alive\n'
B2 = '''                if TRACE and mode == modes[0]:   # 12-10 §7.35 per-step trace
                    if t == 0:
                        _fb = lambda p: [sensor.find_bodies(p)[0][0] for p in p]
                        _tri = torch.tensor(list(sensor.find_bodies("Head_.*")[0]) + _fb([f"{L}_hip" for L in LEGS]) + _fb([f"{L}_thigh" for L in LEGS])
                                            + _fb([f"{L}_calf" for L in LEGS]), device=dev)
                        print("[TRACE] contact bodies", [sensor.body_names[i] for i in _tri.tolist()], "| head bodies", sensor.find_bodies("Head_.*")[1],
                              "| actuators", names, "| feet", [robot.body_names[i] for i in bid_feet.tolist()], flush=True)
                        _TW = dict(h=1, rp=2, wz=1, v=2, cmd=3, q=nact, dq=nact, tau=nact, act=a.shape[-1], fz=4, cont=len(_tri), feet=8, com=2)
                        TRd = {k: torch.zeros((n, T, w_), dtype=torch.float16, device=dev) for k, w_ in _TW.items()}
                        TRd["wl"] = torch.zeros((n, T), dtype=torch.uint8, device=dev); TRd["term"] = torch.zeros((n, T), dtype=torch.uint8, device=dev)
                        _tms = robot.data.default_mass.to(dev)
                    _d = robot.data; _g = _d.projected_gravity_b
                    TRd["h"][:, t, 0] = (_d.root_pos_w[:, 2] - u.scene.env_origins[:, 2]).half()
                    TRd["rp"][:, t] = torch.stack([torch.atan2(_g[:, 1], -_g[:, 2]), torch.atan2(-_g[:, 0], -_g[:, 2])], -1).half()
                    TRd["wz"][:, t, 0] = _d.root_ang_vel_b[:, 2].half(); TRd["v"][:, t] = _d.root_lin_vel_b[:, :2].half()
                    TRd["cmd"][:, t] = cmd_term.get_command("base_velocity")[:, :3].half()
                    TRd["q"][:, t] = _d.joint_pos[:, act_j].half(); TRd["dq"][:, t] = _d.joint_vel[:, act_j].half()
                    TRd["tau"][:, t] = _d.applied_torque[:, act_j].half(); TRd["act"][:, t] = a.half()
                    TRd["fz"][:, t] = sensor.data.net_forces_w[:, foot_ids, 2].half()
                    TRd["cont"][:, t] = (sensor.data.net_forces_w_history.norm(dim=-1).max(dim=1)[0][:, _tri] > 1.0).half()
                    _bp = body_pos(); _r = _d.root_pos_w
                    _qw, _qx, _qy, _qz = _d.root_quat_w.unbind(-1); _yw = torch.atan2(2 * (_qw * _qz + _qx * _qy), 1 - 2 * (_qy * _qy + _qz * _qz))
                    _c, _s = torch.cos(_yw)[:, None], torch.sin(_yw)[:, None]
                    _fp = _bp[:, bid_feet, :2] - _r[:, None, :2]
                    TRd["feet"][:, t] = torch.stack([_c * _fp[..., 0] + _s * _fp[..., 1], -_s * _fp[..., 0] + _c * _fp[..., 1]], -1).reshape(n, 8).half()
                    _cm = (_bp * _tms[..., None]).sum(1) / _tms.sum(-1)[:, None] - _r
                    TRd["com"][:, t] = torch.stack([_c[:, 0] * _cm[:, 0] + _s[:, 0] * _cm[:, 1], -_s[:, 0] * _cm[:, 0] + _c[:, 0] * _cm[:, 1]], -1).half()
                    TRd["wl"][:, t] = (wl > 0).to(torch.uint8); TRd["term"][:, t] = (term > 0).to(torch.uint8)
                    if t == T - 1:
                        _hl = (~MASK).to(torch.uint8).cpu().numpy() if MASK is not None else np.ones((n, nact), dtype=np.uint8)
                        np.savez_compressed(TRACE, **{k: v_.cpu().numpy() for k, v_ in TRd.items()}, health=_hl, onset=onset, step_dt=u.step_dt,
                                            actuators=np.array(names), feet_bodies=np.array([robot.body_names[i] for i in bid_feet.tolist()]),
                                            cont_bodies=np.array([sensor.body_names[i] for i in _tri.tolist()]))
                        print(f"[TRACE] saved {TRACE}: {n} robots x {T} steps", flush=True)
''' + A2
assert s.count(A1) == 1 and s.count(A2) == 1
s = s.replace(A1, B1).replace(A2, B2)
if len(sys.argv) > 2 and sys.argv[2] == "write":
    shutil.copy(F, F + ".bak_1210trace"); open(F, "w", encoding="utf-8").write(s); print("patched", F)
else:
    open(sys.argv[3] if len(sys.argv) > 3 else F + ".trace_new", "w", encoding="utf-8").write(s); print("dry run")
