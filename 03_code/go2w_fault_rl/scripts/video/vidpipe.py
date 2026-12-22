"""Video pipeline for the thesis / defence clips (2026-12-22). Rules = 07_thesis/defense/STORYBOARD.md section 4.
All paths under tmp/g35/video/<tag>/. Steps (run_all.sh chains them):
  perclass <seeds> <out.json>     per-class dev-set driving success of the listed seeds (reads G1W_<key>_<block>.npz of those seeds only)
  plan <tag> <seeds>              class + model selection (select_classes.py) -> <tag>/plan.json and <tag>/jobs_traj.txt
  pick <tag>                      pairing check, episode selection -> <tag>/picks.json, <tag>/spec_*.json, <tag>/jobs_replay.txt
  post <tag>                      overlay text, 30 fps H.264, three-panel videos, key-frame sheets -> <tag>/final/
The trajectory jobs are ordinary dev-set evaluation blocks (same job line as the original evaluation, same num_envs, same seed)
run from the copy tree with the passive recorder; the replay jobs render stored trajectories (no policy, no physics)."""
import json, os, re, subprocess, sys
import numpy as np

I = "/path/to/ws/gram_innov"; V = I + "/tmp/g35/video"; RD = I + "/results/ca"
NETS = ["phc", "msym", "lsc"]
CN = {"phc": "整机网络", "msym": "对称网络", "lsc": "共享网络"}
PRE = {"phc": "", "msym": "GRAM_MIRROR_AVG=1 W_P0_MAVG_DEP=1 ", "lsc": "GRAM_LEGSHARE=1 "}
BL = ["main0", "main1", "main2", "main3", "main4", "k10", "w20", "fb0", "fa0"]
LEG = {"FL": "左前", "FR": "右前", "RL": "左后", "RR": "右后"}; PART = {"hip": "髋", "thigh": "大腿", "calf": "小腿", "foot": "轮"}
ACT = [f"{L}_{p}_joint" for p in ("hip", "thigh", "calf", "foot") for L in ("FL", "FR", "RL", "RR")]   # actuator id -> joint (as printed by ca_eval)
OUTC = ["行驶成功", "存活但速度不达标", "摔倒"]
ONSET = 250


def key(net, s):
    N = net.upper()
    if s == 1:
        return {"phc": "R18PHC9999", "msym": "R18MSYM10000", "lsc": "R18LSC10000"}[net]
    if s == 2:
        return {"phc": "R18PHCS29999", "msym": "R18MSYMS210000", "lsc": "R18LSCS210000"}[net]
    return f"R18{N}S{s}10000"


def template():
    return {l.split("|")[0][11:-2]: l.rstrip("\n").split("|") for l in open(I + "/scripts/cmap/ca_jobs_g1_template.txt")}


def groups(T, b):
    return re.search(r"W_DMASK=grp:(\S*)", T[b][4]).group(1).split(";")


def cn_motors(cls):
    if cls == "none":
        return "无"
    return "、".join(LEG[ACT[int(a)][:2]] + PART[ACT[int(a)].split("_")[1]] for a in cls.split("+"))


def rob(f):
    """per robot: outcome 0 success / 1 alive, speed below the criterion / 2 fall (same rule as scripts/cmap/g29_read.py), group, detail"""
    z = np.load(f + ".npz"); m = "dep"
    surv = z[m + "_surv"] > 0.5; up9 = z[m + "_up998"] > 0.5
    tf = z[m + "_tb_tevalfall"] if m + "_tb_tevalfall" in z else np.full(len(surv), -1)
    up = surv & up9 & (tf < 0)
    ab = z["p0_w0_ab"]; Lw = float(ab[1] - ab[0]); al, cm = z[f"{m}_p0_w0_along"] / Lw, z[f"{m}_p0_w0_cmd"] / Lw
    sp = (cm < 0.2) | (al >= 0.5 * cm)
    oc = np.where(up & sp, 0, np.where(up, 1, 2))
    return oc, np.asarray(z["fgrp"]), {"surv": surv, "up998": up9, "tfall": tf}


def parse_seeds(a):
    if ":" not in a:
        return {n: [int(x) for x in a.split(",")] for n in NETS}
    return {p.split(":")[0]: [int(x) for x in p.split(":")[1].split(",")] for p in a.split(";")}


