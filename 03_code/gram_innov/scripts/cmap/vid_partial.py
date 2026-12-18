"""12-14 19:4x URGENT partial clips from the VID_LSC_main0 frames written so far (the run keeps going). Usage: vid_partial.py"""
import json, os, re, subprocess, sys
D = "/data3/robotic_dog/lyy_ws/gram_innov/results/vid/VID_LSC_main0_frames"
fs = os.listdir(D)
def last(e):
    ts = [int(m.group(1)) for f in fs for m in [re.match(rf"dep_e{e:05d}_t(\d+)\.png$", f)] if m]
    return max(ts) if ts else 0
t1 = min(last(e) for e in (0, 1, 2, 3, 76, 156, 236, 316)) + 2
print("last common frame step", t1 - 2, "->", (t1 - 100) * 0.02, "s of clip,", (t1 - 250) * 0.02, "s after the fault", flush=True)
spec = {"clips": [
 {"name": "V1_partial", "layout": "single", "t0": 100, "t1": t1, "crf": 26,
  "lines": ["四腿共用网络：正常行驶（不坏电机）", "随机方向行驶｜仿真"],
  "panels": [{"label": "", "dir": D, "envs": [0, 1, 2, 3]}]},
 {"name": "V2_LSC_partial", "layout": "single", "t0": 100, "t1": t1, "onset": 250, "crf": 26, "marker_y": 560, "marker_x": "w-text_w-20",
  "lines": ["第 5 秒 2 个电机失效：左后大腿、左前轮", "该类成功率 0.90，仿真，1 个随机种子"],
  "panels": [{"label": "四腿共用网络", "dir": D, "envs": [76, 156, 236, 316]}]}]}
json.dump(spec, open("tmp/vid_partial_spec.json", "w", encoding="utf-8"), ensure_ascii=False)
r = subprocess.run([sys.executable, "scripts/cmap/mk_ppt1214.py", "tmp/vid_partial_spec.json", "play/videos/ppt1214"], capture_output=True, text=True)
print(r.stdout[-1500:], r.stderr[-1500:])
