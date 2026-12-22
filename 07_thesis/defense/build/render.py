# -*- coding: utf-8 -*-
"""用本机 PowerPoint 逐页渲染成 PNG（真实字体与排版），并核对第 4 页的动画个数。
运行: python render.py [输出目录]      需要 pywin32 与已安装的 PowerPoint。"""
import os
import sys
import win32com.client

HERE = os.path.dirname(os.path.abspath(__file__))
PPTX = os.path.normpath(os.path.join(HERE, "..", u"答辩PPT_v0.pptx"))
OUT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.normpath(os.path.join(HERE, "..", "render_v0"))
os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    if f.lower().endswith(".png"):
        os.remove(os.path.join(OUT, f))
app = win32com.client.DispatchEx("PowerPoint.Application")
try:
    pres = app.Presentations.Open(PPTX, True, False, False)      # 只读，不开窗口
    n = pres.Slides.Count
    n_main = 9
    for i in range(1, n + 1):
        name = "slide-%02d.png" % i if i <= n_main else "slide-%02d_B%d.png" % (i, i - n_main)
        pres.Slides(i).Export(os.path.join(OUT, name), "PNG", 1920, 1080)
    print("slides", n, "| slide 4 click effects:", pres.Slides(4).TimeLine.MainSequence.Count)
    pres.Close()
finally:
    app.Quit()
