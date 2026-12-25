# -*- coding: utf-8 -*-
"""答辩 PPT v5.1 的视频与渲染图处理（由 prep_media_v5.py 复制修改：整机灰与共享橙加深、三格间距加大、结局标签右边距与网络名称左边距相同、并行仿真图裁紧）。
视频：从 07_thesis/media 的三联母版（2960x640）逐帧去掉烧录小字，每格居中裁切，只叠加网络名称与结局标签，
      输出 figs/media_v5_1/*.mp4（1920x608，H.264 yuv420p，30 帧/秒，无音轨）与封面帧 png。
渲染图：封面、致谢页底图，机器人近景、并行仿真俯瞰的裁切，输出 figs/media_v5_1/*.png|jpg（封面、致谢底图与机器人近景沿用 v5.0，未重做时从 figs/media_v5 复制）。
编码：本机没有 ffmpeg，用 OpenCV 的 Media Foundation 写中间文件，再由 Windows 自带转码器定码率（media/scripts_v1.4/transcode.ps1）。
用法：python prep_media_v5_1.py <临时目录> [img|video|all]     需要 OpenCV、Pillow、NumPy（Python 3.7 即可）。"""
import os, struct, subprocess, sys, time
os.environ.setdefault("OPENCV_FFMPEG_CAPTURE_OPTIONS", "threads;1")
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
MED = os.path.normpath(HERE + "/../../media").replace("\\", "/")
DV, MJ, OUT = MED + "/isaac/defense_v2/", MED + "/mujoco/", HERE + "/media_v5_1/"
TMP = sys.argv[1]
WHAT = sys.argv[2] if len(sys.argv) > 2 else "all"
for p in (TMP, OUT):
    if not os.path.isdir(p):
        os.makedirs(p)
NAVY, ORANGE, BLUE, GRAY = (20, 33, 61), (173, 84, 0), (62, 111, 163), (102, 108, 120)
NETS = (("整机网络", GRAY), ("对称网络", BLUE), ("共享网络", ORANGE))
RESULT = ("速度不达标", "速度不达标", "行驶成功")
cv2.setNumThreads(2)
font = lambda sz: ImageFont.truetype("C:/Windows/Fonts/msyhbd.ttc", sz)


# ---------------------------------------------------------------- 编码
def boxes(b, a, e):
    while a < e:
        n, t = struct.unpack(">I4s", b[a:a + 8]); h = 8
        if n == 1:
            n = struct.unpack(">Q", b[a + 8:a + 16])[0]; h = 16
        elif n == 0:
            n = e - a
        yield t, a, h, n
        a += n


def faststart(src, dst):
    """把 moov 移到文件头"""
    b = open(src, "rb").read(); g = {t: (a, n) for t, a, h, n in boxes(b, 0, len(b))}
    if g[b"moov"][0] > g[b"mdat"][0]:
        a, n = g[b"moov"]; mv = bytearray(b[a:a + n]); md = g[b"mdat"][0]

        def fix(s, e):
            for t, p, h, m in boxes(mv, s, e):
                if t in (b"trak", b"mdia", b"minf", b"stbl"):
                    fix(p + h, p + m)
                elif t in (b"stco", b"co64"):
                    k = struct.unpack(">I", mv[p + 12:p + 16])[0]; f = ">%d%s" % (k, "I" if t == b"stco" else "Q")
                    struct.pack_into(f, mv, p + 16, *[x + (n if md <= x < a else 0) for x in struct.unpack_from(f, mv, p + 16)])
        fix(8, n)
        b = b[:md] + bytes(mv) + b[md:a] + b[a + n:]
    open(dst, "wb").write(b)


def encode(gen, dst, size, mbps):
    t1, t2 = os.path.abspath(TMP + "/s1.mp4"), os.path.abspath(TMP + "/s2.mp4")
    w = cv2.VideoWriter(t1, cv2.CAP_MSMF, cv2.VideoWriter_fourcc(*"avc1"), 30, size); assert w.isOpened(); n = 0
    for im in gen:
        a = np.asarray(im); assert a.shape == (size[1], size[0], 3), a.shape
        retry(lambda: w.write(cv2.cvtColor(a, cv2.COLOR_RGB2BGR))); n += 1
    w.release()
    r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", MED + "/scripts_v1.4/transcode.ps1", t1, t2, str(int(mbps * 1e6))],
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    assert b"can: True" in r.stdout and r.returncode == 0, r.stdout.decode("gbk", "replace")
    faststart(t2, dst); os.remove(t1); os.remove(t2)
    print("%s  %d 帧  %.1f s  %.1f MB" % (os.path.basename(dst), n, n / 30., os.path.getsize(dst) / 1e6), flush=True)


