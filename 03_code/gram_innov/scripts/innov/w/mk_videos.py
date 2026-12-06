"""12-07 video post-processing: captions + side-by-side panels + smaller files. Usage: python3 mk_videos.py <manifest> <raw_dir> <out_dir>
Manifest line: folder | out_name(.mp4 omitted) | title | detail | glob1=label1 ; glob2=label2 ; ...   ('#' ignored)
glob is relative to raw_dir (e.g. K1_gram/*_force_lat60_gram.mp4). A line whose inputs are missing is skipped (logged MISSING),
an existing output is kept (resumable). Each output is checked with ffprobe; result lines go to <out_dir>/MK_STATUS."""
import glob
import os
import subprocess
import sys
import tempfile

MAN, RAW, OUT = sys.argv[1:4]
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
st = open(os.path.join(OUT, "MK_STATUS"), "a")
os.makedirs(OUT, exist_ok=True)
tmp = tempfile.mkdtemp(prefix="mkv_", dir=os.environ.get("TMPDIR", "/tmp"))


def tfile(txt, k):
    p = os.path.join(tmp, f"t{k}.txt")
    open(p, "w", encoding="utf-8").write(txt)
    return p


def probe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_name,width,height,nb_frames",
                        "-of", "compact", p], capture_output=True, text=True)
    return r.returncode == 0 and "duration=" in r.stdout, r.stdout.strip().replace("\n", " ")[:200]


k = 0
for line in open(MAN, encoding="utf-8"):
    line = line.strip()
    if not line or line.startswith("#"):
        continue
    folder, name, title, detail, panels = [x.strip() for x in line.split("|")]
    dst = os.path.join(OUT, folder, name + ".mp4")
    if os.path.isfile(dst) and probe(dst)[0]:
        continue
    ins = []
    for it in [x.strip() for x in panels.split(";") if x.strip()]:
        g, lab = it.split("=", 1) if "=" in it else (it, "")
        f = sorted(glob.glob(os.path.join(RAW, g)))
        if not f:
            ins = None
            st.write(f"MISSING {folder}/{name}: {g}\n"); st.flush()
            break
        ins.append((f[0], lab))
    if not ins:
        continue
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    n = len(ins)
    w, h = {1: (1280, 720), 2: (960, 540), 3: (640, 360)}.get(n, (480, 270))
    fs = {1: 30, 2: 28, 3: 22}.get(n, 18)
    fl = []
    for i, (f, lab) in enumerate(ins):
        k += 1
        s = f"[{i}:v]scale={w}:{h},setsar=1"
        if lab:
            s += f",drawtext=fontfile={FONT}:textfile={tfile(lab, k)}:x=12:y=10:fontsize={fs}:fontcolor=white:box=1:boxcolor=black@0.6:boxborderw=6"
        fl.append(s + f"[p{i}]")
    stack = "".join(f"[p{i}]" for i in range(n)) + (f"hstack=inputs={n}" if n > 1 else "null")
    k += 1; t1 = tfile(title, k); k += 1; t2 = tfile(detail, k)
    fl.append(stack + f",pad=iw:ih+96:0:96:black,drawtext=fontfile={FONT}:textfile={t1}:x=16:y=8:fontsize=36:fontcolor=white,"
              f"drawtext=fontfile={FONT}:textfile={t2}:x=16:y=56:fontsize=24:fontcolor=yellow[v]")
    cmd = ["ffmpeg", "-y", "-v", "error"]
    for f, _ in ins:
        cmd += ["-i", f]
    cmd += ["-filter_complex", ";".join(fl), "-map", "[v]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "27", "-pix_fmt", "yuv420p",
            "-an", "-movflags", "+faststart", dst]
    r = subprocess.run(cmd, capture_output=True, text=True)
    ok, info = probe(dst) if r.returncode == 0 else (False, r.stderr[-300:].replace("\n", " "))
    st.write(f"{'OK' if ok else 'FAILED'} {folder}/{name}.mp4 | {info}\n"); st.flush()
st.write("MK_DONE\n")
