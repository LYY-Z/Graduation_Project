"""12-07: write index.md per video folder + 00_README.md + VERIFY.txt (ffprobe of every mp4). Usage: python3 mk_index.py <manifest> <out_dir>"""
import os
import subprocess
import sys

MAN, OUT = sys.argv[1:3]
GAP = {"01_基本运动能力": "新候选：组合指令 / 静止保持（印象①④）；卡片 7（偏航）",
       "02_外部扰动": "卡片 2（侧向 vs 前后不对称）；印象②",
       "03_内部扰动_电机": "卡片 4（轮足冗余）；印象③ 的非单调",
       "04_自适应开关_gram对zero": "卡片 1（GRAM 门控：zero 何时比部署好）",
       "05_组合扰动": "卡片 3（组合交互，E3.1）",
       "06_三模型对比": "K1 / M0 / K2 对照：哪些弱点是 GRAM 特有、哪些是共有",
       "07_社区策略K2": "K2 基线：社区标准策略有没有同样的弱点",
       "08_学生印象_M2故障模型": "印象核对：学生手动试的是 M2（不是 K1）",
       "09_随机搜索发现": "随机场景搜索（G6）找到的失败簇；卡片 1、3 的新证据"}
rows = {}
for line in open(MAN, encoding="utf-8"):
    line = line.strip()
    if not line or line.startswith("#"):
        continue
    folder, name, title, detail, panels = [x.strip() for x in line.split("|")]
    rows.setdefault(folder, []).append((name, title, detail, panels))
ver, nok, nbad = [], 0, 0
for folder, items in sorted(rows.items()):
    d = os.path.join(OUT, folder)
    if not os.path.isdir(d):
        continue
    L = [f"# {folder}", "", f"对应的候选 gap / 问题：{GAP.get(folder, '—')}", "",
         "数字说明：除注明外为 2048 只评估、种子 1、部署模式的存活率（单种子；多种子判定见 capability_map 的 verdict）。"
         "视频是单只机器狗重放一次，结果可能与评估的平均不同；K1 / M0 / M2 用 w_play（推 = 0.2 s 的力），K2 用评估脚本同样的注入（推 = 瞬时速度变化）。",
         "", "| 文件 | 看什么 | 实测数字 | 对哪个 gap 有什么含义 |", "|---|---|---|---|"]
    for name, title, detail, panels in items:
        f = os.path.join(d, name + ".mp4")
        if not os.path.isfile(f):
            continue
        L.append(f"| {name}.mp4 | {title}（面板：{'、'.join(p.split('=')[1].strip() for p in panels.split(';') if '=' in p)}） | {detail} | {GAP.get(folder, '—')} |")
    open(os.path.join(d, "index.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
for root, _, fs in os.walk(OUT):
    for fn in sorted(fs):
        if fn.endswith(".mp4"):
            p = os.path.join(root, fn)
            r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration,size", "-of", "compact=p=0:nk=1", p],
                               capture_output=True, text=True)
            ok = r.returncode == 0 and r.stdout.strip() != ""
            nok += ok; nbad += (not ok)
            ver.append(f"{'OK  ' if ok else 'BAD '} {os.path.relpath(p, OUT)} | {r.stdout.strip()}")
open(os.path.join(OUT, "VERIFY.txt"), "w", encoding="utf-8").write(f"ffprobe: {nok} ok, {nbad} bad\n" + "\n".join(ver) + "\n")
print(f"index written; ffprobe {nok} ok {nbad} bad")
