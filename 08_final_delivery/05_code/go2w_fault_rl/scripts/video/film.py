"""Showcase film: segments (1920x1080, 30 fps, H.264, captions burnt in) + concatenation. Usage: film.py <tag> [segment ids...]
Numbers in the captions: 05_experiments/final_results/RESULTS_DIGEST.CN.md (readout_2026-12-22b), sections 2 and 6; per-class numbers: picks json."""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
import vidpipe as vp
from vidpipe import V, font, stroke_text, OUTC, RED, ONSET, CN, NETS

W, H, BAR = 1920, 1080, 170
DARK = (28, 31, 36); ACC = (240, 160, 80); COLN = {"phc": (160, 165, 172), "msym": (27, 73, 110), "lsc": (217, 119, 26)}
SRC = os.environ.get("VID_SRC", "b2")


def enc(path):
    return subprocess.Popen(["/usr/bin/ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-an",
                             "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p", "-g", "60", "-movflags", "+faststart", "-threads", "4", path], stdin=subprocess.PIPE)


def frames(path, w, h, idx):
    """yield the frames idx (non-decreasing list of source indices) of a video"""
    p = subprocess.Popen(["/usr/bin/ffmpeg", "-loglevel", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, bufsize=w * h * 3 * 4)
    cur = -1; fr = None
    for i in idx:
        while cur < i:
            b = p.stdout.read(w * h * 3)
            if len(b) < w * h * 3:
                break
            fr = np.frombuffer(b, np.uint8).reshape(h, w, 3); cur += 1
        yield fr
    p.stdout.close(); p.kill()


def bar(im, label, lines):
    dr = ImageDraw.Draw(im); dr.rectangle((0, H - BAR, W, H), fill=DARK)
    dr.text((48, H - BAR + 12), label, font=font(30), fill=ACC)
    assert len(lines) <= 2, lines
    for i, l in enumerate(lines[:2]):
        assert dr.textlength(l, font=font(36, False)) <= W - 96, ("caption too wide", l)
        dr.text((48, H - BAR + 56 + 50 * i), l, font=font(36, False), fill=(255, 255, 255))
    return im


def write(name, gen, D):
    fn = f"{D}/film/clips/{name}.mp4"; e = enc(fn); n = 0
    for im in gen:
        a = np.asarray(im.convert("RGB"), np.uint8)
        if n < 6:                                   # short fade-in from black
            a = (a.astype(np.float32) * (n + 1) / 7).astype(np.uint8)
        e.stdin.write(a.tobytes()); n += 1
    e.stdin.close(); e.wait(); print("[film]", name, n, "frames", round(os.path.getsize(fn) / 1e6, 2), "MB", flush=True)
    return {"file": f"clips/{name}.mp4", "sec": round(n / 30, 1), "mb": round(os.path.getsize(fn) / 1e6, 2)}


def still(img, label, lines, secs, bg=(255, 255, 255), cover=False):
    cv = Image.new("RGB", (W, H), bg); aw, ah = W, H - BAR
    if img is not None:
        img = img.convert("RGBA")
        if cover:
            s = max(aw / img.width, ah / img.height)
        else:
            s = min((aw - 160) / img.width, (ah - 100) / img.height)
        im2 = img.resize((int(img.width * s), int(img.height * s)), Image.LANCZOS)
        cv.paste(im2, ((aw - im2.width) // 2, (ah - im2.height) // 2), im2)
    bar(cv, label, lines)
    for _ in range(int(secs * 30)):
        yield cv


def card(title, sub, secs, rows=None):
    cv = Image.new("RGB", (W, H), (255, 255, 255)); dr = ImageDraw.Draw(cv)
    y = 300 if rows is None else 190
    dr.text((W // 2, y), title, font=font(72 if rows is None else 56), fill=(20, 22, 26), anchor="ma")
    for i, l in enumerate(sub):
        dr.text((W // 2, y + (130 if rows is None else 90) + 62 * i), l, font=font(40, False), fill=(70, 76, 86), anchor="ma")
    if rows:
        y0 = y + 90 + 62 * len(sub) + 50; xs = [480, 820, 1130, 1440]
        for r, row in enumerate(rows):
            for c, t in enumerate(row):
                col = (20, 22, 26) if r == 0 or c == 0 else ((217, 119, 26) if c == 3 else (60, 66, 76))
                dr.text((xs[c], y0 + 70 * r), t, font=font(40, r == 0 or c == 3), fill=col, anchor="ma")
            if r == 0:
                dr.line((240, y0 + 60, 1760, y0 + 60), fill=(120, 126, 136), width=2)
    for _ in range(int(secs * 30)):
        yield cv


def nz(v):       # no "-0.00" on screen
    return 0.0 if abs(v) < 0.005 else float(v)


def series(it):
    z = np.load(it["traj"]); k = list(z["ids"]).index(it["env"]); c = z["cmd"][:, k, :2]; cn = np.linalg.norm(c, axis=1)
    al = (z["vb"][:, k, :2] * c).sum(1) / np.maximum(cn, 1e-6); al = np.convolve(al, np.ones(10) / 10, mode="same"); alive = z["alive"][:, k]
    return cn, al, alive, int(np.nonzero(alive)[0].max())


def clip(it, raw, label, lines, hold=1.5, det=None):
    t0, t1 = it["t0"], it["t1"]; nsrc = t1 - t0; nout = int(round(nsrc * 30 / 50)); src = [min(nsrc - 1, int(round(j * 50 / 30))) for j in range(nout)]
    cn, al, alive, last = series(it); nd = len(it["dead"]); cv = None
    for j, fr in enumerate(frames(raw, W, H, src)):
        t = t0 + src[j]; ts = min(t, last); cv = Image.fromarray(fr); dr = ImageDraw.Draw(cv)
        stroke_text(dr, (40, 28), f"{t * 0.02:.1f} s", font(52)); stroke_text(dr, (W - 40, 28), "1 倍速", font(44), anchor="ra")
        stroke_text(dr, (40, H - BAR - 24), f"速度 {nz(al[ts] if t <= last else 0.0):.2f} m/s　指令 {cn[ts]:.2f} m/s", font(44), anchor="ld")
        if nd and t >= ONSET:
            stroke_text(dr, (W // 2, 28), f"{nd} 个电机失效" + ("　失效时刻 5.00 s" if det else ""), font(52), fill=RED, anchor="ma", sw=3, sf=(255, 255, 255))
        if det:
            y = 104
            for nm, st in det:
                if t >= st:
                    stroke_text(dr, (W // 2, y), f"检测器检出 {nm}　{st * 0.02:.2f} s", font(40), fill=(20, 90, 50), anchor="ma", sw=3, sf=(255, 255, 255)); y += 54
        bar(cv, label, lines); yield cv
    o = it.get("outcome_text", "存活，速度不达标" if it["outcome"] == OUTC[1] else it["outcome"])
    stroke_text(ImageDraw.Draw(cv), (W - 40, H - BAR - 24), "本回合：" + o, font(52), anchor="rd", sw=4)
    for _ in range(int(hold * 30)):
        yield cv


def panel3(fr, it, n, t, ser, final, P=632):
    """v1.1: square panel (centre 720x720 of the 1280x720 frame) for the three-panel segments of the film"""
    im = Image.fromarray(fr[:, 280:1000]).resize((P, P), Image.LANCZOS); dr = ImageDraw.Draw(im)
    cn, al, alive, last = ser; ts = min(t, last); f = font(28)
    stroke_text(dr, (14, 10), f"{t * 0.02:.1f} s", font(32)); stroke_text(dr, (P - 14, 10), "1 倍速", f, anchor="ra")
    stroke_text(dr, (14, P - 12), f"速度 {nz(al[ts] if t <= last else 0.0):.2f} m/s　指令 {cn[ts]:.2f} m/s", f, anchor="ld")
    nd = len(it["dead"])
    if nd and t >= ONSET:
        stroke_text(dr, (P // 2, 10), f"{nd} 个电机失效", font(32), fill=RED, anchor="ma", sw=3, sf=(255, 255, 255))
    if final:
        stroke_text(dr, (P - 14, P - 56), it["outcome_show"][n], font(36), anchor="rd", sw=4)
    return im


def three(it, D2, label, lines, note):
    nets = NETS; t0, t1 = it["t0"], it["t1"]; nsrc = t1 - t0; nout = int(round(nsrc * 30 / 50)); src = [min(nsrc - 1, int(round(j * 50 / 30))) for j in range(nout)] + [nsrc - 1] * 60
    ser = {n: vp.series(it, n, D2) for n in nets}; gens = {n: frames(f"{D2}/raw2/{it['id']}_{n}.mp4", 1280, 720, src) for n in nets}
    it = dict(it); it["outcome_show"] = {n: {OUTC[0]: "行驶成功", OUTC[1]: "存活，速度不达标", OUTC[2]: "未保持直立"}[it["outcome"][n]] for n in nets}
    pw, gap, y0 = 632, 12, 176          # 3 * 632 + 2 * 12 = 1920; block (title, names, panels, rates) centred above the caption bar
    base = Image.new("RGB", (W, H), (255, 255, 255)); dr = ImageDraw.Draw(base)
    dr.text((W // 2, 44), note, font=font(46), fill=(20, 22, 26), anchor="ma")
    for p, n in enumerate(nets):
        x = p * (pw + gap); tw = dr.textlength(CN[n], font=font(44)); x0 = x + (pw - tw - 50) // 2
        dr.rectangle((x0, 122, x0 + 34, 156), fill=COLN[n]); dr.text((x0 + 50, 110), CN[n], font=font(44), fill=(20, 22, 26))
        dr.text((x + pw // 2, y0 + pw + 14), f"该类 100 个回合的行驶成功率 {it['rate'][n]:.2f}", font=font(34), fill=(40, 44, 52), anchor="ma")
    bar(base, label, lines)
    for j in range(len(src)):
        cv = base.copy()
        for p, n in enumerate(nets):
            cv.paste(panel3(next(gens[n]), it, n, t0 + src[j], ser[n], j >= nout, pw), (p * (pw + gap), y0))
        yield cv


def plain(raw, n50, label, lines):
    nout = int(round(n50 * 30 / 50)); src = [min(n50 - 1, int(round(j * 50 / 30))) for j in range(nout)]
    for j, fr in enumerate(frames(raw, W, H, src)):
        cv = Image.fromarray(fr); dr = ImageDraw.Draw(cv); t = 200 + src[j]
        stroke_text(dr, (40, 28), f"{t * 0.02:.1f} s", font(52)); stroke_text(dr, (W - 40, 28), "1 倍速", font(44), anchor="ra")
        bar(cv, label, lines); yield cv


def main(tag, only):
    D = f"{V}/{tag}"; D2 = f"{V}/{SRC}"; A = f"{D}/assets"; os.makedirs(f"{D}/film/clips", exist_ok=True)
    g = {it["id"]: it for it in json.load(open(f"{D}/picks3.json"))["items"]}; g2 = {it["id"]: it for it in json.load(open(f"{D2}/picks2.json"))["items"]}
    cm = lambda it: f"指令 (v_x, v_y, ω_z) = ({it['cmd'][0]:.2f}, {it['cmd'][1]:.2f}, {it['cmd'][2]:.2f})"
    dt = g["DT"]; det = sorted([(vp.cn_motors(str(vp.ACT.index(j))), s) for j, s in dt["det_step"].items()], key=lambda x: x[1])
    k = lambda i: f"{D}/raw/{i}.mp4"
    segs = [
        ("00_title", lambda: card("机器人自适应运动控制方法研究与实现", ["Go2-W 轮足机器人在 1–4 个电机失效后继续行驶", "Isaac Lab 仿真 · 全部画面为仿真回放"], 4)),
        ("01_problem_robot", lambda: still(Image.open(f"{A}/P2_robot.png"), "问题", ["Go2-W 有 4 条腿，每条腿有髋、大腿、小腿、轮 4 个电机，共 16 个。",
                                                                                "研究的情形：行驶中 1–4 个电机失效，输出力矩突降为零。"], 8)),
        ("02_problem_red", lambda: still(Image.open(f"{A}/S2_closeup.png"), "问题", ["画面中染红的连杆由失效电机带动（此处为左前髋、左前小腿、左后小腿）。",
                                                                                 "本片所有失效都发生在回合的第 5 s，每个回合长 20 s。"], 7, cover=True)),
        ("03_method_loop", lambda: still(Image.open(f"{A}/P3_loop_wide.png"), "方法", ["策略网络每秒 50 次输出 16 个电机的目标值。",
                                                                                   "输入中有 16 位失效标志，指明哪些电机已经失效。"], 8)),
        ("04_method_networks", lambda: still(Image.open(f"{A}/P4_networks.png"), "方法", ["比较三种策略网络结构：整机网络、对称网络、共享网络（四条腿共用一个腿网络）。",
                                                                                      "三种网络训练条件相同，均取第 10000 次迭代的模型。"], 10)),
        ("05_parallel_eval", lambda: plain(k("OV"), 250, "评测", ["评测在并行仿真中进行，每个失效类 100 个回合。此处为拼出的示意场景（48 台）：",
                                                                 "其中 12 台在第 5 s 失效 3 个电机（红色），其余无失效。看第 5 s 前后红色机器人的变化。"])),
        ("06_nofault_straight", lambda: clip(g["N1_straight"], k("N1_straight"), "无失效行驶 · 直行", ["共享网络，" + cm(g["N1_straight"]) + "，单位 m/s 与 rad/s。",
                                                                                                    "无失效时三种网络的行驶成功率：整机 0.968、对称 0.979、共享 0.969。"], 0.5)),
        ("07_nofault_turn", lambda: clip(g["N2_turn"], k("N2_turn"), "无失效行驶 · 转向", ["共享网络，" + cm(g["N2_turn"]) + "。", "看机身边行驶边转向。"], 0.5)),
        ("08_nofault_diagonal", lambda: clip(g["N3_diagonal"], k("N3_diagonal"), "无失效行驶 · 斜向", ["共享网络，" + cm(g["N3_diagonal"]) + "。", "看机身朝向与行驶方向不一致的斜向行驶。"], 0.5)),
        ("09_k1_shared", lambda: clip(g["K1"], k("K1"), "失效 1 个电机 · 共享网络", [f"第 5 s {g['K1']['motors']}电机失效（红色）。" + cm(g["K1"]) + "。",
                                                                                 "失效 1 个电机时共享网络的行驶成功率 0.932。看失效后速度能否保持在指令的一半以上。"])),
        ("10_k2_shared", lambda: clip(g["K2"], k("K2"), "失效 2 个电机 · 共享网络", [f"第 5 s {g['K2']['motors']}电机失效。" + cm(g["K2"]) + "。",
                                                                                 "失效 2 个电机时共享网络的行驶成功率 0.815。"])),
        ("11_k3_shared", lambda: clip(g["K3"], k("K3"), "失效 3 个电机 · 共享网络", [f"第 5 s {g['K3']['motors']}电机失效。" + cm(g["K3"]) + "。",
                                                                                 "失效 3 个电机时共享网络的行驶成功率 0.528。"])),
        ("12_compare_k2", lambda: three(g2["V4_k2"], D2, "三种网络对比 · 失效 2 个电机", ["同一失效、同一指令、同一初始状态下的三个回合。本回合三种网络都行驶成功。",
                                                                                     "失效 2 个电机的行驶成功率：整机 0.629、对称 0.735、共享 0.815。"], f"失效电机：{g2['V4_k2']['motors']}")),
        ("13_compare_k3", lambda: three(g2["V1_k3main"], D2, "三种网络对比 · 失效 3 个电机", ["本回合共享网络行驶成功，另两种网络存活但速度不达标（看左下角速度）。",
                                                                                         "失效 3 个电机的行驶成功率：整机 0.306、对称 0.428、共享 0.528。并非每个回合都是这种结局。"], f"失效电机：{g2['V1_k3main']['motors']}")),
        ("14_compare_k3_opposite", lambda: three(g2["V2_k3opp"], D2, "三种网络对比 · 失效 3 个电机 · 相反结局的回合", ["同一失效类里也有相反的回合：对称网络行驶成功，共享网络存活但速度不达标，整机网络未保持直立。",
                                                                                                  "成功率是 100 个回合的统计，单个回合的结局各不相同。"], f"失效电机：{g2['V2_k3opp']['motors']}")),
        ("15_detector", lambda: clip(dt, k("DT"), "失效标志由检测器给出 · 共享网络", ["前面各段的失效标志在失效时刻直接给出；本段改由检测器根据力矩在线判断。看上方的检出时刻。",
                                                                                 "检测器条件下共享网络的行驶成功率：失效 3 个电机 0.514，本失效类 0.44；检出延迟中位数 0.06 s。"], det=det)),
        ("16_limit_k4", lambda: clip(g["K4"], k("K4"), "局限 · 失效 4 个电机", [f"第 5 s {g['K4']['motors']}电机失效。共享网络，本回合行驶失败。",
                                                                           "失效 4 个电机的行驶成功率：整机 0.118、对称 0.172、共享 0.244，三种网络多数回合都失败。"])),
        ("17_end", lambda: card("开发集行驶成功率（第 10000 次迭代）", ["仿真平地；开发集失效组合；除检测器一段外失效位置已知；无实机实验。",
                                                                "训练到第 23499 次迭代时，共享网络与对称网络的行驶成功率相近。"], 9,
                                rows=[["失效电机数", "整机网络", "对称网络", "共享网络"], ["0", "0.968", "0.979", "0.969"], ["1", "0.866", "0.898", "0.932"],
                                      ["2", "0.629", "0.735", "0.815"], ["3", "0.306", "0.428", "0.528"], ["4", "0.118", "0.172", "0.244"]])),
    ]
    man = json.load(open(f"{D}/film/manifest.json")) if os.path.exists(f"{D}/film/manifest.json") else {}
    for name, fn in segs:
        if only and name[:2] not in only:
            continue
        man[name] = write(name, fn(), D)
    json.dump(man, open(f"{D}/film/manifest.json", "w"), indent=1, ensure_ascii=False)
    if all(n in man for n, _ in segs):
        open(f"{D}/film/list.txt", "w").write("".join(f"file 'clips/{n}.mp4'\n" for n, _ in segs))
        out = f"{D}/film/showcase_1920x1080.mp4"
        subprocess.run(["/usr/bin/ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{D}/film/list.txt", "-c", "copy", "-movflags", "+faststart", out], check=True)
        print("[film] total", round(sum(man[n]["sec"] for n, _ in segs), 1), "s", round(os.path.getsize(out) / 1e6, 1), "MB", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
