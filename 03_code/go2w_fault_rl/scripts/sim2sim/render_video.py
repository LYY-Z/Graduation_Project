"""Three-panel MuJoCo replay video in the layout of the Isaac Lab defence video (V1): kinematic replay, no physics.

usage: python render_video.py <traj.npz> <pick.json> <go2w_description_base.usd> <asset_dir> <out_dir> [--test]
  traj.npz  from record_episode.py;  asset_dir: scratch directory for the meshes (outside the repository).
The visual meshes are those of the training USD (go2w_description from robot_lab, Apache-2.0; original description by
Unitree). Layout, camera and captions follow the Isaac Lab clip: 960x640 panels cropped from 1280x720, 40 px gaps,
30 fps, seconds 3-15 plus a 2 s hold, camera offset (-1.7, 1.3, 1.25) m, dead-motor links in red from 5 s."""
import json
import os
import sys
import xml.etree.ElementTree as ET

import imageio
import mujoco
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from run_eval import parse_classes

HERE = os.path.dirname(os.path.abspath(__file__))
NETS = ("phc", "msym", "lsc")
LEGS, TYPES = ("FL", "FR", "RL", "RR"), ("hip", "thigh", "calf", "foot")
RED_TEXT, DEAD_RGBA = (176, 58, 46), (0.78, 0.22, 0.15, 1.0)
W, H, T0, T1, ONSET = 1280, 720, 150, 750, 250
CAM_OFF = np.array([-1.7, 1.3, 1.25])
LIGHT_DIR = np.array([-0.25, 0.3, -1.0])
OUT_TXT = dict(ok="行驶成功", slow="速度不达标", fall="未保持直立")


def export_meshes(usd, asset_dir):
    """one OBJ per (link, material) of the visual meshes, in the link frame; returns [(link, file, rgb)]."""
    from pxr import Usd, UsdGeom, UsdShade
    stage = Usd.Stage.Open(usd)
    cache = UsdGeom.XformCache()
    os.makedirs(asset_dir, exist_ok=True)

    def colour(prim):
        mat = UsdShade.MaterialBindingAPI(prim).ComputeBoundMaterial()[0]
        if mat:
            for c in Usd.PrimRange(mat.GetPrim(), Usd.TraverseInstanceProxies()):
                sh = UsdShade.Shader(c)
                if sh:
                    for i in sh.GetInputs():
                        v = i.Get()
                        if "diffuse" in i.GetBaseName().lower() and v is not None and hasattr(v, "__len__"):
                            return tuple(float(x) for x in v)[:3]
        return (0.8, 0.8, 0.8)

    out = []
    for p in Usd.PrimRange(stage.GetPrimAtPath("/go2w_description"), Usd.TraverseInstanceProxies()):
        parts = str(p.GetPath()).split("/")
        if not p.IsA(UsdGeom.Mesh) or "visuals" not in parts:
            continue
        link = parts[2]
        mesh = UsdGeom.Mesh(p)
        M = cache.GetLocalToWorldTransform(p) * cache.GetLocalToWorldTransform(
            stage.GetPrimAtPath(f"/go2w_description/{link}")).GetInverse()
        M = np.array(M)                                     # row-vector convention
        pts = np.array(mesh.GetPointsAttr().Get()) @ M[:3, :3] + M[3, :3]
        counts, idx = np.array(mesh.GetFaceVertexCountsAttr().Get()), np.array(mesh.GetFaceVertexIndicesAttr().Get())
        start = np.concatenate([[0], np.cumsum(counts)])
        subsets = UsdGeom.Subset.GetAllGeomSubsets(UsdGeom.Imageable(p))
        groups = [(np.array(s.GetIndicesAttr().Get()), colour(s.GetPrim())) for s in subsets] or [
            (np.arange(len(counts)), colour(p))]
        for k, (faces, rgb) in enumerate(groups):
            tri = [(idx[start[f]], idx[start[f] + j], idx[start[f] + j + 1]) for f in faces for j in range(1, counts[f] - 1)]
            tri = np.array(tri)
            used, inv = np.unique(tri, return_inverse=True)
            name = f"{link}_{k}"
            with open(os.path.join(asset_dir, name + ".obj"), "w") as f:
                f.writelines("v %.6f %.6f %.6f\n" % tuple(v) for v in pts[used])
                f.writelines("f %d %d %d\n" % tuple(t + 1) for t in inv.reshape(-1, 3))
            out.append((link, name, rgb))
    return out


