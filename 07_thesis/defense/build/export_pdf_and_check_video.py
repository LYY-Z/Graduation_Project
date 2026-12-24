# -*- coding: utf-8 -*-
"""导出 PDF 兜底版，并在本机 PowerPoint 的窗口放映中检查示例回合页的视频能否播放。
用法：DECK_VER=v3.8 VIDEO_SLIDE=6 python export_pdf_and_check_video.py [--no-pdf | --pdf-only]    需要 pywin32；检查前应没有打开的 PowerPoint。"""
import os, sys, time
import pywintypes, win32com.client
HERE = os.path.dirname(os.path.abspath(__file__))
VER, N = os.environ.get("DECK_VER", "v3.8"), int(os.environ.get("VIDEO_SLIDE", "6"))
P = os.path.normpath(os.path.join(HERE, "..", u"答辩PPT_%s.pptx" % VER))


def R(f, n=60):
    """PowerPoint 忙时会拒绝调用，等一会儿再试。"""
    for i in range(n):
        try:
            return f()
        except pywintypes.com_error as e:
            if e.args[0] not in (-2147418111, -2147417846) or i == n - 1:
                raise
            time.sleep(0.5)


def log(*a):
    print(*a, flush=True)


app = win32com.client.DispatchEx("PowerPoint.Application")
if R(lambda: app.Presentations.Count):
    sys.exit("已有打开的演示文稿，先不检查")
try:
    if "--no-pdf" not in sys.argv:
        q = R(lambda: app.Presentations.Open(P, True, False, False))
        R(lambda: q.SaveAs(P[:-5] + ".pdf", 32)); log("pdf ok"); R(lambda: q.Close())
    if "--pdf-only" in sys.argv:       # 后台会话中不要带窗口打开文稿
        sys.exit(0)
    pres = R(lambda: app.Presentations.Open(P, True, False, True)); log("opened")
    sh = R(lambda: pres.Slides(N).Shapes(u"V1视频")); mf = R(lambda: sh.MediaFormat)
    log("type", sh.Type, "media", sh.MediaType, "ms", mf.Length, "linked", mf.IsLinked, "size", mf.SampleWidth, mf.SampleHeight, mf.VideoCompressionType)
    st = pres.SlideShowSettings; st.ShowType = 2; st.StartingSlide = N; st.EndingSlide = N + 1; st.RangeType = 2
    w = R(lambda: st.Run()); v = R(lambda: w.View); time.sleep(3); log("show")
    pl = R(lambda: v.Player(sh.Name))
    log("slide", v.CurrentShowPosition, "clicks", R(lambda: v.GetClickCount()), "state", pl.State, "pos_ms", pl.CurrentPosition)
    R(lambda: v.Next())
    for i in range(6):
        time.sleep(3)
        log("t", 3 * (i + 1), "slide", R(lambda: v.CurrentShowPosition), "state", R(lambda: pl.State), "pos_ms", R(lambda: pl.CurrentPosition))
    R(lambda: v.Next()); time.sleep(1); log("next ->", R(lambda: v.CurrentShowPosition))
    R(lambda: v.Exit()); pres.Saved = True; R(lambda: pres.Close())
finally:
    if R(lambda: app.Presentations.Count) == 0:
        R(lambda: app.Quit())
