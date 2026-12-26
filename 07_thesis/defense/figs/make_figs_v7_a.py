# -*- coding: utf-8 -*-
"""答辩 PPT 第 7 版第 2–6 页的图：从已有仿真渲染素材裁切，输出 figs/v7/a_*。只裁切不改内容，素材说明见 07_thesis/media/README.md。
a_fall_before/after：library_seed1_v1style/V2_k3_phc.mp4（整机网络，失效电机 0、8、10，第 5 s 失效），同一回合失效前与触地后的画面。
用法：D:/sortware/Python/Install/python.exe make_figs_v7_a.py [--sheet 路径]"""
import os, sys
import cv2
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "v7")
SRC = os.path.normpath(os.path.join(HERE, "..", "..", "media", "isaac", "library_seed1_v1style", "V2_k3_phc.mp4"))
if not os.path.isdir(OUT):
    os.makedirs(OUT)


def grab(t):
    c = cv2.VideoCapture(SRC); c.set(cv2.CAP_PROP_POS_MSEC, t * 1000.); ok, f = c.read(); c.release()
    assert ok, t
    return f


def save(name, img):
    cv2.imencode(".png", img)[1].tofile(os.path.join(OUT, name))   # 兼容中文路径


if "--sheet" in sys.argv:
    c = cv2.VideoCapture(SRC); print(c.get(5), c.get(7), c.get(3), c.get(4))
    r = [cv2.resize(grab(t), (640, 360)) for t in (1.0, 1.7, 3.0, 4.0, 4.5, 7.0)]
    cv2.imencode(".png", cv2.vconcat([cv2.hconcat(r[:3]), cv2.hconcat(r[3:])]))[1].tofile(sys.argv[-1]); sys.exit()
W, H = 540, 345
for name, t, x, y in (("a_fall_before.png", 1.7, 300, 200), ("a_fall_after.png", 7.0, 420, 200)):
    save(name, grab(t)[y:y + H, x:x + W])
print("ok")