def cmd_perclass(SD, outp):
    T = template(); R = {}
    for n in NETS:
        for s in SD[n]:
            pc = {}
            for b in BL:
                oc, g, _ = rob(f"{RD}/G1W_{key(n, s)}_{b}"); gr = groups(T, b)
                cl = np.array([gr[x] if gr[x] else "none" for x in g])
                for c in np.unique(cl):
                    pc.setdefault(c, []).append(oc[cl == c] == 0)
            R[f"{n}_s{s}"] = {c: (float(np.concatenate(v).mean()), int(sum(len(x) for x in v))) for c, v in pc.items()}
    json.dump(R, open(outp, "w"))


def find(T, cls):
    for b in BL:
        gr = groups(T, b)
        if cls == "none":
            if "" in gr:
                return b, gr.index("")
        elif cls in gr:
            return b, gr.index(cls)
    raise KeyError(cls)


def cmd_plan(tag, seeds_arg):
    D = f"{V}/{tag}"; os.makedirs(D, exist_ok=True); SD = parse_seeds(seeds_arg)
    pcf = f"{D}/perclass.json"; cmd_perclass(SD, pcf)
    r = subprocess.run([sys.executable, f"{V}/select_classes.py", pcf, seeds_arg, f"{D}/selection.json"], capture_output=True, text=True)
    open(f"{D}/selection.txt", "w").write(r.stdout + r.stderr); print(r.stdout[-3000:], r.stderr[-2000:])
    S = json.load(open(f"{D}/selection.json"))["k"]; R = json.load(open(pcf)); T = template()
    items = []

    def add(iid, k, cls, nets, rule, extra=None):
        ms = S[str(k)]["model_seed"]; b, g = find(T, cls)
        it = {"id": iid, "k": k, "cls": cls, "motors": cn_motors(cls), "nets": nets, "seed": {n: ms[n] for n in nets}, "block": b, "grp": g, "rule": rule,
              "rate": {n: R[f"{n}_s{ms[n]}"][cls][0] for n in nets}, "rate_n": {n: R[f"{n}_s{ms[n]}"][cls][1] for n in nets},
              "rate_seedmean": {n: float(np.mean([R[f"{n}_s{s}"][cls][0] for s in SD[n]])) for n in nets}}
        it.update(extra or {}); items.append(it)
    add("A_none", 0, "none", NETS, "combo")
    for c, nm in zip(("0", "4", "8", "12"), ("hip", "thigh", "calf", "wheel")):
        add(f"B_{nm}", 1, c, ["lsc"], "combo")
    for i, p in enumerate(S["2"]["pick"]):
        add("V1_k2" if i == 0 else "C2_k2", 2, p["cls"], NETS, "combo", {"d": p["d"]})
    for i, p in enumerate(S["3"]["pick"]):
        add("V2_k3" if i == 0 else "D2_k3", 3, p["cls"], NETS, "combo", {"d": p["d"]})
    add("V3_k4fail", 4, S["4"]["v3"]["cls"], ["lsc"], "fail")
    if "e_succ" in S["4"]:
        add("E_k4succ", 4, S["4"]["e_succ"]["cls"], ["lsc"], "succ")
    only = [x for x in os.environ.get("VID_ITEMS", "").split(",") if x]            # optional: restrict the item list (ids)
    items = [it for it in items if not only or it["id"] in only]
    # trajectory jobs: one per (network, seed, block)
    need = {}
    for it in items:
        for n in it["nets"]:
            need.setdefault((n, it["seed"][n], it["block"]), set()).add(it["grp"])
    cm = {l.split("|")[0]: l.rstrip("\n").split("|") for l in open(I + "/scripts/cmap/cm_models.txt") if "|" in l}
    lines = []
    for (n, s, b), gs in sorted(need.items()):
        f = T[b]; env = f[4].replace("GRAM_LEGSHARE=1 ", ""); K = key(n, s); base = f"{D}/traj/{n}s{s}_{b}"
        lines.append(f"VID_{tag}_T_{n}s{s}_{b}|ca|{K}|{f[3]}|EVQ_CODE={V}/gram_w_vid {PRE[n]}{env} W_VIDTRAJ={base}.npz W_VIDGRP={','.join(map(str, sorted(gs)))} "
                     f"W_VID_NPZ={base}_res|--checkpoint {cm[K][4]}|dep|1|VID")
    os.makedirs(f"{D}/traj", exist_ok=True)
    open(f"{D}/jobs_traj.txt", "w").write("\n".join(lines) + "\n")
    json.dump({"tag": tag, "seeds": SD, "items": items}, open(f"{D}/plan.json", "w"), indent=1, ensure_ascii=False)
    print("plan:", [(it["id"], it["cls"], it["block"], it["grp"]) for it in items], "| traj jobs", len(lines))


