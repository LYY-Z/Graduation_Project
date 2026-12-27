# -*- coding: utf-8 -*-
"""用本机 PowerPoint 导出 1920x1080 PNG。用法：python render.py 文件.pptx 输出目录 [页号 …]。只关闭本脚本启动的实例（按进程号）"""
import os, subprocess, sys, time
import pywintypes, win32com.client
P, OUT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); pages = [int(a) for a in sys.argv[3:] if a.isdigit()]


def R(f, n=120):
    for i in range(n):
        try:
            return f()
        except pywintypes.com_error as e:
            if e.args[0] not in (-2147418111, -2147417846) or i == n - 1:
                raise
            time.sleep(0.5)


def pids():
    out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq POWERPNT.EXE", "/FO", "CSV", "/NH"], stdout=subprocess.PIPE).stdout.decode("gbk", "replace")
    return set(int(r.split('","')[1]) for r in out.splitlines() if r.upper().startswith('"POWERPNT'))


if not os.path.isdir(OUT):
    os.makedirs(OUT)
before = pids()
app = win32com.client.DispatchEx("PowerPoint.Application")
pre = R(lambda: app.Presentations.Count); new = pids() - before
pid = list(new)[0] if len(new) == 1 else 0
pr = R(lambda: app.Presentations.Open(P, True, False, False))
try:
    n = R(lambda: pr.Slides.Count)
    if not pages:
        for f in os.listdir(OUT):
            if f.startswith("slide-") and f.endswith(".png"):
                os.remove(os.path.join(OUT, f))
    for i in pages or range(1, n + 1):
        R(lambda: pr.Slides(i).Export(os.path.join(OUT, "slide-%02d.png" % i), "PNG", 1920, 1080))
        for sh in R(lambda: list(pr.Slides(i).Shapes)):
            if R(lambda: sh.Type) == 16:
                ps = sh.AnimationSettings.PlaySettings
                print("第 %d 页视频 %s 进页播放=%s 循环=%s" % (i, sh.Name, ps.PlayOnEntry, ps.LoopUntilStopped))
    print("已渲染，共 %d 页" % n)
    if "pdf" in sys.argv[3:]:                            # 末尾加参数 pdf：另存同名 PDF
        R(lambda: pr.SaveCopyAs(os.path.splitext(P)[0] + ".pdf", 32)); print("已导出 PDF")
finally:
    R(lambda: pr.Close())
    if pre == 0 and R(lambda: app.Presentations.Count) == 0 and pid:
        R(lambda: app.Quit()); del pr, app; time.sleep(4)
        if str(pid) in subprocess.run(["tasklist", "/FI", "PID eq %d" % pid, "/NH"], stdout=subprocess.PIPE).stdout.decode("gbk", "replace"):
            subprocess.run(["taskkill", "/PID", str(pid), "/F"], stdout=subprocess.PIPE)
