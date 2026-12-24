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


def rob(f, m="dep"):
    """per robot: outcome 0 success / 1 alive, speed below the criterion / 2 fall (same rule as scripts/cmap/g29_read.py), group, detail"""
    z = np.load(f + ".npz")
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
        cam = [-1.7, -1.3 if right else 1.3, 1.25]                                   # behind-left (behind-right if all failed motors are on the right), about 30 deg down; it["cam"] = cam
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


# ------------------------------------------------------------------------------------------ DESIGN_v2 (defence main video)
def cmd_pick2(tag):
    """Episode selection of 07_thesis/media/SELECTION_RULE.md (2026-12-22 20:30) on the trajectories of <tag> (plan.json of <tag>)."""
    D = f"{V}/{tag}"; P = json.load(open(f"{D}/plan.json")); by = {it["id"]: it for it in P["items"]}
    def load(it):
        b = it["block"]; nets = it["nets"]
        tr = {n: np.load(f"{D}/traj/{n}s{it['seed'][n]}_{b}.npz") for n in nets}
        rs = {n: rob(f"{D}/traj/{n}s{it['seed'][n]}_{b}_res") for n in nets}
        idx = np.nonzero(tr[nets[0]]["fgrp"] == it["grp"])[0]; c0 = tr[nets[0]]["cmd0"][idx]
        oc = np.stack([rs[n][0][idx] for n in nets], 1)
        pk = {q: float(max(np.abs(tr[n][q].astype(np.float64) - tr[nets[0]][q].astype(np.float64)).max() for n in nets[1:]))
              for q in ("cmd0", "pos0", "quat0", "jpos0", "strength", "offset", "mass", "material", "fgrp", "mask")} if len(nets) > 1 else {}
        return tr, rs, idx, c0, oc, pk
    FW = lambda c0: c0[:, 0] >= 0.5
    NM = lambda c0: np.linalg.norm(c0[:, :2], axis=1) >= 0.5
    items = []

    def finish(it0, iid, e, level, tr, rs, extra):
        it = dict(it0); it.update(extra); it["id"] = iid; it["env"] = int(e); it["level"] = level; nets = it["nets"]
        it["cmd"] = [float(x) for x in tr[nets[0]]["cmd0"][e]]; it["outcome"] = {}; it["detail"] = {}; tfall = -1
        for n in nets:
            k = list(tr[n]["ids"]).index(e); al = tr[n]["alive"][:, k]; tterm = int(np.nonzero(~al)[0].min()) - 1 if (~al).any() else -1; tev = int(rs[n][2]["tfall"][e])
            ab = np.load(f"{D}/traj/{n}s{it['seed'][n]}_{it['block']}_res.npz"); Lw = float(ab["p0_w0_ab"][1] - ab["p0_w0_ab"][0])
            it["outcome"][n] = OUTC[int(rs[n][0][e])]
            it["detail"][n] = {"t_term": tterm, "t_evalfall": tev, "mean_along_6_20s": float(ab["dep_p0_w0_along"][e] / Lw), "mean_cmd_6_20s": float(ab["dep_p0_w0_cmd"][e] / Lw)}
        it["t0"], it["t1"] = 150, 750
        dead = [] if it["cls"] == "none" else [ACT[int(a)] for a in it["cls"].split("+")]
        right = bool(dead) and all(d[:2] in ("FR", "RR") for d in dead); it["cam"] = [-1.7, -1.3 if right else 1.3, 1.25]; it["dead"] = dead
        items.append(it); print(iid, it["cls"], "env", e, "level", level, "cmd", np.round(it["cmd"], 2), it["outcome"], {k: v for k, v in extra.items() if k != "combos"}, flush=True)

    def combos(oc, m):
        d = {}
        for row in oc[m]:
            k = "/".join(OUTC[int(x)] for x in row); d[k] = d.get(k, 0) + 1
        return dict(sorted(d.items(), key=lambda kv: -kv[1]))
    # V1 / V2: k = 3
    it0 = by["V2_k3"]; tr, rs, idx, c0, oc, pk = load(it0)
    tgt = (oc[:, 0] == 1) & (oc[:, 1] == 1) & (oc[:, 2] == 0); relax = (oc[:, 2] == 0) & ((oc[:, 0] != 0) | (oc[:, 1] != 0))
    opp = (oc[:, 2] != 0) & (oc[:, 1] == 0)
    lv = [("vx>=0.5, 共享成功/对称与整机存活但速度不达标", FW(c0) & tgt), ("|v|>=0.5, 共享成功/对称与整机存活但速度不达标", NM(c0) & tgt),
          ("vx>=0.5, 共享成功/对照至少一种未成功", FW(c0) & relax), ("|v|>=0.5, 共享成功/对照至少一种未成功", NM(c0) & relax)]
    stat = {"n_class": int(len(idx)), "n_vx05": int(FW(c0).sum()), "n_norm05": int(NM(c0).sum()), "combos_vx05": combos(oc, FW(c0)), "combos_norm05": combos(oc, NM(c0)),
            "combos_all": combos(oc, np.ones(len(idx), bool)), "n_target": {l: int(m.sum()) for l, m in lv},
            "n_opposite_vx05": int((FW(c0) & opp).sum()), "n_opposite_norm05": int((NM(c0) & opp).sum()),
            "rerun_rate": {n: float((oc[:, j] == 0).mean()) for j, n in enumerate(it0["nets"])}, "pairing_max_abs_diff": pk}
    v1f = None
    for li, (l, m) in enumerate(lv):
        if m.any():
            v1f = li; finish(it0, "V1_k3main", idx[np.nonzero(m)[0][0]], l, tr, rs, stat); break
    if v1f is None:
        print("V1: no episode satisfies any level", stat)
    else:
        f = FW(c0) if v1f in (0, 2) else NM(c0)
        for l, m in (("same filter as V1", f & opp), ("|v|>=0.5", NM(c0) & opp)):
            if m.any():
                finish(it0, "V2_k3opp", idx[np.nonzero(m)[0][0]], l + ", 共享未成功/对称成功", tr, rs, {"n_class": stat["n_class"]}); break
        else:
            print("V2: no opposite episode in this class")
    # V4: k = 2, all three succeed
    it0 = by["V1_k2"]; tr, rs, idx, c0, oc, pk = load(it0); allok = (oc == 0).all(1)
    st4 = {"n_class": int(len(idx)), "n_vx05": int(FW(c0).sum()), "combos_vx05": combos(oc, FW(c0)), "combos_norm05": combos(oc, NM(c0)), "pairing_max_abs_diff": pk,
           "rerun_rate": {n: float((oc[:, j] == 0).mean()) for j, n in enumerate(it0["nets"])}}
    for l, m in (("vx>=0.5, 三种网络均行驶成功", FW(c0) & allok), ("|v|>=0.5, 三种网络均行驶成功", NM(c0) & allok)):
        if m.any():
            finish(it0, "V4_k2", idx[np.nonzero(m)[0][0]], l, tr, rs, st4); break
    # V3: k = 4 shared network fails (rule of STORYBOARD 4.2)
    it0 = by["V3_k4fail"]; tr, rs, idx, c0, oc, pk = load(it0); m0 = NM(c0)
    nf = {mm: int((m0 & (oc[:, 0] == mm)).sum()) for mm in (1, 2)}; mode = 1 if nf[1] > nf[2] else 2
    finish(it0, "V3_k4fail", idx[np.nonzero(m0 & (oc[:, 0] == mode))[0][0]], "|v|>=0.5, 最常见的失败方式", tr, rs,
           {"n_class": int(len(idx)), "n_norm05": int(m0.sum()), "fail_modes": {OUTC[k]: v for k, v in nf.items()}, "combos_norm05": combos(oc, m0),
            "rerun_rate": {"lsc": float((oc[:, 0] == 0).mean())}})
    # still S1: shared network, no failure, smallest id with vx >= 0.5 and success
    it0 = dict(by["A_none"]); it0["nets"] = ["lsc"]; tr, rs, idx, c0, oc, pk = load(it0)
    finish(it0, "S1_none", idx[np.nonzero(FW(c0) & (oc[:, 0] == 0))[0][0]], "vx>=0.5, 行驶成功", tr, rs, {"n_class": int(len(idx))})
    json.dump({"tag": tag, "rule": "07_thesis/media/SELECTION_RULE.md", "seeds": P["seeds"], "items": items}, open(f"{D}/picks2.json", "w"), indent=1, ensure_ascii=False)
    # replay specs
    os.makedirs(f"{D}/raw2", exist_ok=True); clips = []; g = {it["id"]: it for it in items}
    def clip(it, n, name=None, **kw):
        c = {"name": name or f"{it['id']}_{n}", "traj": f"{D}/traj/{n}s{it['seed'][n]}_{it['block']}.npz", "env": it["env"], "t0": it["t0"], "t1": it["t1"], "dead": it["dead"],
             "cam": it["cam"], "out": f"{D}/raw2/{name or it['id'] + '_' + n}.mp4"}
        c.update(kw); return c
    for iid in ("V1_k3main", "V2_k3opp", "V4_k2", "V3_k4fail"):
        if iid in g:
            clips += [clip(g[iid], n) for n in g[iid]["nets"]]
    if "V1_k3main" in g:
        clips += [clip(g["V1_k3main"], n, f"V5_full_{n}", t0=0, t1=999) for n in NETS]
    ENVB = f"EVQ_CODE={V}/gram_w_vid GRAM_LEGSHARE=1 W_ONSET=250 W_TERMBASE=1 W_P0=1 W_VID_FLOOR=1"; lines = []
    def job(name, cl, extra="", ne=1):
        sp = f"{D}/spec2_{name}.json"; json.dump({"clips": cl}, open(sp, "w"), indent=1)
        lines.append(f"VID_{tag}_Q{os.environ.get('VID_SUF', '')}{name}|ca|R18LSC10000|{ne}|{ENVB} {extra}W_VIDREPLAY={sp}|--checkpoint model_10000.pt --enable_cameras|dep|0|VID")
    if "V1_k3main" in g:
        job("v1", [c for c in clips if c["name"].startswith("V1_")])
        v1 = g["V1_k3main"]
        job("s2", [clip(v1, "lsc", "S2_closeup", t0=296, t1=304, png=[300], cam=[1.2, 1.0, 0.7])], "W_VID_RES=2400x1600 ")
        s1 = g["S1_none"]
        job("s1", [clip(s1, "lsc", "S1_cover", t0=496, t1=504, png=[500], cam=[1.3, 1.05, 1.0], shift=0.22)], "W_VID_RES=1800x2000 ")
        k3 = np.load(f"{D}/traj/lscs{v1['seed']['lsc']}_{v1['block']}.npz"); k0 = np.load(f"{D}/traj/lscs{s1['seed']['lsc']}_{s1['block']}.npz")
        a3 = [int(i) for j, i in enumerate(k3["ids"]) if k3["fgrp"][i] == v1["grp"] and k3["alive"][600, j]]
        a0 = [int(i) for j, i in enumerate(k0["ids"]) if k0["fgrp"][i] == s1["grp"] and k0["alive"][600, j]]
        robots = [({"traj": f"{D}/traj/lscs{v1['seed']['lsc']}_{v1['block']}.npz", "env": a3[j // 4], "t": 600, "dead": v1["dead"]} if j % 4 == 1 else
                   {"traj": f"{D}/traj/lscs{s1['seed']['lsc']}_{s1['block']}.npz", "env": a0[j], "t": 600}) for j in range(64)]
        job("s3", [{"type": "scene", "name": "S3_overview", "robots": robots, "eye": [-13.0, -8.0, 11.0], "target": [0.5, 0.5, 0.0], "out": f"{D}/raw2/S3_overview.png"}],
            "W_VID_RES=2400x1800 ", ne=64)
    rest = [c for c in clips if not c["name"].startswith("V1_")]
    for j in range(0, len(rest), 5):
        job(f"r{j // 5}", rest[j:j + 5])
    open(f"{D}/jobs_replay2.txt", "w").write("\n".join(lines) + "\n"); print("replay2 jobs", len(lines), "clips", len(clips))


def stroke_text(dr, xy, s, f, fill=(255, 255, 255), anchor="la", sw=3, sf=(0, 0, 0)):
    dr.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=sf)


def panel2(fr, it, n, t, ser, final):
    """960x640 panel of DESIGN_v2 4.3: time, '1 倍速', speed / command, red failure line from 5 s, outcome on the held last frame; no network name."""
    from PIL import Image, ImageDraw
    im = Image.fromarray(fr[:, 100:1180]).resize((960, 640), Image.LANCZOS); dr = ImageDraw.Draw(im)
    cn, al, alive, last = ser; ts = min(t, last); f = font(36)
    stroke_text(dr, (20, 14), f"{t * 0.02:.1f} s", font(40)); stroke_text(dr, (940, 14), "1 倍速", f, anchor="ra")
    stroke_text(dr, (20, 626), f"速度 {(al[ts] if t <= last else 0.0):.2f} m/s　指令 {cn[ts]:.2f} m/s", f, anchor="ld")
    nd = len(it["dead"])
    if nd and t >= ONSET:
        stroke_text(dr, (480, 14), f"{nd} 个电机失效", font(40), fill=RED, anchor="ma", sw=3, sf=(255, 255, 255))
    if final:
        o = it["outcome"][n]; o = "存活，速度不达标" if o == OUTC[1] else o
        o = it.get("outcome_text", o)
        stroke_text(dr, (940, 626), o, font(44), anchor="rd", sw=4)
    return im


def cmd_post2(tag, only=None):
    from PIL import Image
    D = f"{V}/{tag}"; P = json.load(open(f"{D}/picks2.json")); F = f"{D}/final2"; os.makedirs(F, exist_ok=True); man = []
    items = [it for it in P["items"] if it["id"].startswith("V")]
    v1 = next((it for it in items if it["id"] == "V1_k3main"), None)
    if v1 is not None and os.path.exists(f"{D}/raw2/V5_full_lsc.mp4"):
        items.append(dict(v1, id="V5_full", t0=0, t1=999))
    for it in items:
        if only and it["id"] not in only:
            continue
        if it["id"] == "V3_k4fail":       # ruling of 2026-12-22: the backup clip says "行驶失败" (evaluation wording), not "摔倒"
            it["outcome_text"] = "行驶失败"
        nets = it["nets"]; t0, t1 = it["t0"], it["t1"]; nsrc = t1 - t0
        if not all(os.path.exists(f"{D}/raw2/{it['id']}_{n}.mp4") for n in nets):
            print("[post2] raw missing for", it["id"]); continue
        raw = {n: read_raw(f"{D}/raw2/{it['id']}_{n}.mp4") for n in nets}; ser = {n: series(it, n, D) for n in nets}
        assert all(len(r) == nsrc for r in raw.values())
        nout = int(round(nsrc * 30 / 50)); src = [min(nsrc - 1, int(round(j * 50 / 30))) for j in range(nout)] + [nsrc - 1] * 60
        Wv = 2960 if len(nets) == 3 else 960; fn = f"{F}/{it['id']}.mp4"; e = enc(fn, Wv, 640)
        def frame(i, final):
            if len(nets) == 1:
                return panel2(raw[nets[0]][i], it, nets[0], t0 + i, ser[nets[0]], final)
            cv = Image.new("RGB", (2960, 640), (255, 255, 255))
            for p, n in enumerate(NETS):
                cv.paste(panel2(raw[n][i], it, n, t0 + i, ser[n], final), (1000 * p, 0))
            return cv
        for j, i in enumerate(src):
            e.stdin.write(np.asarray(frame(i, j >= nout)).tobytes())
        e.stdin.close(); e.wait()
        man.append({"file": os.path.basename(fn), "item": it["id"], "sec": round(len(src) / 30, 1), "mb": round(os.path.getsize(fn) / 1e6, 2), "size": f"{Wv}x640"})
        if it["id"] in ("V1_k3main", "V2_k3opp", "V4_k2", "V3_k4fail"):
            # per-step data of the whole 20 s episode (D1)
            z = {n: np.load(f"{D}/traj/{n}s{it['seed'][n]}_{it['block']}.npz") for n in nets}; k = {n: list(z[n]["ids"]).index(it["env"]) for n in nets}
            with open(f"{F}/{it['id']}_steps.csv", "w") as fcsv:
                fcsv.write("time_s,cmd_speed_mps," + ",".join(f"v_along_cmd_{n}_mps,base_height_{n}_m,terminated_{n}" for n in nets) + "\n")
                for t in range(999):
                    c = z[nets[0]]["cmd"][0, k[nets[0]], :2]; cn = float(np.linalg.norm(c)); row = [f"{t * 0.02:.2f}", f"{cn:.4f}"]
                    for n in nets:
                        a = bool(z[n]["alive"][t, k[n]]); v = z[n]["vb"][t, k[n], :2]
                        row += [f"{float((v * c).sum() / max(cn, 1e-6)) if a else 0.0:.4f}", f"{float(z[n]['pos'][t, k[n], 2]) if a else float('nan'):.4f}", str(int(not a))]
                    fcsv.write(",".join(row) + "\n")
            man.append({"file": f"{it['id']}_steps.csv", "item": it["id"]})
            # stills: frame at 5.2 s (red just appeared), last frame; with burnt-in text and clean
            i52 = 260 - t0; frame(i52, False).save(f"{F}/{it['id']}_t5.2s.png"); frame(nsrc - 1, True).save(f"{F}/{it['id']}_lastframe.png")
            for n in nets:
                Image.fromarray(raw[n][nsrc - 1]).save(f"{F}/{it['id']}_{n}_lastframe_clean_1280x720.png"); Image.fromarray(raw[n][i52]).save(f"{F}/{it['id']}_{n}_t5.2s_clean_1280x720.png")
            man.append({"file": f"{it['id']}_t5.2s.png / _lastframe.png / _<net>_*_clean_1280x720.png", "item": it["id"]})
        print("[post2]", it["id"], "done", flush=True); del raw
    for a, b in (("S1_cover_t0500.png", "S1_cover_1800x2000.png"), ("S2_closeup_t0300.png", "S2_closeup_2400x1600.png"), ("S3_overview.png", "S3_overview_2400x1800.png")):
        if os.path.exists(f"{D}/raw2/{a}") and not only:
            subprocess.run(["cp", f"{D}/raw2/{a}", f"{F}/{b}"]); man.append({"file": b, "item": b[:2]})
    json.dump(man, open(f"{F}/manifest{'_' + '_'.join(only) if only else ''}.json", "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    a = sys.argv[1]
    if a == "perclass":
        cmd_perclass(parse_seeds(sys.argv[2]), sys.argv[3])
    elif a == "plan":
        cmd_plan(sys.argv[2], sys.argv[3])
    elif a == "pick":
        cmd_pick(sys.argv[2])
    elif a == "pick2":
        cmd_pick2(sys.argv[2])
    elif a == "post2":
        cmd_post2(sys.argv[2], sys.argv[3].split(",") if len(sys.argv) > 3 else None)
    elif a == "post":
        cmd_post(sys.argv[2], sys.argv[3].split(",") if len(sys.argv) > 3 else None)
