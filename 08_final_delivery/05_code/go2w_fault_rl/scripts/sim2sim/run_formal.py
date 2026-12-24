"""Driver of the formal evaluation: models.json x stages, one run_eval.py per cell, resumable.

  python run_formal.py --weights <dir> --logs <dir> --stage healthy        # no-fault runs + validity gate
  python run_formal.py --weights <dir> --logs <dir> --stage all            # healthy -> gate -> fault -> sensitivity

--stage all runs fault evaluations and is to be started only after the plan has passed review. Relaunching the same
command resumes: finished cells are skipped, unfinished ones continue from their shards. Logs, progress.json and the
MuJoCo log file go to --logs (outside the repository). While it runs, the machine is kept from sleeping.
"""
import argparse
import json
import os
import subprocess
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
NETS = ("phc", "msym", "lsc")
STAGES = dict(healthy=["--n", "4000"],
              dev=["--classes", os.path.join(HERE, "dev_classes.txt"), "--n", "100", "--n-k1", "500"],
              dyn=["--classes", os.path.join(HERE, "dev_classes.txt"), "--only-k", "2,3", "--n", "50",
                   "--friction", "dynamic"])


def models():
    """order: rotate the networks over the seed positions, so that an interruption leaves all three represented."""
    with open(os.path.join(HERE, "models.json"), encoding="utf-8") as f:
        ms = json.load(f)["models"]
    by = {n: sorted((m for m in ms if m["net"] == n), key=lambda m: m["seed"]) for n in NETS}
    return [by[n][i] for i in range(max(map(len, by.values()))) for n in NETS if i < len(by[n])]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--weights", required=True)
    ap.add_argument("--logs", required=True)
    ap.add_argument("--out", default=os.path.join(HERE, "results", "formal"))
    ap.add_argument("--stage", required=True, choices=("healthy", "all"))
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 4) - 8))
    a = ap.parse_args()
    for d in (a.logs, a.out):
        os.makedirs(d, exist_ok=True)
    a.weights, a.logs, a.out = map(os.path.abspath, (a.weights, a.logs, a.out))
    lock = open(os.path.join(a.logs, "driver.lock"), "w")
    if os.name == "nt":
        import ctypes
        import msvcrt
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)          # fails if another driver holds it
        k32 = ctypes.windll.kernel32
        k32.GetCurrentProcess.restype = ctypes.c_void_p
        k32.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        k32.SetPriorityClass(k32.GetCurrentProcess(), 0x4000)       # below normal; inherited by the workers
        k32.SetThreadExecutionState(0x80000001)                     # ES_CONTINUOUS | ES_SYSTEM_REQUIRED
    log = open(os.path.join(a.logs, "driver.log"), "a", encoding="utf-8", buffering=1)

    def say(s):
        line = time.strftime("%F %T ") + s
        log.write(line + "\n")
        if sys.stdout:
            print(line, flush=True)
    sys.excepthook = lambda t, v, tb: say("driver error: " + "".join(traceback.format_exception(t, v, tb)))

    def cell(m, stage):
        return os.path.join(a.out, f"{m['net']}_s{m['seed']}_{stage}")

    def progress(current):
        state = {f"{m['net']}_s{m['seed']}": {s: os.path.exists(cell(m, s) + ".json") for s in STAGES} for m in models()}
        with open(os.path.join(a.logs, "progress.json"), "w", encoding="utf-8") as f:
            json.dump(dict(time=time.strftime("%F %T"), current=current, done=state), f, indent=1)

    env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")
    stages = ["healthy"] if a.stage == "healthy" else ["healthy", "dev", "dyn"]
    say(f"driver start, stage={a.stage}, workers={a.workers}, pid={os.getpid()}")
    pending = []
    for stage in stages:
        for m in models():
            name = f"{m['net']}_s{m['seed']}"
            if not m.get("npz_md5"):
                pending.append(f"{name} {stage}")
                continue
            if os.path.exists(cell(m, stage) + ".json"):
                continue
            progress(f"{name} {stage}")
            say(f"start {name} {stage}")
            cmd = [sys.executable, os.path.join(HERE, "run_eval.py"), "--weights", a.weights, "--net", m["net"],
                   "--seed", str(m["seed"]), "--checkpoint", f"{m['checkpoint']} {m['ckpt_md5']}",
                   "--workers", str(a.workers), "--out", cell(m, stage)] + STAGES[stage]
            for attempt in (1, 2):
                rc = subprocess.call(cmd, stdout=log, stderr=log, cwd=a.logs, env=env)
                if rc == 0:
                    break
                say(f"{name} {stage}: exit code {rc} (attempt {attempt})")
            if rc != 0:
                say("stopped after two failures")
                sys.exit(1)
            say(f"done {name} {stage}")
        if stage == "healthy":
            import analyze
            hl = {}
            for m in models():
                p = cell(m, "healthy") + ".json"
                if os.path.exists(p):
                    with open(p, encoding="utf-8") as f:
                        hl.setdefault(m["net"], {})[m["seed"]] = json.load(f)["all"]["success"]
            bad = [f"{n}_s{s}" for n, v in analyze.validity(hl).items() for s, ok in v.items() if not ok]
            say(f"validity gate on {sum(map(len, hl.values()))} models: " + ("all pass" if not bad else f"FAIL {bad}"))
            if bad:
                say("stopped: check the interface before any fault evaluation (plan, validity gate)")
                sys.exit(2)
    progress(None)
    say("driver finished" + (f"; pending (no weights yet): {pending}" if pending else ""))


if __name__ == "__main__":
    main()
