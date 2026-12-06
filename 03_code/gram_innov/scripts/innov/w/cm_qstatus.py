"""Rewrite logs_console/QUEUE_STATUS.txt (12-06): one-look progress of the capability-map chain.

Called by every worker after each job, by every trainer after each training, and by cm_daemon.sh every 2 minutes.
Also writes results/cmap/.blocks_done (one line per finished model x suite block) for the daemon's auto-summary.
Reads only files; the only process query is `ps -u <me>` (no pgrep -f). Atomic replace (write tmp, rename).
"""
import glob, os, re, subprocess, time
from collections import Counter, defaultdict

I = "/data3/robotic_dog/lyy_ws/gram_innov"
RD, SC = f"{I}/results/cmap", f"{I}/scripts/cmap"
OUT, ST = f"{I}/logs_console/QUEUE_STATUS.txt", f"{I}/logs_console/cmap_status.log"
RUNS = f"{I}/runs/unitree_go2w_custom"
now = time.time()
ts = lambda t: time.strftime("%m-%d %H:%M", time.localtime(t))


def read_lines(p):
    try:
        return [l.rstrip("\n") for l in open(p, encoding="utf-8", errors="replace")]
    except OSError:
        return []


models = {}
for l in read_lines(f"{SC}/cm_models.txt"):
    if l and not l.startswith("#"):
        k, suf, alg, modes, ck = l.split("|")[:5]
        runs = sorted(glob.glob(f"{RUNS}/*_{suf}"))
        ready = bool(runs) and os.path.isfile(f"{runs[-1]}/{ck}")
        models[k] = (suf, ck, ready)

RLW = "/data3/robotic_dog/lyy_ws/robot_lab_ws/robot_lab"
for l in read_lines(f"{SC}/rl_models.txt"):      # robot_lab models (12-06): key|run tag|task|checkpoint
    if l and not l.startswith("#"):
        k, tag_, task_, ck = l.split("|")[:4]
        runs = sorted(glob.glob(f"{RLW}/logs/rsl_rl/*/*_{tag_}"))
        models[k] = (tag_, ck, bool(runs) and os.path.isfile(f"{runs[-1]}/{ck}"))

jobs = []
for fn, off in (("cm_jobs.txt", 0), ("rl_jobs.txt", 10)):
    for l in read_lines(f"{SC}/{fn}"):
        if l and not l.startswith("#"):
            p, m, s, t = l.split("|")[:4]
            jobs.append((int(p) + off, m, s, t))

stat = defaultdict(Counter)          # prio -> counts
block = defaultdict(lambda: [0, 0])  # (m, s) -> [done, total]
running, failed = [], []
for p, m, s, t in jobs:
    key = f"{m}__{s}__{t}"
    block[(m, s)][1] += 1
    if os.path.isfile(f"{RD}/{m}/{s}/{t}.json"):
        stat[p]["done"] += 1; block[(m, s)][0] += 1; continue
    nf = 0
    try:
        nf = int(open(f"{RD}/.fail/{key}").read().strip() or 0)
    except (OSError, ValueError):
        pass
    if os.path.isdir(f"{RD}/.lock/{key}"):
        stat[p]["running"] += 1
        try:
            w, g, t0 = open(f"{RD}/.lock/{key}/owner").read().split()
            since = float(t0)
        except (OSError, ValueError):
            w, g, since = "old-worker", "?", os.path.getmtime(f"{RD}/.lock/{key}")
        running.append((key, w, g, since))
        continue
    if nf >= 2:
        stat[p]["gave_up"] += 1; failed.append(key); continue
    if nf == 1:
        failed.append(key)
    stat[p]["ready" if models.get(m, (0, 0, False))[2] else "wait_model"] += 1

# throughput from the status log
st = read_lines(ST)
okt = []
for l in st:
    mm = re.match(r"OK (\S+) exit=\S+ (\d+)s gpu(\d) \S+ (\d\d-\d\d_\d\d:\d\d)", l)
    if mm:
        okt.append(mm.group(4))
