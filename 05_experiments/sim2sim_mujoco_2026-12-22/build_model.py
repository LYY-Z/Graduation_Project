"""Build the MuJoCo model from the SAME URDF that Isaac Lab used for training (the third-party file is not modified).

usage: python build_model.py <go2w_description.urdf> [out.xml]

What is taken from where
  geometry, joint frames, axes, joint limits, inertials : the URDF
  fixed joints : links without inertia / without a fall-rule role are folded into the parent (geoms only);
                 foot_motor, Head_upper, Head_lower stay as welded child bodies (same dynamics as PhysX merging)
  collision geoms : the URDF primitives (PhysX used the same primitives; no mesh collision)
  no armature, no joint damping, no joint friction, no actuators: torques are computed in sim.py and applied
  through qfrc_applied, exactly like the explicit Isaac Lab DCMotor actuator.
"""
import os
import sys
import xml.etree.ElementTree as ET

import numpy as np

KEEP_BODY = ("Head_upper", "Head_lower", "FL_foot_motor", "FR_foot_motor", "RL_foot_motor", "RR_foot_motor")


def rpy_mat(rpy):
    r, p, y = rpy
    cr, sr, cp, sp, cy, sy = np.cos(r), np.sin(r), np.cos(p), np.sin(p), np.cos(y), np.sin(y)
    return np.array([[cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr],
                     [sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr],
                     [-sp, cp * sr, cp * cr]])


def mat_quat(R):
    w = np.sqrt(max(0.0, 1 + R[0, 0] + R[1, 1] + R[2, 2])) / 2
    x = np.sqrt(max(0.0, 1 + R[0, 0] - R[1, 1] - R[2, 2])) / 2
    y = np.sqrt(max(0.0, 1 - R[0, 0] + R[1, 1] - R[2, 2])) / 2
    z = np.sqrt(max(0.0, 1 - R[0, 0] - R[1, 1] + R[2, 2])) / 2
    x = np.copysign(x, R[2, 1] - R[1, 2])
    y = np.copysign(y, R[0, 2] - R[2, 0])
    z = np.copysign(z, R[1, 0] - R[0, 1])
    return np.array([w, x, y, z])


def vec(s, default="0 0 0"):
    return np.array([float(v) for v in (s or default).split()])


def origin(el):
    o = el.find("origin") if el is not None else None
    if o is None:
        return np.zeros(3), np.eye(3)
    return vec(o.get("xyz")), rpy_mat(vec(o.get("rpy")))


def fmt(a):
    return " ".join(f"{v:.10g}" for v in np.asarray(a).ravel())


