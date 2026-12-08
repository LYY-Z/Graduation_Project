## summary (upright rate; 1-dead = mean of the 4 one-dead classes, 2-dead = mean of the 6 two-dead classes)

| classifier | latch | none | 1 dead | 2 dead | 3 dead | 4 dead | whole leg | worst gap to true info, 1-/2-dead classes | false flag at 20 s, fault-free robots | median time to fully correct, 1 / 2 / 3 / 4 dead / whole leg (s) | rule met |
|---|---|---|---|---|---|---|---|---|---|---|---|
| true info (upper) | – | 1.00 | 0.98 | 0.89 | 0.67 | 0.48 | 0.81 | – | – | – | – |
| M4 s1 deployed | – | 1.00 | 0.96 | 0.72 | 0.42 | 0.13 | 0.28 | – | – | – | – |
| EXP-P + MLP round 3 (5.4) | threshold 0.5 | 1.00 | 0.95 | 0.78 | 0.54 | 0.31 | 0.74 | 0.13 | 0.008 | 0.10 / 0.18 / 0.26 / 0.38 / 0.04 | no |
| EXP-P + GRU DAgger 2 (P7) | threshold 0.5 | 1.00 | 0.97 | 0.82 | 0.57 | 0.35 | 0.76 | 0.10 | 0.004 | 0.08 / 0.14 / 0.20 / 0.36 / 0.04 | no |
| P6 + MLP round 3 | threshold 0.5 | 0.94 | 0.79 | 0.58 | 0.26 | 0.16 | 0.33 | 0.37 | 0.300 | 0.24 / 0.48 / 0.78 / 7.28 / 0.34 | no |
| P6 + MLP round 3 | probabilities | 0.93 | 0.79 | 0.57 | 0.26 | 0.14 | 0.31 | 0.41 | 0.305 | 0.26 / 0.50 / 0.98 / never / 0.34 | no |
| P6 + MLP round 4 (DAgger on P6) | threshold 0.5 | 0.93 | 0.81 | 0.60 | 0.29 | 0.16 | 0.45 | 0.44 | 0.013 | 0.08 / 0.16 / 0.26 / 0.52 / 0.04 | no |
| P6 + MLP round 4 (DAgger on P6) | probabilities | 0.92 | 0.81 | 0.58 | 0.31 | 0.15 | 0.45 | 0.42 | 0.010 | 0.08 / 0.16 / 0.26 / 0.48 / 0.04 | no |

## per class, best closed loop (EXP-P + GRU DAgger 2 (P7), threshold 0.5) — upright, and at the end of the run among survivors: any dead actuator missed / any healthy actuator flagged

| class | true info | closed loop | M4 s1 deployed | missed (survivors) | false flag (survivors) |
|---|---|---|---|---|---|
| none | 1.00 | 1.00 | 1.00 | 0.00 | 0.00 |
| 1_hip | 0.96 | 0.95 | 0.90 | 0.02 | 0.08 |
| 1_thigh | 1.00 | 0.98 | 0.98 | 0.01 | 0.04 |
| 1_calf | 0.98 | 0.96 | 0.97 | 0.01 | 0.02 |
| 1_wheel | 1.00 | 0.99 | 1.00 | 0.02 | 0.00 |
| 2_sameleg_joints | 0.89 | 0.81 | 0.59 | 0.11 | 0.11 |
| 2_sameleg_joint+wheel | 0.87 | 0.79 | 0.56 | 0.06 | 0.11 |
| 2_diagonal | 0.89 | 0.79 | 0.76 | 0.06 | 0.02 |
| 2_mirrored | 0.84 | 0.80 | 0.64 | 0.07 | 0.09 |
| 2_sameside | 0.85 | 0.76 | 0.75 | 0.08 | 0.07 |
| 2_two_wheels | 0.99 | 0.97 | 1.00 | 0.09 | 0.05 |
| 3_random | 0.67 | 0.57 | 0.42 | 0.23 | 0.13 |
| 4_random | 0.48 | 0.35 | 0.13 | 0.39 | 0.14 |
| whole leg | 0.81 | 0.76 | 0.28 | 0.01 | 0.00 |

## first second (warm-up, decision discarded): robots that WOULD have had a flag in t < 50 steps (no robot has a dead motor before onset at 5 s)

- EXP-P + GRU DAgger 2 (P7) B2: 0.933
- EXP-P + GRU DAgger 2 (P7) S3: 0.930
- P6 + MLP round 3 B2: 0.991
- P6 + MLP round 3 S3: 0.992
- P6 + MLP round 4 (DAgger on P6) B2: 0.963
- P6 + MLP round 4 (DAgger on P6) S3: 0.964
