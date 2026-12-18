"""12-14 group-meeting videos: compose follow-camera PNG tiles (ca_eval_vid.py, results/vid/<id>_frames/dep_e<env>_t<step>.png)
into captioned H.264 clips. Usage: mk_ppt1214.py <spec.json> <out_dir> [only_clip]
spec: {"clips": [{"name", "lines": [top text lines], "panels": [{"label", "rate", "dir", "envs": [4 ints]}], "t0", "t1", "onset" (steps, 50 Hz),
        "layout": "pair" | "single"}]}
Frames are every 2nd control step (25 fps = real time). Layout "pair": 1920x1080 = top band (len(lines) x 120 px) + two 2x2 panels of
480x360 tiles (960x720 each) side by side; panel label (white on dark box) top-left of each panel; "故障发生" red box for 3 s from the onset.
"single": 1920x1080 = top band 120 px + one 2x2 panel of 640x480 tiles (1280x960), centred. All text: Noto Sans CJK Bold; the script
measures every text with PIL and fails if the ink height of a CJK glyph < 1080/14 or a line does not fit."""
import json, os, subprocess, sys, glob, tempfile
from PIL import ImageFont
SPEC, OUT = sys.argv[1], sys.argv[2]; ONLY = sys.argv[3] if len(sys.argv) > 3 else None
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"; FS = 82; FSM = 110; H = 1080; W = 1920
f = ImageFont.truetype(FONT, FS)
def ink(t, fs=FS):
    b = ImageFont.truetype(FONT, fs).getbbox(t); return b[2] - b[0], b[3] - b[1]
gh = ink("第")[1]; assert gh >= H / 14, f"glyph ink height {gh} < {H / 14:.1f}"
print(f"font {FS}px: CJK ink height {gh}px (>= {H / 14:.1f} = 1/14 of {H}); marker {FSM}px", flush=True)
tmp = tempfile.mkdtemp(prefix="mk1214_", dir=os.environ.get("TMPDIR", "/tmp")); k = [0]
def tf(s):
    k[0] += 1; p = os.path.join(tmp, f"t{k[0]}.txt"); open(p, "w", encoding="utf-8").write(s); return p
def dt(s, x, y, fs=FS, color="white", box="black@0.75", extra=""):
    return f"drawtext=fontfile={FONT}:textfile={tf(s)}:x={x}:y={y}:fontsize={fs}:fontcolor={color}:box=1:boxcolor={box}:boxborderw=14{extra}"