def cmd_pick(tag):
    D = f"{V}/{tag}"; P = json.load(open(f"{D}/plan.json")); pair = {}; clips = []
    for it in P["items"]:
        b, g = it["block"], it["grp"]; nets = it["nets"]
        tr = {n: np.load(f"{D}/traj/{n}s{it['seed'][n]}_{b}.npz") for n in nets}
        rs = {n: rob(f"{D}/traj/{n}s{it['seed'][n]}_{b}_res") for n in nets}
        n0 = nets[0]; idx = np.nonzero(tr[n0]["fgrp"] == g)[0]
        # pairing check on ALL robots of the block (reset state, command, start-up draws)
        if len(nets) > 1 and b not in pair:
            pk = {}
            for q in ("cmd0", "pos0", "quat0", "jpos0", "jvel0", "vel0", "strength", "offset", "mass", "material", "fgrp", "mask"):
                if all(q in tr[n] for n in nets):
                    pk[q] = float(max(np.abs(tr[n][q].astype(np.float64) - tr[n0][q].astype(np.float64)).max() for n in nets[1:]))
            pair[b] = pk; print("[pair]", b, pk)
        sp = np.linalg.norm(tr[n0]["cmd0"][idx, :2], axis=1); cand = idx[sp >= 0.5]
        oc = np.stack([rs[n][0][cand] for n in nets], 1)                      # (candidates, nets)
        it["n_class"] = int(len(idx)); it["n_cand"] = int(len(cand))
        it["rerun_rate"] = {n: float((rs[n][0][idx] == 0).mean()) for n in nets}   # success of the class in THIS re-run (all robots of the class)
        if it["rule"] == "combo":
            combos = {}
            for row in oc:
                combos[tuple(int(x) for x in row)] = combos.get(tuple(int(x) for x in row), 0) + 1
            first = {c: int(cand[np.nonzero((oc == np.array(c)).all(1))[0][0]]) for c in combos}
            best = sorted(combos, key=lambda c: (-combos[c], first[c]))[0]
            it["combos"] = {"/".join(OUTC[x] for x in c): v for c, v in sorted(combos.items(), key=lambda kv: -kv[1])}
            it["combo"] = [OUTC[x] for x in best]; it["combo_share"] = combos[best] / len(cand); it["env"] = first[best]
        elif it["rule"] == "fail":
            nf = {m: int((oc[:, 0] == m).sum()) for m in (1, 2)}; mode = 1 if nf[1] > nf[2] else 2
            it["fail_modes"] = {OUTC[m]: v for m, v in nf.items()}; it["combo"] = [OUTC[mode]]; it["combo_share"] = nf[mode] / len(cand)
            it["env"] = int(cand[np.nonzero(oc[:, 0] == mode)[0][0]])
        else:
            it["combo"] = [OUTC[0]]; it["combo_share"] = float((oc[:, 0] == 0).mean()); it["env"] = int(cand[np.nonzero(oc[:, 0] == 0)[0][0]])
        e = it["env"]; it["cmd"] = [float(x) for x in tr[n0]["cmd0"][e]]; it["outcome"] = {}; it["detail"] = {}; tfall = -1
        for n in nets:
            o = int(rs[n][0][e]); k = list(tr[n]["ids"]).index(e); al = tr[n]["alive"][:, k]
            tterm = int(np.nonzero(~al)[0].min()) - 1 if (~al).any() else -1      # last step of the first episode (base contact) or -1
            tev = int(rs[n][2]["tfall"][e])
            it["outcome"][n] = OUTC[o]
            it["detail"][n] = {"t_term": tterm, "t_evalfall": tev, "survived": bool(rs[n][2]["surv"][e]), "upright_end": bool(rs[n][2]["up998"][e])}
            tfall = max(tfall, tterm, tev)
        full = tfall > 750                                                         # storyboard 4.1: fall after 15 s -> 3 s to 20 s
        it["t0"], it["t1"] = 150, (999 if full else 750)
        dead = [] if it["cls"] == "none" else [ACT[int(a)] for a in it["cls"].split("+")]
        right = bool(dead) and all(d[:2] in ("FR", "RR") for d in dead)
        cam = [-2.0, -1.5 if right else 1.5, 1.45]; it["cam"] = cam
        for n in nets:
            c = {"name": f"{it['id']}_{n}", "traj": f"{D}/traj/{n}s{it['seed'][n]}_{b}.npz", "env": e, "t0": it["t0"], "t1": it["t1"], "dead": dead, "cam": cam,
                 "out": f"{D}/raw/{it['id']}_{n}.mp4"}
            clips.append(c)
            if it["id"].startswith("V1"):                                          # V5 = the full 20 s of the V1 episode
                clips.append(dict(c, name=f"V5_full_{n}", t0=0, t1=999, out=f"{D}/raw/V5_full_{n}.mp4"))
        print(it["id"], it["cls"], "env", e, "cmd", np.round(it["cmd"], 2), it["combo"], round(it["combo_share"], 3), "cand", it["n_cand"], it["outcome"], it["t1"])
    P["pairing_max_abs_diff"] = pair
    json.dump(P, open(f"{D}/picks.json", "w"), indent=1, ensure_ascii=False)
    os.makedirs(f"{D}/raw", exist_ok=True); lines = []
    ENVB = f"EVQ_CODE={V}/gram_w_vid GRAM_LEGSHARE=1 W_ONSET=250 W_TERMBASE=1 W_P0=1"
    per = 5
    for j in range(0, len(clips), per):
        sp = f"{D}/spec_{j // per}.json"; json.dump({"clips": clips[j:j + per]}, open(sp, "w"), indent=1)
        lines.append(f"VID_{tag}_R{j // per}|ca|R18LSC10000|1|{ENVB} W_VIDREPLAY={sp}|--checkpoint model_10000.pt --enable_cameras|dep|1|VID")
    # V0: one 2560x1440 still of the shared network without failure (A_none, t = 10 s)
    a = next((c for c in clips if c["name"] == "A_none_lsc"), None)
    if a is not None:
      json.dump({"clips": [dict(a, name="V0_still", t0=495, t1=503, png=[500], out=f"{D}/raw/V0_still.mp4")]}, open(f"{D}/spec_v0.json", "w"), indent=1)
      lines.append(f"VID_{tag}_RV0|ca|R18LSC10000|1|{ENVB} W_VID_RES=2560x1440 W_VIDREPLAY={D}/spec_v0.json|--checkpoint model_10000.pt --enable_cameras|dep|1|VID")
    open(f"{D}/jobs_replay.txt", "w").write("\n".join(lines) + "\n"); print("replay jobs", len(lines), "clips", len(clips))