class Reader:
    """按顺序取帧，返回 RGB；内存紧张时读帧会失败，等一会儿重新打开再取"""
    def __init__(self, src):
        self.src, self.cap, self.cur = src, cv2.VideoCapture(src), -1

    def next(self):
        for k in range(20):
            try:
                ok, b = self.cap.read()
                if ok:
                    self.cur += 1
                    return cv2.cvtColor(b, cv2.COLOR_BGR2RGB)
            except (cv2.error, MemoryError, SystemError):
                pass
            time.sleep(10); self.cap.release(); self.cap = cv2.VideoCapture(self.src)
            for _ in range(self.cur + 1):
                self.cap.grab()
        raise RuntimeError("读帧失败：%s 第 %d 帧" % (self.src, self.cur + 1))


# ---------------------------------------------------------------- 去字、裁切、叠字
def erase(a, bxs, red=None):
    """白字黑边：取黑边与其内白字；红字白边：取红色并外扩。用周围地面填补"""
    m = np.zeros(a.shape[:2], np.uint8)
    for x0, y0, x1, y1 in bxs:
        g = a[y0:y1, x0:x1]; d = (g.max(2) < 120).astype(np.uint8); d = cv2.morphologyEx(d, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
        w = ((g.min(2) > 228) & (cv2.dilate(d, np.ones((9, 9), np.uint8)) > 0)).astype(np.uint8)
        m[y0:y1, x0:x1] |= cv2.dilate(d | w, np.ones((7, 7), np.uint8))
    if red:
        x0, y0, x1, y1 = red
        g = a[y0:y1, x0:x1].astype(np.int16)
        m[y0:y1, x0:x1] |= cv2.dilate(((g[..., 0] - g[..., 1]) > 30).astype(np.uint8), np.ones((15, 15), np.uint8))
    return cv2.inpaint(a, m, 3, cv2.INPAINT_TELEA)


def pill(im, x, y, text, sz, fill, anchor="l", pad=(26, 12), ink=(255, 255, 255)):
    """圆角标签，4 倍超采样"""
    f = font(sz * 4); d0 = ImageDraw.Draw(im); tw = int(round(d0.textlength(text, font=f) / 4.)) ; w, h = tw + 2 * pad[0], sz + 2 * pad[1]
    if anchor == "c":
        x -= w // 2
    if anchor == "r":
        x -= w
    lay = Image.new("RGBA", (w * 4, h * 4), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((0, 0, w * 4 - 1, h * 4 - 1), h * 2 * 0.42, fill=fill + (255,))
    d.text((w * 2, h * 2), text, font=f, fill=ink + (255,), anchor="mm")
    lay = lay.resize((w, h), Image.LANCZOS); im.paste(lay, (x, y), lay)


VW, VH, GAP = 1920, 608, 30
PW = (VW - 2 * GAP) // 3
IDX = list(range(360)) + [359] * 60           # 第 3-15 s，末帧定格 2 s
RES_FROM = 330                                # 第 14 s 起显示结局


def rmask(w, h, r):
    m = Image.new("L", (w * 4, h * 4), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 4 - 1, h * 4 - 1), r * 4, fill=255)
    return m.resize((w, h), Image.LANCZOS)


BAND = 88                                     # 每格上方的色带：左为网络名称，结局出现后右侧为结局标签


def triple(src, k4):
    rd, fr = Reader(src), None; mask = rmask(PW, VH, 20)
    y0, y1 = (172, 566) if k4 else (78, 566)   # 裁掉上下两条烧录文字所在的区域
    cw = int(round((y1 - y0) * PW / float(VH - BAND))); x0 = (960 - cw) // 2 + (44 if k4 else 0)
    for j, i in enumerate(IDX):
        while rd.cur < i:
            fr = rd.next()
        yield retry(lambda: frame(fr, j, k4, mask, y0, y1, x0, cw))


def retry(f, n=30):
    """内存紧张时合成一帧可能失败：等一会儿再做"""
    for k in range(n):
        try:
            return f()
        except (MemoryError, cv2.error, SystemError):
            if k == n - 1:
                raise
            import gc; gc.collect(); time.sleep(10)


def frame(fr, j, k4, mask, y0, y1, x0, cw):
    im = Image.new("RGB", (VW, VH), (255, 255, 255))
    for p in range(3):
        pan = fr[:, p * 1000:p * 1000 + 960].copy()
        if k4:
            pan = erase(pan, [(8, 112, 520, 158), (8, 156, 345, 197)])
        q = Image.new("RGB", (PW, VH), NETS[p][1])
        q.paste(Image.fromarray(pan[y0:y1, x0:x0 + cw]).resize((PW, VH - BAND), Image.LANCZOS), (0, BAND))
        ImageDraw.Draw(q).text((28, BAND // 2 - 1), NETS[p][0], font=font(48), fill=(255, 255, 255), anchor="lm")
        if j >= RES_FROM:
            pill(q, PW - 28, 12, RESULT[p], 42, (255, 255, 255), "r", (20, 11), ORANGE if p == 2 else NAVY)
        im.paste(q, (p * (PW + GAP), 0), mask)
    return im


def with_poster(gen, png):
    last = None
    for last in gen:
        yield last
    last.save(png)


def mj_single(src):
    """MuJoCo 三联母版的第 3 格（共享网络），无文字，第 4-15 s"""
    rd = Reader(src)
    for n in range(360):
        fr = rd.next()
        if n >= 30:
            pan = fr[:, 2000:2960].copy()
            yield Image.fromarray(pan[120:536, 165:861]).resize((1024, 612), Image.LANCZOS)


# ---------------------------------------------------------------- 渲染图
def dark(src, crop, size, x_solid, x_clear, gain):
    """深藏青底，图从 x_solid 起渐显、到 x_clear 全显；整体压向藏青以便与底色衔接"""
    W, H = size; im = Image.open(src).convert("RGB").crop(crop)
    w = int(round(H * im.width / float(im.height))); im = im.resize((w, H), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32) / 255.; navy = np.array(NAVY, np.float32) / 255.
    lum = a.max(2, keepdims=True)
    tone = a * (0.55 * np.array([.80, .90, 1.12], np.float32) + 0.45) * gain
    tone = navy * (1 - lum ** 1.5) * 0.6 + tone * lum ** .9
    cv = np.tile(navy, (H, W, 1)); xs = np.arange(W - w, W)
    t = np.clip((xs - x_solid) / float(x_clear - x_solid), 0, 1); t = (t * t * (3 - 2 * t))[None, :, None]
    cv[:, W - w:W] = cv[:, W - w:W] * (1 - t) + tone * t
    return Image.fromarray((np.clip(cv, 0, 1) * 255).astype(np.uint8))


PAR = (801, 1164, 1481, 1762)                 # 并行仿真俯瞰图的裁切框：只留近处四台机器人，四边不切到相邻机器人；输出仍为 730x642


def images():
    dark(DV + "S1_cover_1800x2000.png", (0, 350, 1500, 1750), (2400, 1350), 1000, 1650, .92).save(OUT + "cover_bg.png")
    dark(DV + "S2_closeup_2400x1600.png", (0, 200, 1800, 1500), (2400, 1350), 960, 1560, .92).save(OUT + "thanks_bg.png")
    Image.open(DV + "S2_closeup_2400x1600.png").convert("RGB").crop((420, 330, 2380, 1398)).save(OUT + "robot.jpg", quality=93)
    Image.open(DV + "S3_overview_2400x1800.png").convert("RGB").crop(PAR).resize((730, 642), Image.LANCZOS).save(OUT + "parallel.jpg", quality=93)


if __name__ == "__main__":
    if WHAT == "par":
        Image.open(DV + "S3_overview_2400x1800.png").convert("RGB").crop(PAR).resize((730, 642), Image.LANCZOS).save(OUT + "parallel.jpg", quality=93)
    if WHAT in ("img", "all"):
        images()
    if WHAT in ("video", "all"):
        todo = sys.argv[3:]
        for src, name, k4 in ((DV + "V1_k3main_r2.mp4", "k3", False), (DV + "V6_k4_example.mp4", "k4", True)):
            if todo and name not in todo or not todo and os.path.exists(OUT + name + '.mp4'):   # 已有的不重做；指定名字则强制重做
                continue
            encode(with_poster(triple(src, k4), OUT + name + "_poster.png"), OUT + name + ".mp4", (VW, VH), 6)
        if not todo or "mujoco" in todo:
            encode(with_poster(mj_single(MJ + "V1_k3main_mujoco.mp4"), OUT + "mujoco_poster.png"), OUT + "mujoco.mp4", (1024, 612), 3)
