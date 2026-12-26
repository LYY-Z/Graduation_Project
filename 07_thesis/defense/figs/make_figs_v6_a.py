# -*- coding: utf-8 -*-
"""答辩 PPT 第 6 版第 2–7 页的图：渲染图裁切与第 4 页缩略柱图，输出 figs/v6/a_*。渲染图来源见 07_thesis/media/README.md，只裁切不改内容。
用法：D:/sortware/Python/Install/python.exe make_figs_v6_a.py"""
import io, json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "v6"); MED = os.path.normpath(os.path.join(HERE, "..", "..", "media"))
FD = json.load(io.open(os.path.join(HERE, "defense_fig_data.json"), encoding="utf-8"))
KEY = os.path.join(MED, "isaac", "showcase", "paper_keyframes")


def crop(src, box, name, w):
    im = Image.open(src).convert("RGB").crop(box)
    if im.size[0] > w:
        im = im.resize((w, int(round(w * im.size[1] / float(im.size[0])))), Image.LANCZOS)
    im.save(os.path.join(OUT, name), quality=93)


def minibars():
    """第 4 页：失效 2、3、4 个电机的行驶成功率（第 10000 次迭代，开发集）"""
    plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Microsoft YaHei"], "font.size": 14, "text.color": "#1F2430", "xtick.color": "#1F2430"})
    fig = plt.figure(figsize=(2.41, 1.5)); ax = fig.add_axes([0.01, 0.185, 0.98, 0.62])
    for j, (k, c) in enumerate([("plain", "#8C9099"), ("sym", "#244094"), ("leg", "#E0661A")]):
        for i, n in enumerate((2, 3, 4)):
            v = float(FD["main"]["mean"][k][n]) * 100; ax.bar(i + (j - 1) * 0.27, v, 0.25, color=c)
            if k == "leg":
                ax.text(i + 0.27, v + 2, "%.1f%%" % v, ha="center", va="bottom", fontsize=14, family="Arial")
    ax.set_xlim(-0.45, 2.75); ax.set_ylim(0, 100); ax.set_yticks([]); ax.set_xticks([0, 1, 2]); ax.set_xticklabels([u"2 个", u"3 个", u"4 个"]); ax.tick_params(length=0, pad=3)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    for x, n, c in ((0.03, u"整机", "#8C9099"), (0.37, u"对称", "#244094"), (0.71, u"共享", "#E0661A")):
        fig.patches.append(plt.Rectangle((x, 0.875), 0.055, 0.085, transform=fig.transFigure, color=c)); fig.text(x + 0.075, 0.915, n, va="center", fontsize=14)
    fig.savefig(os.path.join(OUT, "a_minibars.png"), dpi=300); plt.close(fig)


crop(os.path.join(MED, "isaac", "showcase", "stills", "H2_nofault_turn_8s_2400x1600.png"), (180, 430, 1760, 1420), "a_robot.jpg", 1400)
crop(os.path.join(KEY, "V1_lsc_t04.0s_1920x1080.png"), (590, 210, 1340, 840), "a_before.jpg", 750)
crop(os.path.join(KEY, "V1_lsc_t08.0s_1920x1080.png"), (590, 250, 1340, 880), "a_after.jpg", 750)
crop(os.path.join(MED, "mujoco", "V1_k3main_mujoco_lsc_t5.2s_clean_1280x720.png"), (457, 213, 903, 588), "a_mujoco.jpg", 750)
crop(os.path.join(MED, "isaac", "defense_v2", "S1_cover_1800x2000.png"), (530, 740, 1530, 1420), "a_stand.jpg", 1400)
minibars()
print("ok")