spec = json.load(open(SPEC)); os.makedirs(OUT, exist_ok=True)
for c in spec["clips"]:
    if ONLY and c["name"] != ONLY: continue
    if c["layout"] == "raw":   # old recorder clip: cover its old overlays (black boxes, source pixels), scale, big labels on top
        tb = 120 * len(c["lines"]); vh = H - tb; vw = vh * 16 // 9
        cx, cy, cw, ch = c["crop"]   # source-pixel crop that leaves out the old text boxes (top-left status, bottom-right motor grid)
        fl = [",".join([f"[0:v]setsar=1"] + [f"drawbox=x={x}:y={y}:w={w}:h={h}:color=black@1:t=fill" for x, y, w, h in c.get("cover", [])])
              + f",crop={cw}:{ch}:{cx}:{cy},scale={vw}:{vh},pad={W}:{H}:{(W - vw) // 2}:{tb}:black[c]"]
        v = "[c]"
        for i, s_ in enumerate(c["lines"]):
            w_, _ = ink(s_); assert w_ + 60 <= W, f"line too wide ({w_}px): {s_}"
            fl.append(f"{v}{dt(s_, '(w-text_w)/2', 12 + 120 * i, box='black@0.0')}[l{i}]"); v = f"[l{i}]"
        ts = c["onset_s"] - c.get("ss", 0); en = ":enable=between(t" + "\\," + f"{ts:.2f}" + "\\," + f"{ts + 3:.2f})"
        mx, my = c.get("marker_xy", ["(w-text_w)/2", tb + 24])   # raw clip: the marker is placed over the old event caption
        hold = c.get("hold", 0)   # freeze the last frame for <hold> s, labelled "（定格）"
        fl.append(f"{v}{dt('故障发生', mx, my, FSM, 'white', 'red@1.0', en)}" + (f",tpad=stop_mode=clone:stop_duration={hold}[hz]" if hold else "[v]"))
        if hold:
            eh = ":enable=gte(t" + "\\," + f"{c['dur']:.2f})"
            fl.append(f"[hz]{dt('（定格）', 'w-text_w-60', H - 140, FS, 'white', 'black@0.75', eh)}[v]")
        dst = os.path.join(OUT, c["name"] + ".mp4")
        cut = (["-ss", str(c["ss"]), "-t", str(c["dur"])] if "ss" in c else [])   # cut before the old recorder's reset
        cmd = ["ffmpeg", "-y", "-v", "error"] + cut + ["-i", c["src"], "-filter_complex", ";".join(fl), "-map", "[v]", "-r", "25", "-c:v", "libx264",
               "-preset", "slow", "-crf", str(c.get("crf", 26)), "-pix_fmt", "yuv420p", "-an", "-movflags", "+faststart", dst]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode: print("FAILED", c["name"], r.stderr[-800:]); sys.exit(1)
        print("OK", dst, subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration,size:stream=codec_name,width,height,nb_frames", "-of", "compact", dst],
                                        capture_output=True, text=True).stdout.strip().replace("\n", " "))
        continue
    t0, t1, on = c["t0"], c["t1"], c.get("onset"); n = (t1 - t0) // 2
    ins, fl = [], []
    single = c["layout"] == "single"; tb = 120 * len(c["lines"]); th = (H - tb) // 2   # picture as large as possible
    from PIL import Image
    _sw, _sh = Image.open(os.path.join(c["panels"][0]["dir"], f"dep_e{c['panels'][0]['envs'][0]:05d}_t{t0:04d}.png")).size
    tw = (th * _sw // _sh) // 2 * 2 if single else W // 4
    if not single: th = min(th, tw * _sh // _sw) // 2 * 2
    for p in c["panels"]:
        for e in p["envs"]:
            fr = [os.path.join(p["dir"], f"dep_e{e:05d}_t{t:04d}.png") for t in range(t0, t1, 2)]
            miss = [x for x in fr if not os.path.exists(x)]; assert not miss, f"{c['name']}: {len(miss)} frames missing, e.g. {miss[0]}"
            lst = os.path.join(tmp, f"{c['name']}_{len(ins)}.txt")
            open(lst, "w").write("".join(f"file '{x}'\nduration 0.04\n" for x in fr))
            ins.append(lst)
    for i in range(len(ins)): fl.append(f"[{i}:v]scale={tw}:{th},setsar=1,drawbox=x=0:y=0:w=iw:h=ih:color=black:t=2[s{i}]")   # thin lines between tiles
    for j, p in enumerate(c["panels"]):
        a = 4 * j
        fl.append(f"[s{a}][s{a+1}][s{a+2}][s{a+3}]xstack=inputs=4:layout=0_0|w0_0|0_h0|w0_h0[g{j}]")
        right = (j == 1)   # right panel: labels right-aligned (the fault marker sits top-centre between the two labels)
        xs = "w-text_w-30" if right else "30"
        g = f"[g{j}]"
        for key, y in (("label", "24"), ("rate", "h-text_h-30")):
            if p.get(key):
                w_, _ = ink(p[key]); assert w_ + 60 <= 2 * tw, f"{key} too wide: {p[key]} {w_}"
                fl.append(f"{g}{dt(p[key], xs, y)}[{key}{j}]"); g = f"[{key}{j}]"
        fl.append(f"{g}null[h{j}]")
    if single:
        fl.append(f"[h0]pad={W}:{H}:{(W - 2 * tw) // 2}:{tb}:black[c]")
    else:
        y0 = tb + (H - tb - 2 * th) // 2   # 12-px white divider between the two models' panels
        fl.append(f"[h0][h1]hstack=inputs=2,pad={W}:{H}:0:{y0}:black,drawbox=x={W // 2 - 6}:y={y0}:w=12:h={2 * th}:color=white:t=fill[c]")
    v = "[c]"
    for i, s in enumerate(c["lines"]):
        w_, _ = ink(s); assert w_ + 60 <= W, f"line too wide ({w_}px): {s}"
        fl.append(f"{v}{dt(s, '(w-text_w)/2', 12 + 120 * i, box='black@0.0')}[l{i}]"); v = f"[l{i}]"
    if on is not None:
        ts = (on - t0) * 0.02
        en = ":enable=between(t" + "\\," + f"{ts:.2f}" + "\\," + f"{ts + 3:.2f})"
        fl.append(f"{v}{dt('故障发生', c.get('marker_x', '(w-text_w)/2'), c.get('marker_y', tb + 24), FSM, 'white', 'red@0.9', en)}[m]"); v = "[m]"
    fl.append(f"{v}null[v]")
    dst = os.path.join(OUT, c["name"] + ".mp4"); cmd = ["ffmpeg", "-y", "-v", "error"]
    for x in ins: cmd += ["-f", "concat", "-safe", "0", "-i", x]
    cmd += ["-filter_complex", ";".join(fl), "-map", "[v]", "-r", "25", "-c:v", "libx264", "-preset", "slow", "-crf", c.get("crf", 24),
            "-pix_fmt", "yuv420p", "-an", "-movflags", "+faststart", dst]
    cmd = [str(x) for x in cmd]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: print("FAILED", c["name"], r.stderr[-800:]); sys.exit(1)
    pr = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration,size:stream=codec_name,width,height,nb_frames", "-of", "compact", dst],
                        capture_output=True, text=True).stdout.strip().replace("\n", " ")
    print("OK", dst, pr)