def build(meshes, asset_dir):
    """the evaluation model with its collision geoms hidden and the visual meshes added; rendering only."""
    tree = ET.parse(os.path.join(HERE, "model", "go2w_train.xml"))
    root = tree.getroot()
    root.find("compiler").set("meshdir", os.path.abspath(asset_dir).replace("\\", "/"))
    for g in root.find("worldbody").iter("geom"):
        if g.get("name") != "floor":
            g.set("group", "4")                            # collision geoms: not drawn
        else:
            g.set("group", "0")
            g.set("rgba", "0.5 0.5 0.5 1")                 # MuJoCo's own default: the material is used
            g.set("type", "box")                           # a slab instead of the plane: no shadow acne
            g.set("size", "60 60 0.05")
            g.set("pos", "0 0 -0.05")
    asset = root.find("asset")
    for a in list(asset):
        asset.remove(a)
    ET.SubElement(asset, "texture", name="grid", type="2d", builtin="flat", mark="edge", rgb1="0.83 0.84 0.86",
                  rgb2="0.83 0.84 0.86", markrgb="0.56 0.59 0.64", width="600", height="600")
    ET.SubElement(asset, "material", name="grid", texture="grid", texrepeat="1 1", texuniform="true", reflectance="0",
                  specular="0", shininess="0")
    ET.SubElement(asset, "texture", type="skybox", builtin="flat", rgb1="0.83 0.84 0.86", rgb2="0.83 0.84 0.86",
                  width="64", height="384")
    bodies = {b.get("name"): b for b in root.iter("body")}
    for link, name, rgb in meshes:
        ET.SubElement(asset, "mesh", name=name, file=name + ".obj", inertia="shell")
        ET.SubElement(bodies[link], "geom", name="vis_" + name, type="mesh", mesh=name, contype="0", conaffinity="0",
                      group="1", mass="0", rgba="%.3f %.3f %.3f 1" % tuple(max(c, 0.09) for c in rgb))
    vis = root.find("visual")
    ET.SubElement(vis, "headlight", ambient="0.45 0.45 0.45", diffuse="0.25 0.25 0.25", specular="0.05 0.05 0.05")
    ET.SubElement(vis, "quality", offsamples="8", shadowsize="8192")
    ET.SubElement(vis, "map", shadowclip="2", shadowscale="0.6")
    ET.SubElement(root, "statistic", extent="2", center="0 0 0")
    light = root.find("worldbody").find("light")
    light.attrib.clear()
    light.attrib.update(directional="true", pos="1 -1 4", dir=" ".join(map(str, LIGHT_DIR)), diffuse="0.45 0.45 0.45",
                        specular="0.1 0.1 0.1", castshadow="true")
    m = mujoco.MjModel.from_xml_string(ET.tostring(root, encoding="unicode"))
    m.vis.global_.fovy = 36.0                              # 60 deg horizontal at 16:9, the Isaac viewport camera
    return m


def font(sz):
    f = ImageFont.truetype("C:/Windows/Fonts/NotoSansSC-VF.ttf", sz)
    f.set_variation_by_name("Bold")
    return f


def text(dr, xy, s, f, fill=(255, 255, 255), anchor="la", sw=3, sf=(0, 0, 0)):
    dr.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=sf)


def hull(pts):
    """2D convex hull (monotone chain)."""
    pts = sorted(set(map(tuple, pts)))
    def half(seq):
        out = []
        for q in seq:
            while len(out) > 1 and ((out[-1][0] - out[-2][0]) * (q[1] - out[-2][1]) -
                                    (out[-1][1] - out[-2][1]) * (q[0] - out[-2][0])) <= 0:
                out.pop()
            out.append(q)
        return out[:-1]
    return half(pts) + half(pts[::-1])


