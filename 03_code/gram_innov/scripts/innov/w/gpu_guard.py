#!/usr/bin/env python3
"""GPU guard for our own eval/recording workers (12-07).

Every 60 s, per GPU:
  hot_iter : a critical training (GRAM / DR source.train, not robot_lab) on this GPU has a
             mean of its last 5 iteration times > 3x its own median over the last 2000 iterations
             -> pause ALL our eval/recording workers that start jobs on this GPU
  hot_mem  : GPU memory used > 85 % -> keep at most ONE cm eval worker on this GPU running,
             pause robot_lab eval workers on it; pause the recorder (it chooses its GPU itself)
Pause = SIGSTOP of the worker's bash loop processes only; a job already running finishes,
the next one does not start. Resume (SIGCONT) only pids this guard paused, after 3 cool checks.
Manual pauses listed in PAUSED_FOR_USER.txt by hand are never resumed by this guard.
Only processes of user robotic_dog whose cmdline contains lyy_ws or scripts/cmap/ are touched.
Every pause/resume is logged with pid and time to logs_console/PAUSED_FOR_USER.txt.
Stop: kill -TERM <pid in logs_console/gpu_guard.pid>; it then resumes what it paused and exits.

12-07 00:55 additions:
  * baseline per training run is frozen: the stored value only moves DOWN (min of stored and the current
    median of the last 2000 iteration times), so hours of slow iterations cannot raise it.
  * policy file logs_console/gpu_guard_policy.txt (re-read every check), lines:
        hold <kind>|<gpu>|<name>    keep this worker loop paused (e.g. hold cm|1|c1_0, hold rl|1|r1)
        maxcm <gpu> <n>             at most n cm eval worker loops running on this GPU
        norl <gpu>                  no robot_lab eval worker on this GPU
    Held workers are recorded as paused by the guard, so deleting the hold line resumes them after 3 cool checks.
"""
import os, re, signal, subprocess, time, json, statistics, sys

I = "/data3/robotic_dog/lyy_ws/gram_innov"
LOG = f"{I}/logs_console/PAUSED_FOR_USER.txt"
GLOG = f"{I}/logs_console/gpu_guard.log"
STATE = f"{I}/logs_console/gpu_guard_state.json"
MEM_FRAC, ITER_X, COOL_N = 0.85, 3.0, 3
ME = "robotic_dog"
running = True


def now():
    return time.strftime("%F_%T")


def plog(msg):
    with open(LOG, "a") as f:
        f.write(f"{now()} {msg}\n")


def glog(msg):
    with open(GLOG, "a") as f:
        f.write(f"{now()} {msg}\n")


def procs():
    out = []
    for d in os.listdir("/proc"):
        if not d.isdigit():
            continue
        try:
            st = os.stat(f"/proc/{d}")
            import pwd
            if pwd.getpwuid(st.st_uid).pw_name != ME:
                continue
            cmd = open(f"/proc/{d}/cmdline", "rb").read().replace(b"\0", b" ").decode(errors="ignore")
            stat = open(f"/proc/{d}/stat").read()
            state = stat[stat.rfind(")") + 2]
            out.append((int(d), cmd, state))
        except Exception:
            pass
    return out


def ours(cmd):
    return "lyy_ws" in cmd or "scripts/cmap/" in cmd


def env_gpu(pid):
    try:
        for kv in open(f"/proc/{pid}/environ", "rb").read().split(b"\0"):
            if kv.startswith(b"CUDA_VISIBLE_DEVICES="):
                return kv.split(b"=", 1)[1].decode()
    except Exception:
        pass
    return None


