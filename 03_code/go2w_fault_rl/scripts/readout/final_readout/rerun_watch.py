#!/usr/bin/env python3
"""rerun_watch.py -- detached watcher: when a whole batch of pending data is complete, rerun run_readout.sh into a new time-stamped directory.
Looks only at file existence / job state / the validity manifest; it never reads an evaluation value.  It never creates tmp/g35/D3A_DONE.
  start:  cd <ws> && setsid nohup <py> -I tmp/g35/readout/rerun_watch.py loop > /dev/null 2>&1 < /dev/null &
  once :  <py> -I tmp/g35/readout/rerun_watch.py status      stop: touch tmp/g35/readout/WATCH_STOP
log: readout/rerun_watch.log   done batches: readout/rerun_watch.done   newest dir: readout/LATEST_SERVER.txt"""
import fcntl, os, subprocess, sys, time

R = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, R)
import ro_lib as L

G = L.G35
LOG, DONE = f"{R}/rerun_watch.log", f"{R}/rerun_watch.done"


def log(s):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(time.strftime("%Y-%m-%dT%H:%M:%S%z ") + s + "\n")


def ready(r):
    return all(L.files_ready(f"{L.CA}/G1W_{r['key']}_{b}") for b in L.BL)


def nfail(i):
    try:
        return sum(1 for l in open(f"{G}/evalq/fail/{i}", errors="replace") if l.strip())
    except OSError:
        return 0


def batches():
    """{name: (complete, 'n_done/n_needed')}"""
    M = L.build_manifest()
    out = {}

    def reads(name, arms, rps):
        rr = [r for r in M if r["arm"] in arms and r["rp"] in rps and r["status"] not in ("invalid", "cut")]
        n = sum(r["status"] == "ok" and ready(r) for r in rr)
        out[name] = (bool(rr) and n == len(rr), f"{n}/{len(rr)}")

    reads("H2_long23499", L.NETS, (23499,))
    reads("T3_A1", ("A1",), (5000, 10000))
    reads("T4_FIX_H5", ("FIX",), (5000, 10000))
    reads("T5a_NOBIT", ("NOBIT",), (5000, 10000))
    reads("T5b_KP", ("KP",), (5000, 10000))

    bad = {r["key"] for r in M if r["status"] == "invalid"}
    J = {}
    if os.path.exists(f"{G}/evalq/jobs.txt"):
        for l in open(f"{G}/evalq/jobs.txt", errors="replace"):
            f = l.rstrip("\n").split("|")
            if len(f) >= 9 and f[2] not in bad:
                J[f[0]] = f[2]
    for name, pre in (("B3_mirror", "EQ_B3_"), ("B5_sensitivity", "EQ_B5_"), ("B7_testset", "EQ_B7_")):
        ids = [i for i in J if i.startswith(pre)]
        n = sum(L.files_ready(f"{G}/evalq/out/{i}") for i in ids)
        ok = bool(ids) and n == len(ids)
        if name == "B3_mirror":                                    # the plain net's 23499 jobs of the new seed are appended later
            need = [r["key"] for r in M if r["arm"] == "PHC" and r["rp"] == 23499 and r["status"] == "ok"]
            ok = ok and all(k in J.values() for k in need)
        ff = sum(nfail(i) >= 2 and not L.files_ready(f"{G}/evalq/out/{i}") for i in ids)
        out[name] = (ok, f"{n}/{len(ids)}" + (f" failed-twice {ff}" if ff else ""))

    # D3a data condition (plan 4.5): all dev read points of the main three nets AND the T3 10000 read points
    reads("_nets", L.NETS, (5000, 10000, 14500, 19000, 23499))
    reads("_a1", ("A1",), (10000,))
    a, b = out.pop("_nets")[0], out.pop("_a1")[0]
    d3a = a and b
    return out, d3a


def tick():
    done = set(open(DONE, encoding="utf-8").read().split()) if os.path.exists(DONE) else set()
    B, d3a = batches()
    new = [k for k, v in B.items() if v[0] and k not in done]
    if new:
        d = f"tmp/g35/readout/out_{time.strftime('%Y%m%d_%H%M')}"
        os.makedirs(f"{L.ROOT}/{d}", exist_ok=True)
        log(f"batch complete: {','.join(new)} -> run_readout.sh --out {d}")
        with open(f"{L.ROOT}/{d}/run.log", "w") as f:
            rc = subprocess.run(["bash", "tmp/g35/readout/run_readout.sh", "--out", d], cwd=L.ROOT, stdout=f, stderr=subprocess.STDOUT, timeout=3600).returncode
        if rc == 0:
            with open(DONE, "a", encoding="utf-8") as f:
                f.write("".join(k + "\n" for k in new))
            with open(f"{R}/LATEST_SERVER.txt", "w", encoding="utf-8") as f:
                f.write(d + "\n")
            log(f"readout OK: {d} (main thread: copy to local final_results and update LATEST.txt)")
        else:
            log(f"readout FAILED exit={rc}, see {d}/run.log; will retry next tick")
    if d3a and not os.path.exists(f"{R}/D3A_DATA_READY.txt"):
        msg = ("D3a data condition met (all dev read points of the three main nets + A1 10000). D3A_DONE is NOT written by this watcher: "
               "main thread must first write and archive (md5) the H1-H4 conclusions and paper wording (plan 4.5), then touch tmp/g35/D3A_DONE; "
               "then B7: check tmp/g35/b7_build.sh key list (it names invalid plain seed 3), build, unlock, evalq.sh add.")
        with open(f"{R}/D3A_DATA_READY.txt", "w", encoding="utf-8") as f:
            f.write(time.strftime("%Y-%m-%dT%H:%M:%S%z ") + msg + "\n")
        log(msg)
    return B, d3a


def main():
    if sys.argv[1:] == ["status"]:
        B, d3a = batches()
        for k, v in B.items():
            print(f"{k:16s} complete={v[0]} {v[1]}")
        print("D3a data condition:", d3a)
        return
    lock = open(f"{R}/rerun_watch.lock", "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        sys.exit("already running")
    log(f"watcher started pid {os.getpid()}")
    last = ""
    t0 = time.time()
    while not os.path.exists(f"{R}/WATCH_STOP") and time.time() - t0 < 10 * 86400:
        try:
            B, _ = tick()
            s = " ".join(f"{k}={v[1]}" for k, v in B.items())
            if s != last and (not last or time.time() % 3600 < 600):
                log("progress " + s); last = s
            done = set(open(DONE, encoding="utf-8").read().split()) if os.path.exists(DONE) else set()
            if set(B) <= done:
                log("all batches read; watcher exits"); break
        except Exception as e:
            log(f"error: {type(e).__name__}: {e}")
        time.sleep(600)


if __name__ == "__main__":
    main()