def shadow_region(m, d, lookat):
    """where a ground shadow of the robot can be: each visual mesh projected along the light onto z=0, as its convex
    hull, seen by the camera. Used to drop the shadow-map stripes that MuJoCo draws elsewhere on the ground."""
    fwd = -CAM_OFF / np.linalg.norm(CAM_OFF)
    right = np.cross(fwd, [0.0, 0.0, 1.0])
    right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    k = np.tan(np.radians(36.0) / 2) / (H / 2)
    eye = lookat + CAM_OFF
    im = Image.new("L", (W, H), 0)
    dr = ImageDraw.Draw(im)
    for g in range(m.ngeom):
        if m.geom_group[g] != 1:
            continue
        i = m.geom_dataid[g]
        v = m.mesh_vert[m.mesh_vertadr[i]:m.mesh_vertadr[i] + m.mesh_vertnum[i]]
        v = v[::max(1, len(v) // 800)] @ d.geom_xmat[g].reshape(3, 3).T + d.geom_xpos[g]
        rel = v + LIGHT_DIR * (-v[:, 2:] / LIGHT_DIR[2]) - eye
        zc = rel @ fwd
        xy = np.stack([W / 2 + rel @ right / zc / k, H / 2 - rel @ up / zc / k], 1)
        dr.polygon([tuple(q) for q in hull(np.round(xy, 1))], fill=255)
    im = im.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(2))
    return np.asarray(im, np.float32) / 255.0


def snapshot(r, mask):
    """MuJoCo's shadow map leaves fine self-shadow stripes on the ground. Render with and without shadows and apply a
    median-filtered darkening ratio to the clean image: solid shadows stay, thin stripes disappear."""
    r.scene.flags[mujoco.mjtRndFlag.mjRND_SHADOW] = 0
    clean = r.render().astype(np.float32)
    r.scene.flags[mujoco.mjtRndFlag.mjRND_SHADOW] = 1
    lit = r.render().astype(np.float32)
    ratio = np.clip(lit.sum(2) / np.maximum(clean.sum(2), 1.0), 0.0, 1.0)
    soft = Image.fromarray((ratio * 255).astype(np.uint8)).resize((W // 2, H // 2), Image.BILINEAR).filter(
        ImageFilter.MedianFilter(5)).resize((W, H), Image.BILINEAR).filter(ImageFilter.GaussianBlur(1.0))
    dark = (1.0 - np.asarray(soft, np.float32) / 255.0) * mask        # the far shadow-map stripes are dropped
    return (clean * (1.0 - dark)[..., None]).astype(np.uint8)


def panel(frame, t, speed, cmd, nd, outcome):
    """same captions and positions as panel2 of the Isaac video pipeline."""
    im = Image.fromarray(frame[:, 100:1180]).resize((960, 640), Image.LANCZOS)
    dr = ImageDraw.Draw(im)
    text(dr, (20, 14), f"{t * 0.02:.1f} s", font(40))
    text(dr, (20, 66), "示例回合", font(32))
    text(dr, (940, 14), "1 倍速", font(36), anchor="ra")
    text(dr, (20, 626), f"速度 {speed:.2f} m/s　指令 {cmd:.2f} m/s", font(36), anchor="ld")
    if t >= ONSET:
        text(dr, (480, 14), f"{nd} 个电机失效", font(40), fill=RED_TEXT, anchor="ma", sf=(255, 255, 255))
    if outcome:
        text(dr, (940, 626), outcome, font(44), anchor="rd", sw=4)
    return im


def main():
    traj, pick, usd, asset_dir, out = sys.argv[1:6]
    test = "--test" in sys.argv
    os.makedirs(out, exist_ok=True)
    with open(pick, encoding="utf-8") as f:
        P = json.load(f)
    dead = parse_classes(os.path.join(HERE, "dev_classes.txt"))[P["class_index"]]   # same reader as the evaluation
    z = np.load(traj)
    m = build(export_meshes(usd, asset_dir), asset_dir)
    d = mujoco.MjData(m)
    dead_bodies = {m.body(f"{LEGS[j % 4]}_{TYPES[j // 4]}").id for j in dead}
    dead_geoms = [g for g in range(m.ngeom) if m.geom_bodyid[g] in dead_bodies and m.geom_group[g] == 1]
    healthy_rgba = m.geom_rgba[dead_geoms].copy()
    r = mujoco.Renderer(m, H, W)
    opt = mujoco.MjvOption()
    opt.geomgroup[:] = 0
    opt.geomgroup[0] = opt.geomgroup[1] = 1
    cam = mujoco.MjvCamera()
    cam.type = mujoco.mjtCamera.mjCAMERA_FREE
    cam.distance = float(np.linalg.norm(CAM_OFF))
    f_ = -CAM_OFF / cam.distance
    cam.azimuth, cam.elevation = float(np.degrees(np.arctan2(f_[1], f_[0]))), float(np.degrees(np.arcsin(f_[2])))

    steps = [150, 260, 600] if test else range(T0, T1)
    raw, series = {}, {}
    for net in NETS:
        q, v, alive = z[net + "_qpos"], z[net + "_vel"], z[net + "_alive"]
        cmd = z[net + "_cmd"]
        cn = float(np.linalg.norm(cmd))
        last = int(np.nonzero(alive)[0].max())
        along = np.convolve(v @ cmd / max(cn, 1e-6), np.ones(10) / 10, mode="same")
        series[net] = (cn, along, last)
        target = np.array([q[T0, 0], q[T0, 1], 0.25])
        frames = {}
        for t in steps:
            ts = min(t, last)
            d.qpos[:] = q[ts]
            goal = np.array([q[ts, 0], q[ts, 1], 0.25])
            target = goal if (test or t == T0) else target + 0.15 * (goal - target)
            # MuJoCo only casts shadows near the world origin: shift robot and camera by whole metres (the grid
            # period is 1 m, so the picture is unchanged)
            shift = np.round(target[:2])
            d.qpos[:2] -= shift
            mujoco.mj_forward(m, d)
            look = target - np.array([shift[0], shift[1], 0.0])
            cam.lookat[:] = look
            m.geom_rgba[dead_geoms] = DEAD_RGBA if t >= ONSET else healthy_rgba
            r.update_scene(d, cam, opt)
            frames[t] = snapshot(r, shadow_region(m, d, look))
        raw[net] = frames

    def triple(t, final, t_label=None):
        cv = Image.new("RGB", (2960, 640), (255, 255, 255))
        for p, net in enumerate(NETS):
            cn, along, last = series[net]
            cv.paste(panel(raw[net][t], t, along[t] if t <= last else 0.0, cn, len(dead),
                           OUT_TXT[P["outcome"][net]] if final else None), (1000 * p, 0))
        return cv

    if test:
        triple(260, False).save(os.path.join(out, "test_t5.2s.png"))
        triple(600, True).save(os.path.join(out, "test_t12s.png"))
        return
    nout = int(round((T1 - T0) * 30 / 50))
    src = [min(T1 - 1, T0 + int(round(j * 50 / 30))) for j in range(nout)]
    w = imageio.get_writer(os.path.join(out, "V1_k3main_mujoco.mp4"), fps=30, codec="libx264", macro_block_size=8,
                           ffmpeg_params=["-crf", "20", "-pix_fmt", "yuv420p"], quality=None)
    for t in src:
        w.append_data(np.asarray(triple(t, False)))
    for _ in range(60):
        w.append_data(np.asarray(triple(T1 - 1, True)))
    w.close()
    triple(260, False).save(os.path.join(out, "V1_k3main_mujoco_t5.2s.png"))
    triple(T1 - 1, True).save(os.path.join(out, "V1_k3main_mujoco_lastframe.png"))
    for net in NETS:
        for t, tag in ((260, "t5.2s"), (T1 - 1, "lastframe")):
            Image.fromarray(raw[net][t]).save(os.path.join(out, f"V1_k3main_mujoco_{net}_{tag}_clean_1280x720.png"))
    with open(os.path.join(out, "V1_k3main_mujoco_steps.csv"), "w", encoding="utf-8") as f:
        f.write("time_s,cmd_speed_mps," + ",".join(f"v_along_cmd_{n}_mps,base_height_{n}_m,terminated_{n}" for n in NETS) + "\n")
        for t in range(999):
            row = [f"{t * 0.02:.2f}", f"{series['phc'][0]:.4f}"]
            for n in NETS:
                a, v, cmd = bool(z[n + "_alive"][t]), z[n + "_vel"][t], z[n + "_cmd"]
                row += [f"{float(v @ cmd) / max(series[n][0], 1e-6) if a else 0.0:.4f}",
                        f"{float(z[n + '_qpos'][t, 2]) if a else float('nan'):.4f}", str(int(not a))]
            f.write(",".join(row) + "\n")
    print("frames", len(src) + 60, "seconds", round((len(src) + 60) / 30, 1))


if __name__ == "__main__":
    main()
