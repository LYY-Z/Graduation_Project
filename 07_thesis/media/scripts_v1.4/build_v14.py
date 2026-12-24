"""成片 v1.4 与对比短片 _labeled 版的合成脚本（本机，无需仿真器和 ffmpeg）。
输入：isaac/showcase/clips/ 的 v1.3 分段、isaac/defense_v2/ 与 mujoco/ 的三联短片及 _steps.csv。
编码：OpenCV 的 Media Foundation 写中间文件 -> transcode.ps1（Windows 自带转码器）定码率 -> 把 moov 移到文件头。
用法：python build_v14.py <临时目录> [film|1080|wide|all]
"""
import csv, os, struct, subprocess, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
M = os.path.dirname(HERE); C = M + "/isaac/showcase/clips/"; DV = M + "/isaac/defense_v2/"; MJ = M + "/mujoco/"
TMP = sys.argv[1]; os.makedirs(TMP, exist_ok=True)
W, H, BAR = 1920, 1080, 170
DARK = (28, 31, 36); ACC = (240, 160, 80); INK = (20, 22, 26); ORANGE = (217, 119, 26); GREEN = (95, 212, 110); RED = (176, 58, 46)
NETS = ("整机网络", "对称网络", "共享网络（本文方法）"); COLN = ((160, 165, 172), (27, 73, 110), ORANGE)
OUT = ("速度不达标", "速度不达标", "行驶成功")
FD = "C:/Windows/Fonts/"
_f = {}


def font(sz, bold=True):
    k = (sz, bold)
    if k not in _f:
        _f[k] = ImageFont.truetype(FD + ("Noto Sans SC Bold (TrueType).otf" if bold else "Noto Sans SC (TrueType).otf"), sz)
    return _f[k]


def st(dr, xy, s, sz, fill=(255, 255, 255), anchor="la", sw=3, sf=(0, 0, 0)):
    dr.text(xy, s, font=font(sz), fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=sf)


# ---------- 读写 ----------
def frames(path, idx):
    """按不减的下标序列取帧，返回 RGB 数组"""
    c = cv2.VideoCapture(path); cur = -1; fr = None
    for i in idx:
        while cur < i:
            ok, b = c.read(); assert ok, (path, i)
            fr = cv2.cvtColor(b, cv2.COLOR_BGR2RGB); cur += 1
        yield fr
    c.release()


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
    b = open(src, "rb").read(); top = list(boxes(b, 0, len(b))); g = {t: (a, n) for t, a, h, n in top}
    if g[b"moov"][0] > g[b"mdat"][0]:
        a, n = g[b"moov"]; mv = bytearray(b[a:a + n]); md = g[b"mdat"][0]

        def fix(s, e):
            for t, p, h, m in boxes(mv, s, e):
                if t in (b"trak", b"mdia", b"minf", b"stbl"):
                    fix(p + h, p + m)
                elif t in (b"stco", b"co64"):
                    k = struct.unpack(">I", mv[p + 12:p + 16])[0]; f = ">%d%s" % (k, "I" if t == b"stco" else "Q")
                    v = [x + (n if md <= x < a else 0) for x in struct.unpack_from(f, mv, p + 16)]
                    struct.pack_into(f, mv, p + 16, *v)
        fix(8, n)
        b = b[:md] + bytes(mv) + b[md:a] + b[a + n:]
    open(dst, "wb").write(b)


def encode(gen, dst, size, mbps):
    t1 = f"{TMP}/stage1.mp4"; t2 = f"{TMP}/stage2.mp4"
    w = cv2.VideoWriter(t1, cv2.CAP_MSMF, cv2.VideoWriter_fourcc(*"avc1"), 30, size); assert w.isOpened(); n = 0
    for im in gen:
        a = np.asarray(im); assert a.shape == (size[1], size[0], 3), a.shape
        w.write(cv2.cvtColor(a, cv2.COLOR_RGB2BGR)); n += 1
    w.release()
    win = lambda p: os.path.abspath(p)
    r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", HERE + "/transcode.ps1", win(t1), win(t2), str(int(mbps * 1e6))], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    assert b"can: True" in r.stdout and r.returncode == 0, r.stdout.decode("gbk", "replace")
    faststart(t2, dst); print(os.path.basename(dst), n, "frames", round(n / 30, 2), "s", round(os.path.getsize(dst) / 1e6, 1), "MB", flush=True)


