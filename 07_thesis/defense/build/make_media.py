# -*- coding: utf-8 -*-
"""从现有的无失效行走视频（MuJoCo 渲染，碰撞体模型）取关键帧，做封面、第 7 页与备用页 B12 的占位画面。
运行: python make_media.py      输出: ../figs/media/*.png
成片录好后这些占位图全部作废，见 ../BUILD_NOTES.md。"""
import os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.normpath(os.path.join(HERE, "..", "..", "..", "05_experiments", "sim2sim_mujoco_2026-12-22", "media"))
OUT = os.path.join(HERE, "..", "figs", "media")
FILES = {"plain": "healthy_phc.mp4", "sym": "healthy_msym.mp4", "leg": "healthy_lsc.mp4"}
FPS = 25
TOP = 52            # 画面顶部烧录的调试文字（含内部代号）裁掉


def frame(net, t):
    c = cv2.VideoCapture(os.path.join(SRC, FILES[net]))
    c.set(cv2.CAP_PROP_POS_FRAMES, int(round(t * FPS)))
    ok, f = c.read()
    assert ok, (net, t)
    return cv2.cvtColor(f, cv2.COLOR_BGR2RGB)


def crop(img, ratio, scale=2):
    """裁掉顶部文字后，按给定宽高比居中裁切并放大。"""
    h, w = img.shape[:2]
    hh = h - TOP
    ww = int(round(hh * ratio))
    if ww > w:
        ww = w
        hh = int(round(w / ratio))
    x0 = (w - ww) // 2
    im = Image.fromarray(img[TOP:TOP + hh, x0:x0 + ww])
    return im.resize((ww * scale, hh * scale), Image.LANCZOS)


def save(im, name):
    with open(os.path.join(OUT, name), "wb") as f:
        im.save(f, "PNG")
    print("saved", name, im.size)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    save(crop(frame("leg", 4.8), 4 / 3.0), "cover_frame_placeholder.png")
    for net in FILES:                                   # 第 7 页三联画面的占位帧（同一时刻）
        save(crop(frame(net, 5.0), 4 / 3.0), "v1_slot_%s.png" % net)
    times = [1, 3, 5, 7, 9]                             # B12：V4 无失效行走的关键帧拼图，3 行 x 5 列
    font = ImageFont.truetype("arial.ttf", 30)
    cells = []
    for net in ("plain", "sym", "leg"):
        row = []
        for t in times:
            im = crop(frame(net, t), 16 / 10.0)
            d = ImageDraw.Draw(im)
            d.rectangle([0, 0, 118, 44], fill=(255, 255, 255))
            d.text((10, 5), "t = %d s" % t, fill=(26, 26, 26), font=font)
            row.append(im)
        cells.append(row)
    w, h = cells[0][0].size
    gap = 8
    sheet = Image.new("RGB", (5 * w + 4 * gap, 3 * h + 2 * gap), (255, 255, 255))
    for r in range(3):
        for c in range(5):
            sheet.paste(cells[r][c], (c * (w + gap), r * (h + gap)))
    save(sheet, "v4_healthy_keyframes.png")
