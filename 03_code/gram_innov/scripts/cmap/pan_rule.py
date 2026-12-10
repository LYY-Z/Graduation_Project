"""12-10 S7.38 rule, applied literally to ca_pbal.py's B2 rows (2 decimals). Usage: pan_rule.py <ref key> <key>
Prints one line: PAN_RULE HELPS|NO_EFFECT plus the numbers. "helps" = 3-dead or 4-dead upright >= ref + 0.05, no B2 5-s row
(1 dead / 2 dead leg joints / 2 wheels / 3 dead / 4 dead; upright and upright-and-driving) lower than ref by >= 0.05, and
tracking >= 0.82."""
import re
import subprocess
import sys

ref, key = sys.argv[1], sys.argv[2]
out = subprocess.run([sys.executable, "scripts/cmap/ca_pbal.py", "results/ca", "results/ca/groups_B2.json", ref, key],
                     capture_output=True, text=True).stdout
rows = {}
for ln in out.splitlines():
    m = re.match(r"\|\s*(5s [^|]+?)\s*\|(.+)\|\s*$", ln)
    if m:
        rows[m.group(1)] = [c.strip() for c in m.group(2).split("|")]
need = ["5s 1 dead", "5s 2 dead (leg joints)", "5s 2 wheels", "5s 3 dead", "5s 4 dead"]
num = lambda s: [float(x) for x in s.split("/")]
worse, gain = [], {}
for r in need:
    a, b = num(rows[r][0]), num(rows[r][1])
    for i, nm in enumerate(("upright", "driving")):
        d = round(b[i] - a[i], 2)
        if d <= -0.05:
            worse.append(f"{r} {nm} {d:+.2f}")
    if r in ("5s 3 dead", "5s 4 dead"):
        gain[r] = round(b[0] - a[0], 2)
trk = float(rows["5s tracking"][1])
helps = max(gain.values()) >= 0.05 and not worse and trk >= 0.82
print(f"PAN_RULE {'HELPS' if helps else 'NO_EFFECT'} {key} vs {ref}: upright gain 3 dead {gain['5s 3 dead']:+.2f}, 4 dead "
      f"{gain['5s 4 dead']:+.2f}; rows >= 0.05 worse: {worse if worse else 'none'}; tracking {trk:.2f} | "
      + " ; ".join(f"{r}: {rows[r][0]} -> {rows[r][1]}" for r in need))