def gpu_mem():
    r = subprocess.run(["nvidia-smi", "--query-gpu=index,memory.used,memory.total",
                        "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=30)
    m = {}
    for line in r.stdout.strip().splitlines():
        i, u, t = [x.strip() for x in line.split(",")]
        m[i] = float(u) / float(t)
    return m


ITRE = re.compile(rb"Iteration time: ([0-9.]+)s")


def iter_times(logf):
    try:
        sz = os.path.getsize(logf)
        with open(logf, "rb") as f:
            f.seek(max(0, sz - 6_000_000))
            data = f.read()
        return [float(x) for x in ITRE.findall(data)]
    except Exception:
        return []


POLICY = f"{I}/logs_console/gpu_guard_policy.txt"


def policy():
    hold, maxcm, norl = set(), {}, set()
    try:
        for line in open(POLICY):
            p = line.split()
            if len(p) >= 2 and p[0] == "hold":
                hold.add(p[1])
            elif len(p) >= 3 and p[0] == "maxcm":
                maxcm[p[1]] = int(p[2])
            elif len(p) >= 2 and p[0] == "norl":
                norl.add(p[1])
    except FileNotFoundError:
        pass
    return hold, maxcm, norl


def critical(ps, s):
    """critical trainings: GRAM/DR source.train python processes, running (not stopped)."""
    res = []
    bases = s.setdefault("base", {})
    for pid, cmd, st in ps:
        if "source.train" in cmd and ours(cmd) and "python" in cmd.split()[0] and st != "T":
            try:
                logf = os.readlink(f"/proc/{pid}/fd/1")
            except Exception:
                continue
            g = env_gpu(pid)
            t = iter_times(logf)
            if len(t) < 50 or g is None:
                continue
            m = re.search(r"--run_name (\S+)", cmd)
            name = m.group(1) if m else str(pid)
            med = statistics.median(t[-2000:])
            base = min(bases.get(name, med), med)
            bases[name] = base
            cur = sum(t[-5:]) / 5
            res.append(dict(pid=pid, gpu=g, name=name, base=base, cur=cur))
    return res


def workers(ps):
    """worker loops keyed by group: ('cm', gpu, name), ('rl', gpu, name), ('rec', None, name)."""
    w = {}
    for pid, cmd, st in ps:
        if not ours(cmd) or not cmd.startswith("/bin/bash"):
            continue
        m = re.search(r"cm_worker\.sh (\d+) (\S+)", cmd)
        if m:
            w.setdefault(("cm", m.group(1), m.group(2)), []).append((pid, st)); continue
        m = re.search(r"rl_worker\.sh (\d+) (\S+)", cmd)
        if m:
            w.setdefault(("rl", m.group(1), m.group(2)), []).append((pid, st)); continue
        m = re.search(r"(rec_k2|rec_v1207|rec_crl)\.sh", cmd)
        if m:
            w.setdefault(("rec", None, m.group(1)), []).append((pid, st))
    return w


def load_state():
    try:
        return json.load(open(STATE))
    except Exception:
        return {"paused": {}, "cool": {}}


def save_state(s):
    json.dump(s, open(STATE, "w"))


def sig(pid, s, why):
    try:
        cmd = open(f"/proc/{pid}/cmdline", "rb").read().replace(b"\0", b" ").decode(errors="ignore")
        import pwd
        if pwd.getpwuid(os.stat(f"/proc/{pid}").st_uid).pw_name != ME or not ours(cmd):
            return False
        os.kill(pid, s)
        plog(f"{'SIGSTOP' if s == signal.SIGSTOP else 'SIGCONT'} {pid} [gpu_guard: {why}] {cmd[:110]}")
        return True
    except Exception:
        return False


def stop_handler(*_):
    global running
    running = False


def main():
    signal.signal(signal.SIGTERM, stop_handler)
    open(f"{I}/logs_console/gpu_guard.pid", "w").write(str(os.getpid()))
    s = load_state()
    glog(f"start pid={os.getpid()} MEM_FRAC={MEM_FRAC} ITER_X={ITER_X}")
    while running:
        try:
            ps = procs()
            mem = gpu_mem()
            crit = critical(ps, s)
            W = workers(ps)
            hold, maxcm, norl = policy()
            hot_iter = {g: [c for c in crit if c["gpu"] == g and c["cur"] > ITER_X * c["base"]] for g in mem}
            hot_mem = {g: mem[g] > MEM_FRAC for g in mem}
            # decide which worker groups must be paused
            want = {}
            for k in W:
                if "|".join(str(x) for x in k) in hold:
                    want[k] = "policy hold"
            for g in mem:
                cms = sorted([k for k in W if k[0] == "cm" and k[1] == g], key=lambda k: k[2])
                rls = [k for k in W if k[0] == "rl" and k[1] == g]
                if g in maxcm:
                    live = [k for k in cms if k not in want]
                    for k in live[maxcm[g]:]:
                        want.setdefault(k, f"policy maxcm gpu{g}={maxcm[g]}")
                if g in norl:
                    for k in rls:
                        want.setdefault(k, f"policy norl gpu{g}")
                if hot_iter[g]:
                    why = "gpu%s iter>3x: " % g + ",".join(f"{c['name']} {c['cur']:.1f}s vs {c['base']:.1f}s" for c in hot_iter[g])
                    for k in cms + rls:
                        want.setdefault(k, why)
                elif hot_mem[g]:
                    why = f"gpu{g} mem {mem[g]*100:.0f}%>85%: keep 1 cm worker"
                    live = [k for k in cms if k not in want]
                    for k in live[1:] + rls:
                        want.setdefault(k, why)
            if any(hot_iter.values()) or any(hot_mem.values()):
                for k in W:
                    if k[0] == "rec":
                        want[k] = "recorder picks its GPU itself; a GPU is hot"
            # pause
            for k, why in want.items():
                key = "|".join(str(x) for x in k)
                s["cool"][key] = 0
                for pid, st in W[k]:
                    if st != "T":
                        ok = sig(pid, signal.SIGSTOP, why)
                    else:
                        ok = why == "policy hold"   # already stopped by hand: adopt it so removing the hold resumes it
                    if ok:
                        s["paused"].setdefault(key, [])
                        if pid not in s["paused"][key]:
                            s["paused"][key].append(pid)
            # resume what we paused, after COOL_N cool checks
            for key in list(s["paused"].keys()):
                k = tuple(None if x == "None" else x for x in key.split("|"))
                if k in want:
                    continue
                s["cool"][key] = s["cool"].get(key, 0) + 1
                if s["cool"][key] >= COOL_N:
                    for pid in s["paused"][key]:
                        sig(pid, signal.SIGCONT, f"{key} cool for {COOL_N} checks")
                    del s["paused"][key]
            save_state(s)
            glog("mem " + " ".join(f"gpu{g}={mem[g]*100:.0f}%" for g in sorted(mem)) + " | crit " +
                 " ".join(f"{c['name']}@gpu{c['gpu']} {c['cur']:.1f}/{c['base']:.1f}s" for c in crit) +
                 " | guard-paused " + (",".join(s["paused"].keys()) or "-"))
        except Exception as e:
            glog(f"ERROR {e!r}")
        for _ in range(60):
            if not running:
                break
            time.sleep(1)
    for key, pids in s["paused"].items():
        for pid in pids:
            sig(pid, signal.SIGCONT, "guard exit")
    s["paused"] = {}
    save_state(s)
    glog("exit")


if __name__ == "__main__":
    main()
