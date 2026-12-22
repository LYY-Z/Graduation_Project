"""Video recording hooks for the COPY tree tmp/g35/video/gram_w_vid (2026-12-22). Not part of the evaluation code tree.
VidTraj  (W_VIDTRAJ=<path.npz>): passive recorder inside the normal evaluation loop of ca_eval.py. Stores, for the robots of the fault groups
         listed in W_VIDGRP, the state at the
         top of every control step: base position (relative to the env origin), base quaternion, 16 joint positions, body-frame
         velocity, yaw rate, command, alive flag. It reads only; the simulation, the fault injection and the metrics are untouched.
replay   (W_VIDREPLAY=<clips.json>): kinematic playback of stored trajectories in a 1-robot scene with off-screen rendering
         (--enable_cameras, render_mode rgb_array). No policy, no physics stepping: each frame writes the stored base pose and joint
         positions, renders 1280x720 and pipes the frame to ffmpeg (50 fps, libx264 crf 14, no text). Dead-motor links are painted
         red from the fault onset on."""
import json
import os
import subprocess

import numpy as np
import torch

W, H = (int(x) for x in os.environ.get("W_VID_RES", "1280x720").split("x"))


class VidTraj:
    """W_VIDGRP = "g1,g2,..." fault-group indices (positions in the W_DMASK grp list) whose robots are stored (all robots of
    these groups). For ALL robots the reset state, the command and the start-up draws are stored once (pairing check)."""

    def __init__(self, path, u, robot, cmd_term, MASK, fgrp, names, onset, T, dev):
        self.path, self.u, self.robot, self.cmd_term, self.T, self.dev = path, u, robot, cmd_term, T, dev
        self.MASK, self.fgrp, self.names, self.onset = MASK, fgrp, names, onset
        self.grp = [int(x) for x in os.environ.get("W_VIDGRP", "").split(",") if x != ""]
        self.ids = None

    def step(self, t, alive):
        d = self.robot.data
        c = self.cmd_term.get_command("base_velocity")
        if t == 0:
            sel = torch.zeros(len(c), dtype=torch.bool, device=self.fgrp.device)
            for g in self.grp:
                sel |= self.fgrp == g
            self.ids = sel.nonzero().flatten().to(self.dev)
            K, T, nj = len(self.ids), self.T, d.joint_pos.shape[1]
            z = lambda *s, dt=torch.float32: torch.zeros(s, device=self.dev, dtype=dt)
            self.b = {"pos": z(T, K, 3), "quat": z(T, K, 4), "jpos": z(T, K, nj), "vb": z(T, K, 3), "wz": z(T, K), "cmd": z(T, K, 3),
                      "alive": z(T, K, dt=torch.bool)}
            self.init = {"cmd0": c[:, :3].clone(), "pos0": (d.root_pos_w - self.u.scene.env_origins).clone(), "quat0": d.root_quat_w.clone(),
                         "jpos0": d.joint_pos.clone(), "jvel0": d.joint_vel.clone(), "vel0": d.root_lin_vel_w.clone()}
            try:   # start-up draws (before the fault onset the effort scale is the healthy strength draw)
                a = self.robot.actuators
                self.init["strength"] = torch.cat([a["base_legs"]._effort_scale] + ([a["wheels"]._effort_scale] if "wheels" in a else []), -1).clone()
                self.init["offset"] = self.u.action_manager.get_term("joint_pos")._action_shift.clone()
                v = self.robot.root_physx_view
                self.init["mass"] = v.get_masses().sum(-1).clone(); self.init["material"] = v.get_material_properties().reshape(len(c), -1).clone()
            except Exception as e:
                print("[VID] start-up draws not stored:", repr(e), flush=True)
            print(f"[VID] trajectory recorder: groups {self.grp} -> {K} of {len(c)} robots -> {self.path}", flush=True)
        i, b = self.ids, self.b
        b["pos"][t] = d.root_pos_w[i] - self.u.scene.env_origins[i]; b["quat"][t] = d.root_quat_w[i]; b["jpos"][t] = d.joint_pos[i]
        b["vb"][t] = d.root_lin_vel_b[i]; b["wz"][t] = d.root_ang_vel_b[i, 2]; b["cmd"][t] = c[i, :3]; b["alive"][t] = alive[i] > 0
        if t == self.T - 1:
            os.makedirs(os.path.dirname(self.path), exist_ok=True)
            np.savez_compressed(self.path, ids=self.ids.cpu().numpy(), fgrp=self.fgrp.cpu().numpy(),
                                mask=self.MASK.cpu().numpy() if self.MASK is not None else np.zeros((0, 16), bool),
                                act_names=np.array(self.names), joint_names=np.array(self.robot.joint_names), onset=self.onset,
                                **{k: v.cpu().numpy() for k, v in b.items()}, **{k: v.cpu().numpy() for k, v in self.init.items()})
            print("[VID] trajectories saved", self.path, flush=True)


def prep_cfg(env_cfg):
    import isaaclab.sim as sim_utils
    env_cfg.viewer.resolution = (W, H)
    env_cfg.viewer.eye, env_cfg.viewer.lookat = (-2.0, 1.5, 1.7), (0.0, 0.0, 0.25)
    env_cfg.commands.base_velocity.debug_vis = False
    col = tuple(float(x) for x in os.environ.get("W_VID_GROUND", "0.30,0.36,0.42").split(","))
    env_cfg.scene.terrain.visual_material = sim_utils.PreviewSurfaceCfg(diffuse_color=col)   # plane: the importer passes diffuse_color to the grid ground


