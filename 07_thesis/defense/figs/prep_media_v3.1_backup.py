# -*- coding: utf-8 -*-
"""把录像方交来的静帧裁切、标注、压缩成幻灯片用的 JPEG（单张不超过约 500 KB）。
来源：07_thesis/media/isaac/defense_v2/（说明见 07_thesis/media/README.md）；输出：figs/v2/media/。
来源目录不存在时什么都不做（幻灯片脚本按没有素材的版面出）。"""
import io, os, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.normpath(os.path.join(HERE, "..", "..", "media", "isaac", "defense_v2"))
OUT = os.path.join(HERE, "v2", "media")
FONT = r"C:\Windows\Fonts\msyh.ttc"
INK, RED = (26, 26, 26), (176, 58, 46)
LIMIT = 500 * 1024
POSTER_T = 11.0          # 封面帧取视频里的第几秒（回合时间）


def save(im, name, q=88):
    path = os.path.join(OUT, name)
    while True:
        im.convert("RGB").save(path, "JPEG", quality=q, optimize=True, progressive=True)
        if os.path.getsize(path) <= LIMIT or q <= 60:
            break
        q -= 4
    print("%-28s %4d x %-4d  %3d KB  q=%d" % (name, im.width, im.height, os.path.getsize(path) // 1024, q))


def cover(im, aspect, cx=0.5, cy=0.5):
    """按宽高比居中（或偏心）裁切"""
    w, h = im.size
    if w / float(h) > aspect:
        nw = int(round(h * aspect)); x0 = int(round((w - nw) * cx)); return im.crop((x0, 0, x0 + nw, h))
    nh = int(round(w / aspect)); y0 = int(round((h - nh) * cy)); return im.crop((0, y0, w, y0 + nh))


def main():
    if not os.path.isdir(SRC):
        print("没有素材目录，跳过：", SRC); return
    if not os.path.isdir(OUT):
        os.makedirs(OUT)
    op = lambda n: Image.open(os.path.join(SRC, n)).convert("RGB")

    # S1 封面右侧：页面上 5.733 x 7.5 英寸
    im = cover(op("S1_cover_1800x2000.png"), 5.733 / 7.5, cx=0.62)
    save(im.resize((1376, 1800), Image.LANCZOS), "S1_cover.jpg")

    # S2 机器人近景：裁到 3:2 并放大机器人，在左后腿上标关节名（页面上 7.0 x 4.667 英寸，18 磅字）
    x0, y0, x1, y1 = 590, 300, 2150, 1340
    im = op("S2_closeup_2400x1600.png").crop((x0, y0, x1, y1))
    d = ImageDraw.Draw(im)
    px = (x1 - x0) / 7.0 / 72.0                    # 每磅多少像素
    f = ImageFont.truetype(FONT, int(round(18 * px)))
    lw = max(2, int(round(1.2 * px)))
    # (文字, 颜色, 文字锚点, 文字对齐, 引线起点, 引线终点)，坐标为原图像素
    labels = [
        (u"髋（失效）", RED, (900, 420), "mb", (930, 432), (1070, 660)),
        (u"髋", INK, (1345, 395), "mb", (1345, 405), (1345, 520)),
        (u"大腿", INK, (1640, 455), "lm", (1630, 462), (1462, 578)),
        (u"小腿（失效）", RED, (1650, 745), "lm", (1640, 750), (1512, 750)),
        (u"轮", INK, (1720, 890), "lm", (1710, 895), (1612, 895)),
    ]
    for t, col, (tx, ty), anc, a, b in labels:
        d.line([(a[0] - x0, a[1] - y0), (b[0] - x0, b[1] - y0)], fill=col, width=lw)
        r = lw * 2
        d.ellipse([b[0] - x0 - r, b[1] - y0 - r, b[0] - x0 + r, b[1] - y0 + r], fill=col)
        d.text((tx - x0, ty - y0), t, font=f, fill=col, anchor=anc)
    save(im, "S2_robot.jpg")

    # S3 并行环境俯瞰
    # 裁出十余台放大，页面上 4.08 x 3.62 英寸（第 2.3 版：下方让出一行给训练与评测规模）
    save(op("S3_overview_2400x1800.png").crop((520, 780, 1440, 1596)), "S3_parallel.jpg")

    # 三联帧（2960 x 640）：V1 第 5.2 s 帧作第 6 页的视频封面；V1、V2、V4 末帧放备用页
    # 第 6 页的视频封面：V1 视频第 11.0 s 的一帧（视频内容为第 3–15 s，30 帧/秒；此时速度差已拉开，画面上没有结局文字）
    import cv2
    cap = cv2.VideoCapture(os.path.join(SRC, "V1_k3main.mp4"))
    cap.set(cv2.CAP_PROP_POS_FRAMES, int(round((POSTER_T - 3.0) * cap.get(cv2.CAP_PROP_FPS))))
    ok, fr = cap.read(); cap.release()
    if not ok:
        raise RuntimeError("读不到 V1 视频帧")
    save(Image.fromarray(fr[:, :, ::-1]).resize((2590, 560), Image.LANCZOS), "V1_poster.jpg")
    for src, dst in (("V1_k3main_lastframe.png", "V1_last.jpg"),
                     ("V2_k3opp_lastframe.png", "V2_last.jpg"), ("V4_k2_lastframe.png", "V4_last.jpg")):
        save(op(src).resize((2590, 560), Image.LANCZOS), dst)
    # V3 单画面：第 5.2 s 帧（带字）与不带字的末帧（裁成 3:2）
    save(op("V3_k4fail_t5.2s.png"), "V3_t52.jpg")
    save(cover(op("V3_k4fail_lsc_lastframe_clean_1280x720.png"), 1.5), "V3_last.jpg")
    # S4 总结页：V1 回合共享网络不带字的末帧（16:9）
    # 裁近到机器人约占画面宽度一半，页面上 4.1 x 2.6 英寸
    im = op("V1_k3main_lsc_lastframe_clean_1280x720.png")
    save(im.crop((330, 170, 330 + 631, 170 + 400)).resize((1262, 800), Image.LANCZOS), "S4_final.jpg")
    # B7a：MuJoCo 回放的三格末帧（07_thesis/media/mujoco/）
    mj = os.path.join(SRC, "..", "..", "mujoco", "V1_k3main_mujoco_lastframe.png")
    save(Image.open(mj).convert("RGB").resize((2590, 560), Image.LANCZOS), "MJ_last.jpg")
    # B11：同一回合里共享网络失效前（第 4 s）与失效后（第 8 s）的画面，取自 V1 视频右格
    cap = cv2.VideoCapture(os.path.join(SRC, "V1_k3main.mp4"))
    for t_, dst in ((4.0, "V1_leg_t4.jpg"), (8.0, "V1_leg_t8.jpg")):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(round((t_ - 3.0) * cap.get(cv2.CAP_PROP_FPS))))
        ok, fr = cap.read()
        if not ok:
            raise RuntimeError("读不到 V1 视频帧")
        save(Image.fromarray(fr[:, 2000:2960, ::-1]), dst)
    cap.release()
    # B15d：失效 4 个电机的示例，三种网络的关键帧到位后自动裁入（没有时跳过）
    import glob
    for n_, tag in (("plain", "phc"), ("sym", "msym"), ("leg", "lsc")):
        c_ = sorted(glob.glob(os.path.join(SRC, "V6_k4_example_%s_lastframe*.png" % tag)))
        if c_:
            im_ = Image.open(c_[0]).convert("RGB"); w_, h_ = im_.size; tw = int(round(h_ * 1.5))
            save(im_.crop(((w_ - tw) // 2, 0, (w_ - tw) // 2 + tw, h_)).resize((960, 640), Image.LANCZOS), "V6_%s.jpg" % n_)
    # 第 6 页曲线用的逐步数据原样复制一份，便于离开素材目录也能重画
    for n in ("V1_k3main_steps.csv",):
        io.open(os.path.join(OUT, n), "wb").write(io.open(os.path.join(SRC, n), "rb").read())


if __name__ == "__main__":
    main()
