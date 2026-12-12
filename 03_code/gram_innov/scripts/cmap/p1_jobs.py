"""12-12 branch B, after the 5 specialists (coordinator 03:45): eval-only job lines for (a) the gap re-measure vs the new base and
(b) the P1-12 mirror-teacher check, in one set of runs.
Usage (from gram_innov): p1_jobs.py <spec_ckpt> <base_key> <base_ckpt>   -> job lines on stdout (ca_worker format)
Per specialist k (keys P1S<k> from gpu_q44b_p1.sh) and for the base: one line per condition with W_P0_MIRPAIR=1 and the two groups
'<combo>;<mirror>' (1000 robots each; robot i + 1000 = mirror of robot i: mirrored startup state and command, as in P0-2 ②).
  W = worst damping cell W_P0_PASSIVE=0.2,0.5 (decision condition for (a), plan 分支 B 的执行补充 item 3), N = no damping (reported).
  Mode dep (deployable input, flags at once). Same line for specialist and base except the model -> paired.
(a) gap = specialist - base on the specialist's own combo, W, strict upright-and-driving; >= 0.15 enters the P1-1 list.
(b) P1-12 = specialist on the mirror combo (mirrored states) - on its own combo, W; |diff| <= 0.03 passes (P0-2 rule ②)."""
import sys

sck, bkey, bck = sys.argv[1:4]
MIR = {0: 1, 1: 0, 2: 3, 3: 2}   # FL <-> FR, RL <-> RR within each joint type (index = 4 * type + leg)
mir = lambda c: "+".join(str(x) for x in sorted(4 * (a // 4) + MIR[a % 4] for a in map(int, c.split("+"))))
CASES = [("bFL", "8+12"), ("aFL", "4+8"), ("g", "3+4+6+11"), ("m", "1+6+13"), ("f", "4+8+11")]
BASE = "GRAM_LEGSHARE=1 W_ONSET=250 W_MASK_SEED=11 W_TERMBASE=1 W_P0=1 W_P0_MIRPAIR=1"
for k, c in CASES:
    for cond, env in (("W", " W_P0_PASSIVE=0.2,0.5"), ("N", "")):
        for key, ck in ((f"P1S{k}", sck), (bkey, bck)):
            print(f"P1G{cond}_{k}_{key}|ca|{key}|2000|{BASE}{env} W_DMASK=grp:{c};{mir(c)}|--checkpoint {ck}|dep")