def replay(u, robot, spec_path):
    import isaaclab.sim as sim_utils
    import omni.usd
    from pxr import UsdShade
    S = json.load(open(spec_path))
    dev = robot.data.joint_pos.device
    org = u.scene.env_origins[0].clone()
    stage = omni.usd.get_context().get_stage()
    rp = stage.GetPrimAtPath("/World/envs/env_0/Robot")
    print("[VID] robot prim children:", [c.GetName() for c in rp.GetChildren()], flush=True)
    mc = sim_utils.PreviewSurfaceCfg(diffuse_color=(0.690, 0.227, 0.180), emissive_color=(0.35, 0.06, 0.04), roughness=0.6)
    mc.func("/World/Looks/vidDead", mc)
    jn_art = list(robot.joint_names)
    zero6 = torch.zeros((1, 6), device=dev); zj = torch.zeros((1, len(jn_art)), device=dev)
    mode = S.get("paint", "material")

    def link_path(jn):      # FL_hip_joint -> link FL_hip (the child link of the joint: motor housing / thigh / calf / wheel)
        L, k = jn.split("_")[0], jn.split("_")[1]
        return f"/World/envs/env_0/Robot/{L}_{k}"

    pm = {"mode": S.get("paint", "visuals")}

    def paint(names, on):
        for jn in names:
            p = link_path(jn); m = pm["mode"]
            try:
                if m == "link":
                    tg = [stage.GetPrimAtPath(p)]
                else:
                    tg = [stage.GetPrimAtPath(p + "/visuals")]
                    if m == "uninst" and on and tg[0].IsInstanceable():
                        tg[0].SetInstanceable(False)
                for pr in tg:
                    if not pr.IsValid():
                        print("[VID] paint: no prim", p, m, flush=True); continue
                    if on:
                        UsdShade.MaterialBindingAPI.Apply(pr).Bind(UsdShade.Material(stage.GetPrimAtPath("/World/Looks/vidDead")),
                                                                   bindingStrength=UsdShade.Tokens.strongerThanDescendants)
                    else:
                        UsdShade.MaterialBindingAPI(pr).UnbindAllBindings()
            except Exception as e:
                print("[VID] paint failed", p, on, repr(e), flush=True)

    if S.get("debug", False):
        for pr in stage.Traverse():
            ps = str(pr.GetPath())
            if ps.startswith("/World/envs/env_0/Robot/FL_hip") or ps.count("/") <= 3:
                print("[VID] prim", ps, pr.GetTypeName(), "inst" if pr.IsInstanceable() else "", flush=True)

    def put(p, q, j):
        robot.write_root_pose_to_sim(torch.cat([org + p, q])[None]); robot.write_root_velocity_to_sim(zero6)
        robot.write_joint_state_to_sim(j[None], zj)
        u.sim.forward()

    info = []; first = True
    for c in S["clips"]:
        z = np.load(c["traj"]); ids = z["ids"].tolist(); k = ids.index(c["env"])
        assert list(z["joint_names"]) == jn_art, "joint order differs"
        pos = torch.tensor(z["pos"][:, k], device=dev); quat = torch.tensor(z["quat"][:, k], device=dev); jpos = torch.tensor(z["jpos"][:, k], device=dev)
        al = z["alive"][:, k]; last = int(np.nonzero(al)[0].max()); onset = int(z["onset"])
        t0, t1 = int(c["t0"]), int(c["t1"]); dead = c.get("dead", []); off = torch.tensor(c.get("cam", [-2.0, 1.5, 1.45]), device=dev)
        os.makedirs(os.path.dirname(c["out"]), exist_ok=True)
        ff = subprocess.Popen(["/usr/bin/ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "50",
                               "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-pix_fmt", "yuv420p", c["out"]], stdin=subprocess.PIPE)
        paint([n for n in jn_art if "_joint" in n], False) if first and S.get("unbind_all_first", False) else None
        painted = False; pm["mode"] = c.get("paint", S.get("paint", "visuals"))
        tgt = pos[min(t0, last)].clone(); tgt[2] = 0.25
        nwarm = 80 if first else 10
        import time
        tw = time.time(); nf = 0
        for t in list(range(t0 - nwarm, t0)) + list(range(t0, t1)):
            ts = min(max(t, t0), last)
            if dead and not painted and t >= onset and t >= t0:
                paint(dead, True); painted = True
            put(pos[ts], quat[ts], jpos[ts])
            g = pos[ts].clone(); g[2] = 0.25
            tgt = tgt + (0.15 if t >= t0 else 1.0) * (g - tgt)
            ct = org + tgt
            u.sim.set_camera_view(eye=(ct + off).tolist(), target=ct.tolist())
            img = u.render()
            if t >= t0:
                a = np.ascontiguousarray(np.asarray(img)[:, :, :3], dtype=np.uint8)
                assert a.shape == (H, W, 3), a.shape
                ff.stdin.write(a.tobytes()); nf += 1
                if t in c.get("png", []):
                    import imageio
                    imageio.imwrite(c["out"][:-4] + f"_t{t:04d}.png", a)
        ff.stdin.close(); rc = ff.wait()
        if painted:
            paint(dead, False)
        first = False
        info.append({"name": c["name"], "frames": nf, "ffmpeg_rc": rc, "sec": round(time.time() - tw, 1), "last_alive": last})
        print("[VID] clip done", info[-1], flush=True)
    return info
