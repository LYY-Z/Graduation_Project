# -*- coding: utf-8 -*-
"""用本机 PowerPoint 逐页渲染成 PNG（真实字体与排版），并核对观测对齐页的动画个数。
运行: python render.py [输出目录]      需要 pywin32 与已安装的 PowerPoint。"""
import os
import sys
import win32com.client

HERE = os.path.dirname(os.path.abspath(__file__))
VER = os.environ.get("DECK_VER", "v0")                      # DECK_VER=v1 渲染第 1 版
PPTX = os.path.normpath(os.path.join(HERE, "..", u"答辩PPT_%s.pptx" % VER))
OUT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.normpath(os.path.join(HERE, "..", "render_" + VER))
os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    if f.lower().endswith(".png"):
        os.remove(os.path.join(OUT, f))
app = win32com.client.DispatchEx("PowerPoint.Application")
try:
    pres = app.Presentations.Open(PPTX, True, False, False)      # 只读，不开窗口
    n = pres.Slides.Count
    n_main = int(os.environ.get("N_MAIN", "9"))                 # 正式页页数
    labels = [x for x in os.environ.get("B_LABELS", "").split(",") if x]   # 备用页页码（缺省为 B1、B2……）
    anim = int(os.environ.get("ANIM_SLIDE", "4"))               # 有单击动画的那一页
    for i in range(1, n + 1):
        j = i - n_main
        name = "slide-%02d.png" % i if i <= n_main else "slide-%02d_%s.png" % (i, labels[j - 1] if j <= len(labels) else "B%d" % j)
        pres.Slides(i).Export(os.path.join(OUT, name), "PNG", 1920, 1080)
    print("slides", n, "| slide %d click effects:" % anim, pres.Slides(anim).TimeLine.MainSequence.Count)
    pres.Close()
finally:
    if app.Presentations.Count == 0:                            # PowerPoint 只有一个实例；还有别的文件开着就不退出
        app.Quit()
