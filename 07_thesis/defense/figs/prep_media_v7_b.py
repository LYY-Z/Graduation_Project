# -*- coding: utf-8 -*-
"""答辩 PPT 第 7 版第 8 页的两段三联视频：画面、起止与第 5.1 版相同（同一母版、同一批帧），只去掉画面内的名称色带，名称改放在视频框外。
输出 figs/v7/b_k3.mp4、b_k4.mp4（1920x480，H.264，30 帧/秒，14 s，无音轨）与封面帧 *_poster.png。
用法：D:/sortware/Python/Install/python.exe prep_media_v7_b.py <临时目录>"""
import os, sys
sys.argv = [sys.argv[0], sys.argv[1], "none"]
import prep_media_v5_1 as M
from PIL import Image

W, H = 1920, 480
OUT = M.HERE + "/v7/"


def frame(fr, k4, y0, y1, x0, cw):
    im = Image.new("RGB", (W, H), (255, 255, 255))
    for p in range(3):
        pan = fr[:, p * 1000:p * 1000 + 960].copy()
        if k4:
            pan = M.erase(pan, [(8, 112, 520, 158), (8, 156, 345, 197)])
        im.paste(Image.fromarray(pan[y0:y1, x0:x0 + cw]).resize((M.PW, H), Image.LANCZOS), (p * (M.PW + M.GAP), 0))
    return im


def triple(src, k4):
    rd, fr = M.Reader(src), None
    y0, y1 = (172, 566) if k4 else (78, 566)
    cw = int(round((y1 - y0) * M.PW / float(H))); x0 = (960 - cw) // 2 + (44 if k4 else 0)
    for i in M.IDX:
        while rd.cur < i:
            fr = rd.next()
        yield M.retry(lambda: frame(fr, k4, y0, y1, x0, cw))


for src, name, k4 in ((M.DV + "V1_k3main_r2.mp4", "b_k3", False), (M.DV + "V6_k4_example.mp4", "b_k4", True)):
    M.encode(M.with_poster(triple(src, k4), OUT + name + "_poster.png"), OUT + name + ".mp4", (W, H), 6)