def main(urdf, out):
    root = ET.parse(urdf).getroot()
    links = {l.get("name"): l for l in root.findall("link")}
    children = {}
    for j in root.findall("joint"):
        children.setdefault(j.find("parent").get("link"), []).append(j)

    def add_inertial(body, link):
        ine = link.find("inertial")
        p, R = origin(ine)
        m = float(ine.find("mass").get("value"))
        i = ine.find("inertia")
        I = np.array([[float(i.get("ixx")), float(i.get("ixy")), float(i.get("ixz"))],
                      [float(i.get("ixy")), float(i.get("iyy")), float(i.get("iyz"))],
                      [float(i.get("ixz")), float(i.get("iyz")), float(i.get("izz"))]])
        I = R @ I @ R.T
        ET.SubElement(body, "inertial", pos=fmt(p), mass=fmt(m),
                      fullinertia=fmt([I[0, 0], I[1, 1], I[2, 2], I[0, 1], I[0, 2], I[1, 2]]))

    def add_geoms(body, link_name, p0, R0):
        for k, col in enumerate(links[link_name].findall("collision")):
            p, R = origin(col)
            pos, rot = p0 + R0 @ p, R0 @ R
            g = col.find("geometry")[0]
            if g.tag == "box":
                typ, size = "box", vec(g.get("size")) / 2
            elif g.tag == "sphere":
                typ, size = "sphere", [float(g.get("radius"))]
            elif g.tag == "cylinder":
                typ, size = "cylinder", [float(g.get("radius")), float(g.get("length")) / 2]
            else:
                raise ValueError(g.tag)
            ET.SubElement(body, "geom", name=f"{link_name}_{k}", type=typ, size=fmt(size), pos=fmt(pos),
                          quat=fmt(mat_quat(rot)))

    def walk(body, link_name, p0, R0):
        """attach the children of link_name (whose frame sits at p0, R0 inside `body`)."""
        for j in children.get(link_name, []):
            child = j.find("child").get("link")
            p, R = origin(j)
            pos, rot = p0 + R0 @ p, R0 @ R
            if j.get("type") == "fixed":
                if child in KEEP_BODY:
                    b = ET.SubElement(body, "body", name=child, pos=fmt(pos), quat=fmt(mat_quat(rot)))
                    add_inertial(b, links[child])
                    add_geoms(b, child, np.zeros(3), np.eye(3))
                    walk(b, child, np.zeros(3), np.eye(3))
                else:
                    ine = links[child].find("inertial")
                    assert ine is None or float(ine.find("mass").get("value")) == 0.0, child
                    add_geoms(body, child, pos, rot)
                    walk(body, child, pos, rot)
                continue
            b = ET.SubElement(body, "body", name=child, pos=fmt(pos), quat=fmt(mat_quat(rot)))
            add_inertial(b, links[child])
            attr = dict(name=j.get("name"), type="hinge", axis=fmt(vec(j.find("axis").get("xyz"))))
            lim = j.find("limit")
            if j.get("type") == "revolute":
                attr.update(range=fmt([float(lim.get("lower")), float(lim.get("upper"))]), limited="true")
            ET.SubElement(b, "joint", attr)
            add_geoms(b, child, np.zeros(3), np.eye(3))
            walk(b, child, np.zeros(3), np.eye(3))

    mj = ET.Element("mujoco", model="go2w_from_training_urdf")
    ET.SubElement(mj, "compiler", angle="radian")
    ET.SubElement(mj, "option", timestep="0.005", integrator="implicitfast", cone="elliptic", gravity="0 0 -9.81")
    vis = ET.SubElement(mj, "visual")
    ET.SubElement(vis, "global", offwidth="1280", offheight="720")
    dfl = ET.SubElement(mj, "default")
    # priority 1: the contact uses the friction of the robot geom (set per environment in sim.py)
    ET.SubElement(dfl, "geom", condim="3", priority="1", friction="0.8 0.005 0.0001", rgba="0.75 0.75 0.78 1")
    asset = ET.SubElement(mj, "asset")
    ET.SubElement(asset, "texture", name="grid", type="2d", builtin="checker", rgb1="0.25 0.3 0.35",
                  rgb2="0.35 0.4 0.45", width="256", height="256")
    ET.SubElement(asset, "material", name="grid", texture="grid", texrepeat="2 2", texuniform="true")
    wb = ET.SubElement(mj, "worldbody")
    ET.SubElement(wb, "light", pos="0 0 4", dir="0 0 -1", directional="true")
    ET.SubElement(wb, "geom", name="floor", type="plane", size="0 0 1", material="grid", priority="0",
                  friction="1 0.005 0.0001")
    base = ET.SubElement(wb, "body", name="base", pos="0 0 0.45")
    ET.SubElement(base, "freejoint", name="root")
    add_inertial(base, links["base"])
    add_geoms(base, "base", np.zeros(3), np.eye(3))
    walk(base, "base", np.zeros(3), np.eye(3))
    ET.indent(mj)
    head = ("<!-- generated by build_model.py from the training URDF (go2w_description, from robot_lab, Apache-2.0;\n"
            "     original description by Unitree). Do not edit by hand. -->\n")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(head + ET.tostring(mj, encoding="unicode") + "\n")
    print("written", out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else
         os.path.join(os.path.dirname(os.path.abspath(__file__)), "model", "go2w_train.xml"))