yr = time.strftime("%Y")
okts = [time.mktime(time.strptime(f"{yr}-{x}", "%Y-%m-%d_%H:%M")) for x in okt]
last60 = sum(1 for x in okts if now - x <= 3600)
last180 = sum(1 for x in okts if now - x <= 3 * 3600) / 3.0
rate = max(last60, last180)  # jobs / hour

# processes (own user only)
try:
    ps = subprocess.run(["ps", "-u", str(os.getuid()), "-o", "pid=,etime=,args="], capture_output=True, text=True,
                        timeout=20).stdout.splitlines()
except Exception:
    ps = []
# subshells of a script show the same args: count distinct command lines
uniq = lambda pat: sorted({l.split(None, 2)[2] for l in ps if pat in l and "grep" not in l and len(l.split(None, 2)) == 3})
wk, tr, dm = uniq("cm_worker.sh"), uniq("cm_train.sh"), uniq("cm_daemon.sh")
rwk, rtr = uniq("rl_worker.sh"), uniq("rl_train.sh")
trainings = [l for l in ps if ("source.train" in l or "rsl_rl/train.py" in l) and "timeout" not in l and "/bin/python" in l]

try:
    g = subprocess.run(["nvidia-smi", "--query-gpu=index,utilization.gpu,memory.used,memory.total",
                        "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=20).stdout.split("\n")
    gpus = " | ".join(f"GPU{x.split(',')[0].strip()} {x.split(',')[1].strip()}% {int(x.split(',')[2]) // 1024}/"
                      f"{int(x.split(',')[3]) // 1024}GB" for x in g if x.strip())
except Exception:
    gpus = "nvidia-smi n/a"

L = [f"QUEUE_STATUS  updated {time.strftime('%Y-%m-%d %H:%M:%S %Z')}  (rewritten after every finished job/training and every 2 min)",
     f"processes: {len(wk)} eval workers + {len(rwk)} robot_lab eval workers, {len(tr)} + {len(rtr)} robot_lab training slots, "
     f"{len(trainings)} trainings running, "
     f"daemon {'alive' if dm else 'NOT RUNNING'} | {gpus}",
     f"eval throughput: {last60} jobs in the last 60 min (avg {last180:.0f}/h over 3 h)", "",
     "== eval jobs by priority (12-06 refocus: P1 GRAM-original M1 + native DR M0 seed 1, P2 seed 2, P3 seed 3, all axes;",
     "   RL1.. = robot_lab Go2-W policies (K2), see rl_jobs.txt) ==",
     "prio   done  running  ready  wait_model  gave_up   total   est. finish of this prio (at current rate)"]
cum = 0
names = {1: "P1", 2: "P2", 3: "P3", 4: "P4", 5: "P5", 11: "RL1", 12: "RL2", 13: "RL3", 14: "RL4"}
tot = Counter()
for p in sorted(stat):
    c = stat[p]; total = sum(c.values()); tot.update(c)
    cum += c["ready"] + c["running"] + c["wait_model"]
    eta = ts(now + cum / rate * 3600) if rate > 0 else "n/a"
    L.append(f"{names.get(p, p):5s} {c['done']:5d} {c['running']:8d} {c['ready']:6d} {c['wait_model']:11d} {c['gave_up']:8d} "
             f"{total:7d}   {eta if cum else 'done'}")
L.append(f"all   {tot['done']:5d} {tot['running']:8d} {tot['ready']:6d} {tot['wait_model']:11d} {tot['gave_up']:8d} {sum(tot.values()):7d}")
L += ["", "== running now =="]
for key, w, gg, since in sorted(running, key=lambda r: r[3]):
    L.append(f"  {key:45s} {w:10s} {gg:5s} {int((now - since) / 60):3d} min")

L += ["", "== trainings (cm_train.txt; checkpoint = done) =="]
for l in read_lines(f"{SC}/cm_train.txt"):
    if not l or l.startswith("#"):
        continue
    tag, hrs, ck = l.split("|")[:3]
    runs = sorted(glob.glob(f"{RUNS}/*_{tag}"))
    if runs and os.path.isfile(f"{runs[-1]}/{ck}"):
        state = "DONE"
    else:
        lock = f"{RD}/.tlock/{tag}"
        nf = read_lines(f"{lock}/failed")
        alive = any(f"--run_name {tag} " in x for x in trainings)
        it = ""
        tail = ""
        try:
            with open(f"{I}/runs/_console/{tag}.log", "rb") as f:
                f.seek(0, 2); f.seek(max(0, f.tell() - 30000)); tail = f.read().decode("utf-8", "replace")
        except OSError:
            pass
        mi = re.findall(r"Learning iteration (\d+)/(\d+)", tail)
        me = re.findall(r"ETA: ([\d.]+)s", tail)
        if mi:
            it = f" iter {mi[-1][0]}/{mi[-1][1]}"
        if me and alive:
            it += f", ETA {ts(now + float(me[-1]))}"
        state = ("RUNNING" + it) if alive else (f"FAILED x{nf[0]}" if nf else "queued")
    L.append(f"  {tag:24s} {state}")
for l in read_lines(f"{SC}/rl_train.txt"):
    if not l or l.startswith("#"):
        continue
    tag, hrs, task_, iters, seed_ = l.split("|")[:5]
    runs = sorted(glob.glob(f"{RLW}/logs/rsl_rl/*/*_{tag}"))
    if runs and (os.path.isfile(f"{runs[-1]}/model_{int(iters) - 1}.pt") or os.path.isfile(f"{runs[-1]}/model_{iters}.pt")):
        state = "DONE"
    else:
        nf = read_lines(f"{RD}/.tlock/{tag}/failed")
        alive = any(f"--run_name {tag}" in x for x in ps if "train.py" in x and "timeout" not in x)
        tail = ""
        try:
            with open(f"/data3/robotic_dog/lyy_ws/robot_lab_ws/console/{tag}.log", "rb") as f:
                f.seek(0, 2); f.seek(max(0, f.tell() - 30000)); tail = f.read().decode("utf-8", "replace")
        except OSError:
            pass
        mi_ = re.findall(r"Learning iteration (\d+)/(\d+)", tail); me = re.findall(r"ETA: ([\d.:]+)", tail)
        it = f" iter {mi_[-1][0]}/{mi_[-1][1]}" if mi_ else ""
        if me and alive:
            it += f", ETA {me[-1]}"
        state = ("RUNNING" + it) if alive else (f"FAILED x{nf[0]}" if nf else "queued")
    L.append(f"  {tag + ' (robot_lab)':24s} {state}")
mi = []
try:
    with open(f"{I}/runs/_console/go2w_dr_nofault_s1.log", "rb") as f:
        f.seek(0, 2); f.seek(max(0, f.tell() - 30000)); tail = f.read().decode("utf-8", "replace")
    mi = re.findall(r"Learning iteration (\d+)/(\d+)", tail)
except OSError:
    pass
m0 = models.get("M0", (0, 0, False))
L.append(f"  {'go2w_dr_nofault_s1 (M0)':24s} {'DONE' if m0[2] else ('RUNNING iter ' + '/'.join(mi[-1]) if mi else '?')}")

L += ["", f"== failures ({len(failed)} jobs failed at least once; a job is retried once, then given up) =="]
fl = [l for l in st if l.startswith(("FAILED", "TRAIN_FAILED"))]
L += ["  " + l[:220] for l in fl[-10:]] or ["  none"]
L += ["", "== last finished =="] + ["  " + l[:150] for l in [x for x in st if x.startswith(("OK", "TRAIN_", "SUMMARY"))][-8:]]
L += ["", "summary tables/PNGs: results/capmap/summary/ (rebuilt by the daemon when a model x axis block completes)",
      "full log: logs_console/cmap_status.log | per-job logs: logs_console/cmap/<model>__<axis>__<tag>.log"]

tmp = f"{OUT}.tmp{os.getpid()}"
open(tmp, "w", encoding="utf-8").write("\n".join(L) + "\n")
os.replace(tmp, OUT)
bd = sorted(f"{m}|{s}" for (m, s), (d, t) in block.items() if d == t and t > 0)
tmp = f"{RD}/.blocks_done.tmp{os.getpid()}"
open(tmp, "w").write("\n".join(bd) + "\n")
os.replace(tmp, f"{RD}/.blocks_done")
