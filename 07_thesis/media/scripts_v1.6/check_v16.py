"""核对 v1.6：原有各段与 v1.5 逐帧比较（全部帧），新增段每段抽 3 帧存到 check_frames/。用法：python check_v16.py"""
import os
import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); S = os.path.dirname(HERE) + "/isaac/showcase/showcase_v1.%d_1920x1080.mp4"
a, b = cv2.VideoCapture(S % 5), cv2.VideoCapture(S % 6); N = 1170; CUT = 3780
print("帧数", a.get(7), b.get(7), "帧率", b.get(5), "尺寸", b.get(3), b.get(4)); os.makedirs(HERE + "/check_frames", exist_ok=True)
T = [0, 5, 12.5, 17.5, 23.5, 33.5, 39.5, 43.5, 47.5, 51.5, 59.5, 67.5, 75.5, 87, 100, 113, 126, 136]
i = 0; st = {}
for j in range(int(b.get(7))):
    ok, y = b.read(); assert ok, j
    if CUT <= j < CUT + N:
        k, r = divmod(j - CUT, 390)
        if r in (60, 210, 385):
            cv2.imencode(".png", y)[1].tofile(HERE + f"/check_frames/k{k + 2}_{r / 30:04.1f}s.png")
        continue
    ok, x = a.read(); assert ok, i
    s = max(q for q in range(17) if T[q] * 30 <= i); d = cv2.absdiff(x, y); e = st.setdefault(s, [0, 0, 0, 0.0]); m = int(d.max())
    e[0] += 1; e[1] += m == 0; e[2] = max(e[2], m); e[3] = max(e[3], float(d.mean())); i += 1
assert i == 4080 and not a.read()[0] and not b.read()[0]
for s, e in st.items():
    print(f"v1.5 第 {T[s]:5.1f}-{T[s + 1]:5.1f} s：{e[0]} 帧，逐像素相同 {e[1]} 帧，最大像素差 {e[2]}，最大帧均差 {e[3]:.3f}")