# ----------------------------------------------------------------------------------------------------------------- post
FB = os.environ.get("VID_FONT_B", "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"); FR = os.environ.get("VID_FONT_R", "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
FIDX = int(os.environ.get("VID_FONT_IDX", "2"))
COL = {"phc": (128, 128, 128), "msym": (31, 58, 95), "lsc": (230, 126, 34)}; RED = (176, 58, 46)


def font(sz, bold=True):
    from PIL import ImageFont
    return ImageFont.truetype(FB if bold else FR, sz, index=FIDX)


def read_raw(path, W=1280, H=720):
    p = subprocess.run(["/usr/bin/ffmpeg", "-loglevel", "error", "-threads", "4", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    a = np.frombuffer(p.stdout, np.uint8); return a.reshape(-1, H, W, 3)


def text(dr, xy, s, f, fill=(255, 255, 255), anchor="la", box=(0, 0, 0, 150), pad=6):
    b = dr.textbbox(xy, s, font=f, anchor=anchor)
    if box:
        dr.rectangle((b[0] - pad, b[1] - pad, b[2] + pad, b[3] + pad), fill=box)
    dr.text(xy, s, font=f, fill=fill, anchor=anchor)


def series(it, n, D):
    """per step: command speed, along-command speed (0.2 s moving average), alive"""
    z = np.load(f"{D}/traj/{n}s{it['seed'][n]}_{it['block']}.npz"); k = list(z["ids"]).index(it["env"])
    c = z["cmd"][:, k, :2]; v = z["vb"][:, k, :2]; cn = np.linalg.norm(c, axis=1)
    al = (v * c).sum(1) / np.maximum(cn, 1e-6); al = np.convolve(al, np.ones(10) / 10, mode="same")
    a = z["alive"][:, k]; last = int(np.nonzero(a)[0].max())
    return cn, al, a, last


def overlay(img, it, n, t, ser, s, final=False, name=True):
    """img: PIL RGBA base (panel), s: scale relative to a 1280x720 panel. Storyboard 3 / page 7 layout."""
    from PIL import Image, ImageDraw
    Wp, Hp = img.size; ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); dr = ImageDraw.Draw(ov)
    cn, al, alive, last = ser; ts = min(t, last); m = int(16 * s)
    y = m
    if name:
        f = font(int(34 * s)); dr.rectangle((m - 6, y - 4, m + int(26 * s), y + int(40 * s)), fill=COL[n] + (255,))
        text(dr, (m + int(36 * s), y), CN[n], f); y += int(54 * s)
    text(dr, (m, y), f"t = {t * 0.02:.1f} s", font(int(34 * s)))
    nrate = it["rate_n"][n]
    text(dr, (Wp - m, m), f"本类 {nrate} 个回合：{it['rate'][n]:.2f}", font(int(28 * s)), anchor="ra")
    if it["cls"] != "none" and t >= ONSET:
        text(dr, (Wp // 2, m + int(64 * s) if Wp < 900 else m), f"电机 {it['motors']} 失效", font(int(32 * s)), fill=(255, 255, 255), anchor="ma", box=RED + (235,), pad=8)
    cur = al[ts] if t <= last else 0.0
    text(dr, (m, Hp - m), f"指令 {cn[min(t, len(cn) - 1) if t <= last else last]:.1f} m/s，当前 {cur:.1f} m/s", font(int(30 * s)), anchor="ld")
    if t > last:
        text(dr, (Wp - m, Hp - m), "机身触地，回合终止", font(int(26 * s)), anchor="rd", box=RED + (220,))
    if final:
        o = it["outcome"][n]; col = (30, 132, 73) if o == OUTC[0] else (RED if o == OUTC[2] else (183, 121, 31))
        text(dr, (Wp // 2, Hp - m - int(58 * s)), f"本回合结局：{o}", font(int(40 * s)), anchor="md", box=col + (240,), pad=10)
    return Image.alpha_composite(img, ov)


def enc(path, W, H):
    return subprocess.Popen(["/usr/bin/ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                             "-c:v", "libx264", "-preset", "slow", "-crf", "22", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-threads", "4", path],
                            stdin=subprocess.PIPE)


def crop43(fr):       # 1280x720 -> centre 960x720
    return fr[:, 160:1120]


def cmd_post(tag, only=None):
    from PIL import Image, ImageDraw
    D = f"{V}/{tag}"; P = json.load(open(f"{D}/picks.json")); F = f"{D}/final"; os.makedirs(F, exist_ok=True); man = []
    items = list(P["items"])
    v1 = next((it for it in items if it["id"].startswith("V1")), None)
    if v1 is not None and os.path.exists(f"{D}/raw/V5_full_lsc.mp4"):
        items.append(dict(v1, id="V5_full", t0=0, t1=999))
    HOLD = 60                                                                   # last frame held 2 s with the outcome
    for it in items:
        if only and it["id"] not in only:
            continue
        nets = it["nets"]; t0, t1 = it["t0"], it["t1"]; nsrc = t1 - t0
        raw = {n: read_raw(f"{D}/raw/{it['id']}_{n}.mp4") for n in nets}
        assert all(len(r) == nsrc for r in raw.values()), {n: len(r) for n, r in raw.items()}
        ser = {n: series(it, n, D) for n in nets}
        nout = int(round(nsrc * 30 / 50)); src = [min(nsrc - 1, int(round(j * 50 / 30))) for j in range(nout)] + [nsrc - 1] * HOLD
        # (a) one 1280x720 video per network
        for n in nets:
            fn = f"{F}/{it['id']}_{n}.mp4"; e = enc(fn, 1280, 720)
            for j, i in enumerate(src):
                im = overlay(Image.fromarray(raw[n][i]).convert("RGBA"), it, n, t0 + i, ser[n], 1.0, final=j >= nout)
                e.stdin.write(np.asarray(im.convert("RGB")).tobytes())
            e.stdin.close(); e.wait()
            man.append({"file": os.path.basename(fn), "item": it["id"], "net": n, "sec": round(len(src) / 30, 1), "mb": round(os.path.getsize(fn) / 1e6, 2)})
        # (b) three panels side by side (whole-body, symmetric, shared), 640x480 each, synchronous
        if len(nets) == 3:
            fn = f"{F}/{it['id']}_3panel.mp4"; e = enc(fn, 1920, 480)
            for j, i in enumerate(src):
                cv = Image.new("RGB", (1920, 480), (255, 255, 255))
                for p, n in enumerate(NETS):
                    im = Image.fromarray(crop43(raw[n][i])).resize((640, 480), Image.LANCZOS).convert("RGBA")
                    im = overlay(im, it, n, t0 + i, ser[n], 0.62, final=j >= nout)
                    cv.paste(im.convert("RGB").crop((2, 0, 638, 480)) if p == 1 else im.convert("RGB"), (640 * p + (2 if p == 1 else 0), 0))
                dr = ImageDraw.Draw(cv); dr.line((639, 0, 639, 480), fill=(255, 255, 255), width=4); dr.line((1279, 0, 1279, 480), fill=(255, 255, 255), width=4)
                e.stdin.write(np.asarray(cv).tobytes())
            e.stdin.close(); e.wait()
            man.append({"file": os.path.basename(fn), "item": it["id"], "net": "3", "sec": round(len(src) / 30, 1), "mb": round(os.path.getsize(fn) / 1e6, 2)})
        # (c) key-frame sheet: rows = networks, columns t = 4.8, 5.5, 7, 10, 15 s (storyboard 4.5)
        if it["id"] != "V5_full":
            TS = [240, 275, 350, 500, 749]; pw, ph, lab = 480, 360, 150; hd = 44
            sh = Image.new("RGB", (lab + pw * len(TS), hd + ph * len(nets) + 6), (255, 255, 255)); dr = ImageDraw.Draw(sh)
            ttl = (f"失效电机：{it['motors']}（第 5.0 s 失效）" if it["cls"] != "none" else "无失效") + f"　指令 {np.linalg.norm(it['cmd'][:2]):.2f} m/s"
            dr.text((lab, 6), ttl, font=font(24), fill=(0, 0, 0))
            for r_, n in enumerate(nets):
                y = hd + ph * r_
                dr.rectangle((8, y + ph // 2 - 50, 26, y + ph // 2 - 32), fill=COL[n]); dr.text((32, y + ph // 2 - 56), CN[n], font=font(24), fill=(0, 0, 0))
                dr.text((8, y + ph // 2 - 16), f"本类成功率 {it['rate'][n]:.2f}", font=font(17, False), fill=(60, 60, 60))
                o = it["outcome"][n]; dr.text((8, y + ph // 2 + 12), "结局：" + (o if len(o) < 6 else "存活，速度\n不达标"), font=font(18), fill=(30, 132, 73) if o == OUTC[0] else RED)
                for c_, t in enumerate(TS):
                    last = ser[n][3]; i = min(t, t1 - 1) - t0
                    im = Image.fromarray(crop43(raw[n][i])).resize((pw, ph), Image.LANCZOS).convert("RGBA"); d2 = ImageDraw.Draw(im)
                    text(d2, (8, 6), f"t = {t * 0.02:.1f} s" + ("（失效前）" if t < ONSET and it["cls"] != "none" else ""), font(22))
                    if t > last:
                        text(d2, (8, ph - 8), "已触地终止", font(20), anchor="ld", box=RED + (230,))
                    sh.paste(im.convert("RGB"), (lab + pw * c_ + 1, y + 1)); dr.rectangle((lab + pw * c_, y, lab + pw * (c_ + 1), y + ph), outline=(255, 255, 255), width=2)
            sh.save(f"{F}/{it['id']}_keyframes.png"); man.append({"file": f"{it['id']}_keyframes.png", "item": it["id"], "net": "/".join(nets)})
        print("[post]", it["id"], "done", flush=True)
        del raw
    if os.path.exists(f"{D}/raw/V0_still_t0500.png") and not only:
        subprocess.run(["cp", f"{D}/raw/V0_still_t0500.png", f"{F}/V0_shared_nofault_2560x1440.png"]); man.append({"file": "V0_shared_nofault_2560x1440.png", "item": "V0", "net": "lsc"})
    json.dump(man, open(f"{F}/manifest{'_' + '_'.join(only) if only else ''}.json", "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    a = sys.argv[1]
    if a == "perclass":
        cmd_perclass(parse_seeds(sys.argv[2]), sys.argv[3])
    elif a == "plan":
        cmd_plan(sys.argv[2], sys.argv[3])
    elif a == "pick":
        cmd_pick(sys.argv[2])
    elif a == "post":
        cmd_post(sys.argv[2], sys.argv[3].split(",") if len(sys.argv) > 3 else None)
