# -*- coding: utf-8 -*-
"""用本机 PowerPoint 导出 v5.1 的逐页 PNG 与 PDF，并读出各视频的播放设置。用法：python render_v5_1.py [页号 ...]（给页号时只导出这些页的 PNG）"""
import os, sys, time
import pywintypes, win32com.client
D = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
P, R_ = os.path.join(D, u"答辩PPT_v5.1"), os.path.join(D, "render_v5.1")


def R(f, n=120):
    for i in range(n):
        try:
            return f()
        except pywintypes.com_error as e:
            if e.args[0] not in (-2147418111, -2147417846) or i == n - 1:
                raise
            time.sleep(0.5)


os.makedirs(R_, exist_ok=True)
import subprocess


def pp_pids():
    out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq POWERPNT.EXE", "/FO", "CSV", "/NH"], stdout=subprocess.PIPE).stdout.decode("gbk", "replace")
    return set(int(r.split('","')[1]) for r in out.splitlines() if r.upper().startswith('"POWERPNT'))


before = pp_pids()
app = win32com.client.DispatchEx("PowerPoint.Application")
pre = R(lambda: app.Presentations.Count)
new = pp_pids() - before                   # 本脚本启动的 PowerPoint 进程号（原来已有实例时为空）
pid = list(new)[0] if len(new) == 1 else 0
pr = R(lambda: app.Presentations.Open(P + ".pptx", True, False, False))
try:
    n = R(lambda: pr.Slides.Count)
    for i in ([int(a) for a in sys.argv[1:]] or range(1, n + 1)):
        R(lambda: pr.Slides(i).Export(os.path.join(R_, "slide-%02d.png" % i), "PNG", 1920, 1080))
    if len(sys.argv) == 1:
        R(lambda: pr.SaveAs(P + ".pdf", 32))
    for i in range(1, n + 1):               # 视频的播放设置（由 PowerPoint 读出）
        for sh in R(lambda: list(pr.Slides(i).Shapes)):
            if R(lambda: sh.Type) == 16:
                ps = sh.AnimationSettings.PlaySettings; mf = sh.MediaFormat
                tr = [e.Timing.TriggerType for e in pr.Slides(i).TimeLine.MainSequence if e.Shape.Name == sh.Name]
                print("slide %d media %s  PlayOnEntry=%s LoopUntilStopped=%s  trigger=%s (1=单击 2=与上一项同时 3=上一项之后)  length=%.1fs muted=%s  %dx%d"
                      % (i, sh.Name, ps.PlayOnEntry, ps.LoopUntilStopped, tr, mf.Length / 1000., mf.Muted, mf.SampleWidth, mf.SampleHeight))
    print("pages", n)
finally:
    R(lambda: pr.Close())
    if pre == 0 and R(lambda: app.Presentations.Count) == 0:   # 只关闭本脚本启动的实例；退出后进程仍在时按进程号结束
        R(lambda: app.Quit()); del pr, app; time.sleep(8)
        if pid and str(pid) in subprocess.run(["tasklist", "/FI", "PID eq %d" % pid, "/NH"], stdout=subprocess.PIPE).stdout.decode("gbk", "replace"):
            subprocess.run(["taskkill", "/PID", str(pid), "/F"], stdout=subprocess.PIPE)
