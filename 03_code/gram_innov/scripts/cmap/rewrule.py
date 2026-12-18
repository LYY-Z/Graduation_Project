"""12-14 §7.75 reviewer ruling 3: training-reward decline rule (fixed in advance) for the fixed-budget continuation R18LSCX.
Per iteration i (console log "Mean reward"): m100(i) = mean over i-99..i, m1000(i) = mean over i-1099..i-100 (the 1000 iterations before
the 100-window). Flag(i) = m100(i) < (1 - FRAC) * m1000(i). Trigger = flag holds for HOLD consecutive iterations. Iterations before
start + SKIP are not used (reward buffer starts empty after a resume). Defaults FRAC 0.20, HOLD 300, SKIP 100.
Usage: rewrule.py <console log> [FRAC HOLD SKIP]  -> prints the first trigger iteration (or none) and the lowest ratio m100 / m1000."""
import re, sys
L = sys.argv[1]; FRAC, HOLD, SKIP = (float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0.20, 300, 100)
it, rew = None, {}
for l in open(L, errors="ignore"):
    m = re.search(r"Learning iteration (\d+)/", l)
    if m: it = int(m.group(1)); continue
    m = re.search(r"Mean reward: (-?[0-9.]+|nan)", l)
    if m and it is not None and m.group(1) != "nan": rew[it] = float(m.group(1))
if not rew: print(f"{L}: no reward lines"); sys.exit(0)
s0 = min(rew) + SKIP; ks = sorted(k for k in rew if k >= s0)
run, trig, worst, trigs = 0, None, (9.0, None), []
for i in ks:
    w = [rew[j] for j in range(i - 99, i + 1) if j in rew and j >= s0]; p = [rew[j] for j in range(i - 1099, i - 99) if j in rew and j >= s0]
    if len(w) < 100 or len(p) < 1000: continue
    a, b = sum(w) / len(w), sum(p) / len(p)
    r = a / b if b > 0 else float("nan")
    if r == r and r < worst[0]: worst = (r, i)
    if b > 0 and a < (1 - FRAC) * b:
        run += 1
        if run >= HOLD and trig is None: trig = i
        if run == HOLD: trigs.append(i)
    else: run = 0
print(f"{L}: iterations {min(rew)}..{max(rew)}; rule m100 < {1 - FRAC:.2f} x m1000 for {HOLD} it (skip {SKIP}): "
      f"{'TRIGGER at ' + str(trig) if trig is not None else 'no trigger'}; lowest m100/m1000 {worst[0]:.3f} at {worst[1]}; all triggers {trigs}")
