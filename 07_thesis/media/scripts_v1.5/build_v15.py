"""成片 v1.5：把 v1.4“方法：三种网络”一段的结构图换成答辩 PPT 第 4 页的画法，其余画面不变。
v1.4 每 128 帧一个关键帧、无 B 帧。只重新编码受影响的 3 个关键帧组（第 640-1023 帧），其余编码数据从 v1.4 原样复制。
第 640-704、1005-1023 帧由 v1.4 的脚本从同一批分段重新生成，内容与 v1.4 相同。
输入：showcase_v1.4_1920x1080.mp4、isaac/showcase/clips/、defense/figs/v2/P4_networks.png。
用法：python build_v15.py <临时目录>
"""
import os, re, struct, sys
from itertools import islice
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
sys.path.insert(0, os.path.dirname(HERE) + "/scripts_v1.4")
import build_v14 as V                                             # noqa: E402  临时目录同样取 sys.argv[1]

FIG = os.path.dirname(V.M) + "/defense/figs/v2/P4_networks.png"
SRC = V.M + "/isaac/showcase/showcase_v1.4_1920x1080.mp4"; DST = SRC.replace("v1.4", "v1.5")
A, B, S0, S1 = 640, 1024, 705, 1005                               # 重编码范围；三种网络一段的范围（帧，左闭右开）


def card():
    """图宽 30.56 cm 对应 1760 px，与 v1.4 的图同一比例、同一位置；“本文方法”角标取自原画面"""
    a = next(V.frames(V.C + "04_method_networks.mp4", [150]))
    im = Image.new("RGB", (V.W, V.H), (255, 255, 255))
    g = a[104:188, 1422:1690].copy(); g[g.min(2) > 235] = 255; im.paste(Image.fromarray(g), (1422, 104))
    f = Image.open(FIG).convert("RGB"); f = f.resize((1760, round(1760 * f.height / f.width)), Image.LANCZOS)
    im.paste(f, (80, 198))
    return V.bar(im, "方法", ["本文方法为共享网络，对照为整机网络和对称网络。", "四条腿共用同一个腿网络，各腿的数据共同更新这一组参数。三种网络的训练条件相同。"])


def part():
    c = card(); c.save(V.TMP + "/card.png"); seg = {n: f for n, f in V.FILM}
    names = [n for n, _ in V.FILM]; t = 0
    def rep():
        for _ in range(S1 - S0):
            yield c
    for n in names:                                               # 前面的段只计时长，不解码
        k = {"片头": 150, "问题": 225, "红色含义": 150, "控制回路": 180, "三种网络": 300, "并行评测": 180}[n]
        g = rep() if n == "三种网络" else seg[n]()
        if n == "三种网络":
            assert (t, t + k) == (S0, S1)
        if t + k > A:
            yield from islice(g, max(0, A - t), min(k, B - t))
        t += k
        if t >= B:
            return


def parse(p):
    b = open(p, "rb").read(); r = {}
    def walk(a, e):
        for t, q, h, n in V.boxes(b, a, e):
            r[t] = (q, h, n)
            if t in (b"moov", b"trak", b"mdia", b"minf", b"stbl"):
                walk(q + h, q + n)
    walk(0, len(b)); u = lambda q, k: list(struct.unpack_from(">%dI" % k, b, q))
    q = r[b"stsz"][0]; assert u(q + 12, 1) == [0]; n = u(q + 16, 1)[0]; size = u(q + 20, n)
    q = r[b"stss"][0]; key = [x - 1 for x in u(q + 16, u(q + 12, 1)[0])]
    q = r[b"stco"][0]; ch = u(q + 16, u(q + 12, 1)[0]); q = r[b"stsc"][0]; sc = [u(q + 16 + 12 * i, 3) for i in range(u(q + 12, 1)[0])]
    sm = []; i = 0
    for c, o in enumerate(ch, 1):
        for _ in range([s[1] for s in sc if s[0] <= c][-1]):
            sm.append(b[o:o + size[i]]); o += size[i]; i += 1
    assert i == n and b"ctts" not in r
    q, h, m = r[b"stsd"]; j = b.find(b"avcC", q, q + m); avcc = b[j:j + struct.unpack(">I", b[j - 4:j])[0] - 4]
    return b, r, sm, key, avcc, ch


def splice(new):
    b, r, s, key, av, ch = parse(SRC); _, _, s2, key2, av2, _ = parse(new)
    print("avcC 相同:", av == av2, "| 新片段帧数", len(s2), "关键帧", key2)
    assert av == av2 and len(s2) == B - A and key2[0] == 0 and A in key and B in key and len(ch) == 1
    out = s[:A] + s2 + s[B:]; k = sorted([x for x in key if not A <= x < B] + [A + x for x in key2])
    assert len(k) == len(key)                                     # 关键帧个数不变，索引盒长度不变，偏移不动
    data = b"".join(out); md, mh, mn = r[b"mdat"]; o = ch[0]; assert mh == 8 and md + mn == len(b)   # o：首帧位置，mdat 头后另有 8 字节填充
    h = bytearray(b[:o]); struct.pack_into(">I", h, md, len(data) + o - md)
    struct.pack_into(">%dI" % len(out), h, r[b"stsz"][0] + 20, *map(len, out))
    struct.pack_into(">%dI" % len(k), h, r[b"stss"][0] + 16, *[x + 1 for x in k])
    open(DST, "wb").write(bytes(h) + data)
    print(os.path.basename(DST), len(out), "帧，%.1f MB；原样复制 %d 帧" % ((len(h) + len(data)) / 1e6, len(out) - len(s2)))


if __name__ == "__main__":
    V.encode(part(), V.TMP + "/part.mp4", (V.W, V.H), 4)
    splice(V.TMP + "/part.mp4")
