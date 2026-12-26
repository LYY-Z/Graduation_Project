# -*- coding: utf-8 -*-
"""答辩 PPT 第 8 版第 2 页的图：从已有仿真渲染素材裁切，输出 figs/v8/a_*。只裁切、放大，不改内容；素材说明见 07_thesis/media/README.md。
a_stand：S1_cover_1800x2000.png（共享网络，无失效）。
a_fall_before/after：defense_v2/V2_k3opp 的整机网络画面（失效电机 0、8、10，第 5 s 失效，评测判为摔倒），同一回合：失效前取三联视频第 4.7 s 的左格，失效后取无字原始末帧（第 15 s）。
两帧机位相同、裁切尺度相同；视频单格是 1280x720 原始帧居中裁成 3:2 后缩到 960x640，此处放大 1.125 倍还原。
用法：D:/sortware/Python/Install/python.exe make_figs_v8_a.py"""
import os
import cv2
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "v8")
ISAAC = os.path.normpath(os.path.join(HERE, "..", "..", "media", "isaac"))
if not os.path.isdir(OUT):
    os.makedirs(OUT)


def save(name, img, w):
    img = cv2.resize(img, (w, int(round(w * img.shape[0] / float(img.shape[1])))), interpolation=cv2.INTER_LANCZOS4)
    cv2.imencode(".png", img)[1].tofile(os.path.join(OUT, name))   # 兼容中文路径


def crop(img, cx, cy, w, h):
    x, y = int(cx - w / 2), int(cy - h / 2)
    assert x >= 0 and y >= 0 and x + w <= img.shape[1] and y + h <= img.shape[0], (x, y, img.shape)
    return img[y:y + h, x:x + w]


still = cv2.imdecode(np.fromfile(os.path.join(ISAAC, "defense_v2", "S1_cover_1800x2000.png"), np.uint8), 1)
save("a_stand.png", crop(still, 1030, 1110, 920, 740), 1400)
cap = cv2.VideoCapture(os.path.join(ISAAC, "defense_v2", "V2_k3opp.mp4"))
cap.set(cv2.CAP_PROP_POS_MSEC, 1700.); ok, f = cap.read(); assert ok
f = cv2.resize(f[:, :960], (1080, 720), interpolation=cv2.INTER_LANCZOS4)
save("a_fall_before.png", crop(f, 478, 365, 430, 560), 900)                 # 裁切框避开烧录文字
g = cv2.imdecode(np.fromfile(os.path.join(ISAAC, "defense_v2", "V2_k3opp_phc_lastframe_clean_1280x720.png"), np.uint8), 1)
save("a_fall_after.png", crop(g, 700, 425, 430, 560), 900)
print("ok", still.shape, f.shape)
