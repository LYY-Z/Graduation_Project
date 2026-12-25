"""成片 v1.6：在 v1.5 的三段 Isaac“三种网络对比”之后、结论之前插入三段 MuJoCo 画面（失效 2、3、4 个电机），其余画面不变。
v1.5 每 128 帧一个关键帧、无 B 帧。第 0-3779 帧与第 3840-4079 帧的编码数据原样复制；插入点（第 3780 帧）不在关键帧上，
所以结论页开头 60 帧（静止画面）随新增段重新编码。
输入：showcase_v1.5_1920x1080.mp4；render_mujoco.py 的输出目录 <临时目录>/out_V7、out_V1、out_V6。
用法：python build_v16.py <临时目录> <ffmpeg.exe>      （ffmpeg 只用于封装，不重新编码）
"""
import csv, json, os, struct, subprocess, sys
from decimal import Decimal, ROUND_HALF_UP
from itertools import islice
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
sys.path[:0] = [os.path.dirname(HERE) + "/scripts_v1.4", os.path.dirname(HERE) + "/scripts_v1.5"]
import build_v14 as V                                             # noqa: E402  临时目录同样取 sys.argv[1]
from build_v15 import parse                                       # noqa: E402

FF = sys.argv[2]; EXP = os.path.dirname(os.path.dirname(V.M)) + "/05_experiments"
SRC = V.M + "/isaac/showcase/showcase_v1.5_1920x1080.mp4"; DST = SRC.replace("v1.5", "v1.6")
CUT, KEY = 3780, 3840                                             # 结论页首帧；其后第一个关键帧
r3 = lambda x: str(Decimal(str(round(float(x), 6))).quantize(Decimal("0.001"), ROUND_HALF_UP))
NET = ("phc", "msym", "lsc")
_t = json.load(open(EXP + "/sim2sim_mujoco_2026-12-22/results/analysis/report.json", encoding="utf-8"))["table"]
TOT = {k: tuple(r3(next(r["mujoco"] for r in _t if r["k"] == k and r["net"] == n)) for n in NET) for k in (2, 3, 4)}
_c = {r["类"]: r for r in csv.DictReader(open(EXP + "/final_results/favourable_analysis/out/per_class_dev_10000.csv", encoding="utf-8-sig"))}
SEG = {  # 片段: (失效电机数, 失效类, 输出名, pick)
    "V7": (2, "2+15", "V7_k2_mujoco", "pick_V7.json"),
    "V1": (3, "0+8+10", None, "pick.json"),
    "V6": (4, "4+12+14+15", "V6_k4_mujoco", "pick_V6.json")}
MOT = [l + t for t in ("髋", "大腿", "小腿", "轮") for l in ("左前", "右前", "左后", "右后")]


def panels(tag, k):
    d = f"{V.TMP}/out_{tag}/V1_k3main_mujoco"; cmd, sp = V.smooth(d + "_steps.csv")
    for j, a in zip(V.NF[30:], V.frames(d + ".mp4", V.NF[30:])):  # 第 4-15 s，末帧定格 2 s
        t = 150 + min(599, int(round(j * 50 / 30))); o = []
        for p in range(3):
            q = Image.fromarray(a[:V.PW, p * 1000:p * 1000 + V.PW]); e = ImageDraw.Draw(q)
            V.st(e, (14, 14), f"{t * 0.02:.1f} s", 32); V.st(e, (V.PW - 14, 14), "1 倍速", 28, anchor="ra")
            if t >= 250:
                V.st(e, (V.PW // 2, 14), f"{k} 个电机失效", 32, fill=V.RED, anchor="ma", sf=(255, 255, 255))
            V.st(e, (14, V.PW - 14), V.speed_text(float(sp[p][t]), cmd), 28, anchor="ld"); o.append(np.asarray(q))
        yield o


def seg(tag):
    k, cls, _, pick = SEG[tag]; r = _c[cls]; P = json.load(open(V.MJ + pick, encoding="utf-8"))
    assert [P["outcome"][n] for n in NET] == ["slow", "slow", "ok"]           # 与 V.OUT 的结局标签一致
    mot = "、".join(MOT[int(i)] for i in cls.split("+")); assert mot == r["电机"], (mot, r["电机"])
    rate = [r3(r["MuJoCo" + n]) for n in ("整机", "对称", "共享")]; print(tag, mot, rate, TOT[k], flush=True)
    return V.compare(panels(tag, k), "MuJoCo 仿真　示例回合　失效电机：" + mot, rate, f"换仿真器验证 · MuJoCo · 失效 {k} 个电机",
                     ["MuJoCo 中失效 %d 个电机的总体行驶成功率：整机 %s、对称 %s、共享 %s。" % ((k,) + TOT[k])], 300)


def part():
    for t in SEG:
        yield from seg(t)
    yield from islice(V.end_card(), KEY - CUT)


def annexb(smp, avcc, key):
    """MP4 样本（4 字节长度前缀）转为 Annex B，关键帧前补 SPS/PPS"""
    q = 6; ps = b""
    for cnt in (avcc[5] & 31, None):
        if cnt is None:
            cnt = avcc[q]; q += 1
        for _ in range(cnt):
            n = struct.unpack_from(">H", avcc, q)[0]; ps += b"\0\0\0\1" + avcc[q + 2:q + 2 + n]; q += 2 + n
    o = []
    for i, s in enumerate(smp):
        a = 0
        if i in key:
            o.append(ps)
        while a < len(s):
            n = struct.unpack_from(">I", s, a)[0]; o.append(b"\0\0\0\1" + s[a + 4:a + 4 + n]); a += 4 + n
    return b"".join(o)


def splice(new):
    _, _, s, key, av, _ = parse(SRC); _, _, s2, key2, av2, _ = parse(new)
    assert av == av2 and av[:4] == b"avcC"; av = av2 = av[4:]
    print("avcC 相同:", av == av2, "| 新片段帧数", len(s2)); assert av == av2 and key2[0] == 0 and KEY in key and av[4] & 3 == 3
    out = s[:CUT] + s2 + s[KEY:]; d = CUT + len(s2) - KEY
    ks = {x for x in key if x < CUT} | {CUT + x for x in key2} | {x + d for x in key if x >= KEY}
    raw = V.TMP + "/all.h264"; open(raw, "wb").write(annexb(out, av, ks))
    subprocess.run([FF, "-y", "-v", "error", "-r", "30", "-f", "h264", "-i", raw, "-c", "copy", "-an", "-video_track_timescale", "30000", "-movflags", "+faststart", DST], check=True)
    os.remove(raw); print(os.path.basename(DST), len(out), "帧，%.1f MB；原样复制 %d 帧" % (os.path.getsize(DST) / 1e6, len(out) - len(s2)))


if __name__ == "__main__":
    for t, v in SEG.items():
        if v[2] and not os.path.exists(V.MJ + v[2] + "_labeled_1920x1080.mp4"):
            V.encode(seg(t), V.MJ + v[2] + "_labeled_1920x1080.mp4", (V.W, V.H), 5)
    if not os.path.exists(V.TMP + "/part.mp4"):
        V.encode(part(), V.TMP + "/part.mp4", (V.W, V.H), 4)
    splice(V.TMP + "/part.mp4")
