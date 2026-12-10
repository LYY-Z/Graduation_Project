"""12-10 S7.43 step 1: moe_eval_nt.py = moe_eval.py + a NaN trap (new file; moe_eval.py is not touched).
Usage: python make_moe_nantrap.py <moe_eval.py> <out moe_eval_nt.py>. Active only with W_NANTRAP=1.
After every env.step (and before the GRAM placeholder forward of the next step) it checks, per robot, whether each of these
is finite: the action a that was just applied (MoE output), the raw observation returned by the step, the reward, and the
sim state (root state, joint pos, joint vel, applied torque, body positions). For the first step where any robot turns
non-finite it prints which tensors and how many robots, and for up to 8 of those robots: dead actuators, alive flag, and
the last 5 steps before it of max |a| (legs / wheels), max |joint vel| (legs / wheels), max |applied torque| (legs /
wheels), |root lin vel|, |root ang vel|, base height. A [NT] summary line is printed every 50 steps (max |a|, max |joint
vel| legs / wheels over alive robots, robots with any |a| > 3). Prints are capped (first event + later events of new
robots at most 5 more lines).
"""
import sys

src, dst = sys.argv[1], sys.argv[2]
s = open(src).read()

old = '''                obs, rew, dones, ext_ = env.step(a)
                gstate["t"] = t + 1
'''
assert s.count(old) == 1, s.count(old)
new = old + '''                if E("W_NANTRAP", "0") == "1":   # 12-10 S7.43 NaN trap
                    d2_ = robot.data
                    if t == 0 or gstate.get("nt_seen") is None:
                        gstate["nt_seen"] = torch.zeros(n, dtype=torch.bool, device=dev); gstate["nt_hist"] = []; gstate["nt_ev"] = 0
                    tens_ = {"action": a, "obs": obs, "reward": rew.reshape(n, 1), "root_state": d2_.root_state_w,
                             "joint_pos": d2_.joint_pos, "joint_vel": d2_.joint_vel, "applied_torque": d2_.applied_torque,
                             "body_pos": body_pos().reshape(n, -1)}
                    bad_ = {k_: ~torch.isfinite(v_.reshape(n, -1).float()).all(-1) for k_, v_ in tens_.items()}
                    anyb_ = torch.stack(list(bad_.values())).any(0)
                    newb_ = anyb_ & ~gstate["nt_seen"]
                    if newb_.any() and gstate["nt_ev"] < 6:
                        gstate["nt_ev"] += 1
                        ids_ = newb_.nonzero().flatten()
                        print(f"[NT] {mode} FIRST NON-FINITE at step t={t} (onset {onset}): {len(ids_)} robots; per tensor (among them): "
                              + ", ".join(f"{k_} {int((b_ & newb_).sum())}" for k_, b_ in bad_.items()), flush=True)
                        for e_ in ids_[:8].tolist():
                            dd_ = MASK[e_].nonzero().flatten().tolist() if MASK is not None else []
                            print(f"[NT]   robot {e_}: dead {dd_} alive {float(alive[e_]):.0f}; last steps (old -> new):", flush=True)
                            for h_ in gstate["nt_hist"][-5:]:
                                print(f"[NT]     t={h_['t']}: max|a| legs {h_['a'][e_, :12].abs().max():.2f} wheels {h_['a'][e_, 12:].abs().max():.2f}"
                                      f" | max|qd| legs {h_['qd'][e_, :12].abs().max():.1f} wheels {h_['qd'][e_, 12:].abs().max():.1f}"
                                      f" | max|tau| legs {h_['tau'][e_, :12].abs().max():.1f} wheels {h_['tau'][e_, 12:].abs().max():.1f}"
                                      f" | |v| {h_['v'][e_].norm():.2f} |w| {h_['w'][e_].norm():.2f} h {h_['h'][e_]:.3f}", flush=True)
                    gstate["nt_seen"] |= anyb_
                    jv_ = d2_.joint_vel
                    gstate["nt_hist"] = (gstate["nt_hist"] + [{"t": t, "a": a.detach().float().cpu(),
                        "qd": torch.cat([jv_[:, leg_j], jv_[:, wheel_j]], -1).float().cpu(),
                        "tau": torch.cat([d2_.applied_torque[:, leg_j], d2_.applied_torque[:, wheel_j]], -1).float().cpu(),
                        "v": d2_.root_lin_vel_b.float().cpu(), "w": d2_.root_ang_vel_b.float().cpu(),
                        "h": (d2_.root_pos_w[:, 2] - u.scene.env_origins[:, 2]).float().cpu()}])[-6:]
                    if t % 50 == 0:
                        al_ = alive > 0
                        aa_ = a[al_].abs(); qq_ = jv_[al_]
                        print(f"[NT] {mode} t={t}: alive {int(al_.sum())}; max|a| {aa_.max().item() if aa_.numel() else 0:.2f} mean|a| {aa_.mean().item() if aa_.numel() else 0:.2f}"
                              f"; robots with any |a| > 3: {int((aa_ > 3).any(-1).sum()) if aa_.numel() else 0}"
                              f"; max|qd| legs {qq_[:, leg_j].abs().max().item() if qq_.numel() else 0:.1f} wheels {qq_[:, wheel_j].abs().max().item() if qq_.numel() else 0:.1f}"
                              f"; non-finite so far {int(gstate['nt_seen'].sum())}", flush=True)
'''
s = s.replace(old, new)
open(dst, "w").write(s)
print("wrote", dst)