# ---------- 版式 ----------
def bar(im, label, lines):
    dr = ImageDraw.Draw(im); dr.rectangle((0, H - BAR, W, H), fill=DARK)
    dr.text((48, H - BAR + 12), label, font=font(30), fill=ACC)
    for i, l in enumerate(lines):
        assert i < 2 and dr.textlength(l, font=font(36, False)) <= W - 96, l
        dr.text((48, H - BAR + 56 + 50 * i), l, font=font(36, False), fill=(255, 255, 255))
    return im


def single(name, idx, label, lines, res_from=None):
    for j, a in enumerate(frames(C + name, idx)):
        im = bar(Image.fromarray(a), label, lines)
        if res_from is not None and j >= res_from:
            st(ImageDraw.Draw(im), (W - 40, H - BAR - 24), "本回合：行驶成功", 52, fill=GREEN, anchor="rd", sw=4)
        yield im


def names(dr, y, pw, gap, sz, sq):
    for p, n in enumerate(NETS):
        x = p * (pw + gap); tw = dr.textlength(n, font=font(sz)); x0 = x + (pw - tw - sq - 16) // 2; a, d = font(sz).getmetrics()
        yc = y + (a + d) // 2 + 2
        dr.rectangle((x0, yc - sq // 2, x0 + sq, yc + sq // 2), fill=COLN[p]); dr.text((x0 + sq + 16, y), n, font=font(sz), fill=INK)


PW, GAP, Y0 = 632, 12, 176


def compare(panels, title, rate, label, lines, res_from):
    """panels: 逐帧给出 3 个 632x632 画面（无结局文字）"""
    base = Image.new("RGB", (W, H), (255, 255, 255)); dr = ImageDraw.Draw(base)
    dr.text((W // 2, 44), title, font=font(46), fill=INK, anchor="ma"); names(dr, 110, PW, GAP, 44, 34)
    for p in range(3):
        dr.text((p * (PW + GAP) + PW // 2, Y0 + PW + 22), f"该失效组合的平均行驶成功率 {rate[p]}", font=font(36), fill=ORANGE if p == 2 else (40, 44, 52), anchor="ma")
    bar(base, label, lines)
    for j, ps in enumerate(panels):
        im = base.copy(); d = ImageDraw.Draw(im)
        for p in range(3):
            x = p * (PW + GAP); im.paste(Image.fromarray(ps[p]), (x, Y0))
            if j >= res_from:
                st(d, (x + PW - 14, Y0 + PW - 56), OUT[p], 42, fill=GREEN if p == 2 else (255, 255, 255), anchor="rd", sw=4)
        yield im


HOLD = list(range(330)) + [329] * 60          # 第 4-15 s，末帧定格 2 s；定格用没有结局文字的第 329 帧


def film_panels(name, idx=HOLD):
    for a in frames(C + name, idx):
        yield [a[Y0:Y0 + PW, p * (PW + GAP):p * (PW + GAP) + PW] for p in range(3)]


SAME = "三种网络的失效电机、速度指令与初始状态相同。"
TOT = {1: ("0.866", "0.898", "0.932"), 2: ("0.629", "0.735", "0.815"), 3: ("0.306", "0.428", "0.528"), 4: ("0.118", "0.172", "0.244")}
total = lambda k: "失效 %d 个电机的总体行驶成功率：整机 %s、对称 %s、共享 %s。" % ((k,) + TOT[k])
CMP = {  # 短片名: (成片分段, 失效电机, 该失效组合成功率, k)
    "V7_k2_example": ("13_compare_k2_example.mp4", "左后髋、右后轮", ("0.583", "0.653", "0.885"), 2),
    "V1_k3main_r2": ("14_compare_k3.mp4", "左前髋、左前小腿、左后小腿", ("0.317", "0.413", "0.520"), 3),
    "V8_k3_example": ("15_compare_k3_example.mp4", "左后髋、左后大腿、右后轮", ("0.437", "0.525", "0.773"), 3),
    "V6_k4_example": ("16_compare_k4_example.mp4", "左前大腿、左前轮、左后轮、右后轮", ("0.033", "0.175", "0.505"), 4)}
MJR = ("0.347", "0.430", "0.568")             # 同一失效组合在 MuJoCo 中的种子均值，per_class_dev_10000.csv


def cmp_seg(v):
    seg, mot, rate, k = CMP[v]
    return compare(film_panels(seg), "示例回合　失效电机：" + mot, rate, f"三种网络对比 · 失效 {k} 个电机", [SAME, total(k)], 300)


def title_card():
    """失效 4 个电机的三栏动态画面（第 4.5-9.5 s），压暗，上方叠标题"""
    y, h = 60, 510; oy = 500
    for ps in film_panels("16_compare_k4_example.mp4", range(15, 165)):
        im = Image.new("RGB", (W, H), DARK); d = ImageDraw.Draw(im)
        for p in range(3):
            a = (ps[p][y:y + h].astype(np.float32) * 0.78).astype(np.uint8); im.paste(Image.fromarray(a), (p * (PW + GAP), oy))
            d.text((p * (PW + GAP) + PW // 2, oy + h + 10), NETS[p], font=font(34), fill=ACC if p == 2 else (225, 228, 233), anchor="ma")
        d.text((W // 2, 84), "机器人自适应运动控制方法研究与实现", font=font(84), fill=(255, 255, 255), anchor="ma")
        d.rectangle((W // 2 - 80, 226, W // 2 + 80, 234), fill=ORANGE)
        d.text((W // 2, 262), "Go2-W 轮足机器人在 1–4 个电机失效后继续行驶", font=font(46, False), fill=(235, 237, 241), anchor="ma")
        d.text((W // 2, 350), "Isaac Lab 仿真 · 示例回合：失效 4 个电机", font=font(36, False), fill=(190, 196, 205), anchor="ma")
        yield im


def problem():
    """示意图：失效电机改为左前髋、左前小腿、左后小腿，与下一段一致；拉开图例字距"""
    a = next(frames(C + "01_problem_robot.mp4", [100])).copy(); im = Image.fromarray(a); d = ImageDraw.Draw(im)
    def disc(cx, cy, r, fill, edge, ew):
        s = 8; b = im.crop((cx - 45, cy - 45, cx + 45, cy + 45)).resize((90 * s, 90 * s), Image.LANCZOS); q = ImageDraw.Draw(b); c = 45 * s
        q.ellipse((c - r * s, c - r * s, c + r * s, c + r * s), fill=edge); q.ellipse((c - (r - ew) * s, c - (r - ew) * s, c + (r - ew) * s, c + (r - ew) * s), fill=fill)
        im.paste(b.resize((90, 90), Image.LANCZOS), (cx - 45, cy - 45))
    disc(1418, 313, 37, (74, 79, 87), INK, 4); disc(601, 325, 37, RED, RED, 0)
    d.rectangle((1100, 655, 1470, 712), fill=(255, 255, 255))
    for x, t in ((1140, "髋"), (1230, "大腿"), (1320, "小腿"), (1418, "轮")):
        d.text((x, 660), t, font=font(34, False), fill=INK, anchor="ma")
    bar(im, "问题", ["Go2-W 有 4 条腿，每条腿有髋、大腿、小腿、轮 4 个电机，共 16 个。", "行驶中 1–4 个电机突然失效，输出力矩降为零，机器人需要继续行驶。"])
    for _ in range(225):
        yield im


def end_card():
    im = Image.new("RGB", (W, H), (255, 255, 255)); d = ImageDraw.Draw(im)
    d.text((W // 2, 100), "三种网络的行驶成功率", font=font(60), fill=INK, anchor="ma")
    d.text((W // 2, 190), "评测条件：Isaac Lab 仿真平地，失效位置已知，训练第 10000 次迭代。", font=font(34, False), fill=(70, 76, 86), anchor="ma")
    xs = (480, 800, 1120, 1440); d.rounded_rectangle((1290, 266, 1591, 705), 14, fill=(252, 240, 227))
    rows = [("失效电机数", "整机网络", "对称网络", "共享网络"), ("0", "0.968", "0.979", "0.969")] + [(str(k),) + TOT[k] for k in (1, 2, 3, 4)]
    for r, row in enumerate(rows):
        for c, t in enumerate(row):
            hi = c == 3 and r != 1                                   # 无失效一行不突出任何一个数
            d.text((xs[c], 278 + 72 * r), t, font=font(42, r == 0 or hi), fill=ORANGE if hi else (INK if r == 0 or c == 0 else (60, 66, 76)), anchor="ma")
    d.line((330, 339, 1590, 339), fill=(120, 126, 136), width=2)
    d.text((W // 2, 765), "失效 1–4 个电机时，共享网络的行驶成功率均高于整机网络和对称网络。", font=font(46), fill=INK, anchor="ma")
    d.text((W // 2, 855), "失效 2 个和 3 个电机时，比对称网络分别高 8 个和 10 个百分点，", font=font(40), fill=ORANGE, anchor="ma")
    d.text((W // 2, 915), "比整机网络分别高 19 个和 22 个百分点。", font=font(40), fill=ORANGE, anchor="ma")
    for _ in range(300):
        yield im


DEF = "行驶成功：全程保持直立，且失效后平均速度不低于指令的一半。"
FILM = [
    ("片头", title_card),
    ("问题", problem),
    ("红色含义", lambda: single("02_problem_red.mp4", range(150), "问题", ["红色表示失效电机带动的连杆，此处为左前髋、左前小腿、左后小腿。", "片中的失效均发生在第 5 s。"])),
    ("控制回路", lambda: single("03_method_loop.mp4", range(180), "方法", ["策略网络每秒 50 次输出 16 个电机的目标值。", "输入中有 16 位失效标志，指明哪些电机已经失效。"])),
    ("三种网络", lambda: single("04_method_networks.mp4", range(300), "方法", ["本文方法为共享网络，对照为整机网络和对称网络。", "四条腿共用同一个腿网络，各腿的数据共同更新这一组参数。三种网络的训练条件相同。"])),
    ("并行评测", lambda: single("05_parallel_eval.mp4", list(range(150)) + [149] * 30, "评测 · 示意场景", ["每种失效组合评测不少于 100 个回合。", DEF])),
    ("无失效直行", lambda: single("06_nofault_straight.mp4", list(range(105, 210)) + [209] * 15, "无失效行驶 · 直行", ["共享网络按指令直行。", "无失效时，三种网络的行驶成功率均高于 0.96。"])),
    ("无失效转向", lambda: single("07_nofault_turn.mp4", range(120), "无失效行驶 · 转向", ["共享网络按指令边行驶边转向。"])),
    ("无失效斜向", lambda: single("08_nofault_diagonal.mp4", range(120), "无失效行驶 · 斜向", ["共享网络按指令斜向行驶。"])),
    ("失效 1 个", lambda: single("09_k1_shared.mp4", range(240), "失效 1 个电机 · 共享网络", ["第 5 s 左后大腿电机失效，机器人继续行驶。", total(1)], 150)),
    ("失效 2 个", lambda: single("10_k2_shared.mp4", range(240), "失效 2 个电机 · 共享网络", ["第 5 s 左前髋、左前大腿电机失效，机器人继续行驶。", total(2)], 150)),
    ("失效 3 个", lambda: single("11_k3_shared.mp4", range(240), "失效 3 个电机 · 共享网络", ["第 5 s 左前髋、左前小腿、左后小腿电机失效，机器人继续行驶。", total(3)], 150)),
    ("检测器", lambda: single("12_detector.mp4", list(range(300)) + [299] * 45, "失效标志由检测器给出 · 共享网络 · 示例回合", ["检测器根据电机力矩在线给出失效标志，检出延迟中位数 0.06 s。上方为各电机的检出时刻。", "使用检测器时，失效 3 个电机的总体行驶成功率：整机 0.287、对称 0.408、共享 0.514。"], 255)),
    ("对比，失效 2 个", lambda: cmp_seg("V7_k2_example")),
    ("对比，失效 3 个", lambda: cmp_seg("V8_k3_example")),
    ("对比，失效 4 个", lambda: cmp_seg("V6_k4_example")),
    ("结论", end_card)]


def film():
    t = 0
    for name, fn in FILM:
        n = 0
        for im in fn():
            n += 1; yield im
        print(f"  {t / 30:6.1f} s  {n / 30:5.1f} s  {name}", flush=True); t += n


# ---------- 2960x640 短片：去掉原烧录文字，按统一用语重写 ----------
def erase(a, bxs):
    """白字黑边：取黑边与其内白字为掩膜，用周围地面填补"""
    m = np.zeros(a.shape[:2], np.uint8)
    for x0, y0, x1, y1 in bxs:
        g = a[y0:y1, x0:x1]; d = (g.max(2) < 120).astype(np.uint8); d = cv2.morphologyEx(d, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
        w = ((g.min(2) > 228) & (cv2.dilate(d, np.ones((9, 9), np.uint8)) > 0)).astype(np.uint8)
        m[y0:y1, x0:x1] |= cv2.dilate(d | w, np.ones((7, 7), np.uint8))
    return cv2.inpaint(a, m, 3, cv2.INPAINT_TELEA)


def smooth(path):
    r = list(csv.DictReader(open(path, encoding="utf-8-sig"))); cmd = float(r[0]["cmd_speed_mps"])
    return cmd, [np.convolve([float(x[f"v_along_cmd_{n}_mps"]) for x in r], np.ones(10) / 10, mode="same") for n in ("phc", "msym", "lsc")]


def speed_text(v, cmd, sign="−"):
    s = f"{v:.2f}"; s = "0.00" if s == "-0.00" else s
    return f"速度 {s.replace('-', sign)} m/s　指令 {cmd:.2f} m/s"


_tpl = {}


def read_speed(pan, guess, cmd, mj):
    """核对用：在 guess 附近逐个候选渲染，返回与原画面烧录读数最接近者"""
    x1, y0 = 262, 574; crop = pan[y0:636, 8:x1].astype(np.int16).max(2); best = None
    for k in range(-3, 4):
        s = f"{guess + k * 0.01:.2f}"
        key = (s, cmd, mj)
        if key not in _tpl:
            im = Image.new("RGB", (960, 640), (212, 212, 212)); f = font(36)
            if mj:                                 # MuJoCo 短片原来用的是可变字重字体
                f = ImageFont.truetype(FD + "NotoSansSC-VF.ttf", 36); f.set_variation_by_name("Bold")
            ImageDraw.Draw(im).text((20, 626), f"速度 {s} m/s　指令 {cmd:.2f} m/s", font=f, fill=(255, 255, 255), anchor="ld", stroke_width=3, stroke_fill=(0, 0, 0))
            _tpl[key] = np.asarray(im)[y0:636, 8:x1].astype(np.int16).max(2)
        e = np.abs(crop - _tpl[key]).mean()
        if best is None or e < best[0]:
            best = (e, float(s))
    return best


NF = list(range(360)) + [359] * 60             # 第 3-15 s，末帧定格 2 s


def wide_panels(src, steps):
    cmd, sp = smooth(steps); bad = []; mj = "mujoco" in src
    for j, a in enumerate(frames(src, NF)):
        t = 150 + min(599, int(round(min(j, 359) * 50 / 30))); ps, vs = [], []
        for p in range(3):
            pan = a[:, p * 1000:p * 1000 + 960]; v = round(float(sp[p][t]), 2)
            e, old = read_speed(pan, v, cmd, mj)
            if abs(old - v) > 0.004:
                bad.append((j, p, v, old))
            ps.append(pan); vs.append(v)
        yield j, ps, vs, cmd
    print("   速度读数取 csv 的 0.2 s 滑动平均；与原烧录读数不同的有 %d/%d 处" % (len(bad), 3 * len(NF)), bad[:6], flush=True)


HD = 176


def wide(v):
    mj = v == "MJ"; src, steps = (MJ + "V1_k3main_mujoco.mp4", MJ + "V1_k3main_mujoco_steps.csv") if mj else (DV + v + ".mp4", DV + v.replace("_r2", "") + "_steps.csv")
    mot, rate, k = (CMP["V1_k3main_r2"][1], MJR, 3) if mj else CMP[v][1:]
    base = Image.new("RGB", (2960, 640 + HD), (255, 255, 255)); dr = ImageDraw.Draw(base)
    dr.text((1480, 6), f"{'MuJoCo' if mj else 'Isaac Lab'} 仿真　失效 {k} 个电机：{mot}", font=font(52), fill=INK, anchor="ma"); names(dr, 88, 960, 40, 54, 42)
    for j, ps, vs, cmd in wide_panels(src, steps):
        im = base.copy()
        for p in range(3):
            bx = [(8, 572, 545, 638)]
            if v[:2] in ("V6", "V7", "V8"):
                bx.append((8, 118, 520, 158))
            if v[:2] == "V6":
                bx.append((8, 156, 345, 197))
            q = Image.fromarray(erase(ps[p], bx)); d = ImageDraw.Draw(q)
            st(d, (20, 626), speed_text(vs[p], cmd), 36, anchor="ld")
            if v[:2] == "V1":
                st(d, (20, 72), "示例回合", 34)
            st(d, (20, 114), f"该失效组合的平均行驶成功率 {rate[p]}", 30)
            if k == 4:
                st(d, (20, 153), f"失效 4 个电机的总体行驶成功率 {TOT[4][p]}", 28)
            if j >= 330:
                st(d, (940, 626), OUT[p], 44, fill=GREEN if p == 2 else (255, 255, 255), anchor="rd", sw=4)
            im.paste(q, (p * 1000, HD))
        yield im


def mj_1080():
    def panels():
        for j, ps, vs, cmd in wide_panels(MJ + "V1_k3main_mujoco.mp4", MJ + "V1_k3main_mujoco_steps.csv"):
            if j < 30:                                              # 与其余 1080p 短片一致，从第 4 s 开始
                continue
            o = []
            for p in range(3):
                a = erase(ps[p], [(8, 572, 545, 638)])[:, 160:800]
                q = Image.fromarray(a).resize((PW, PW), Image.LANCZOS); d = ImageDraw.Draw(q); t = 3 + min(j, 359) / 30
                st(d, (14, 10), f"{int(round(min(j, 359) * 50 / 30) + 150) * 0.02:.1f} s", 32); st(d, (PW - 14, 10), "1 倍速", 28, anchor="ra")
                st(d, (14, PW - 12), speed_text(vs[p], cmd), 28, anchor="ld"); o.append(np.asarray(q))
            yield o
    return compare(panels(), "MuJoCo 仿真　示例回合　失效电机：" + CMP["V1_k3main_r2"][1], MJR, "三种网络对比 · 失效 3 个电机 · MuJoCo 仿真",
                   [SAME, "第 6–20 s 沿指令方向的平均速度：整机 0.10、对称 0.35、共享 0.75 m/s。"], 300)


if __name__ == "__main__":
    what = sys.argv[2] if len(sys.argv) > 2 else "all"
    if what in ("1080", "all"):
        for v in CMP:
            encode(cmp_seg(v), DV + v + "_labeled_1920x1080.mp4", (W, H), 5)
        encode(mj_1080(), MJ + "V1_k3main_mujoco_labeled_1920x1080.mp4", (W, H), 5)
    if what in ("wide", "all"):
        for v in list(CMP) + ["MJ"]:
            encode(wide(v), (MJ + "V1_k3main_mujoco" if v == "MJ" else DV + v) + "_labeled.mp4", (2960, 640 + HD), 5)
    if what in ("film", "all"):
        encode(film(), M + "/isaac/showcase/showcase_v1.4_1920x1080.mp4", (W, H), 4)
