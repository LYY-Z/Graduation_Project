## summary (upright rate; 1-dead = mean of the 4 one-dead classes, 2-dead = mean of the 6 two-dead classes)

| classifier | latch | none | 1 dead | 2 dead | 3 dead | 4 dead | whole leg | worst gap to true info, 1-/2-dead classes | false flag at 20 s, fault-free robots | median time to fully correct, 1 / 2 / 3 / 4 dead / whole leg (s) | rule met |
|---|---|---|---|---|---|---|---|---|---|---|---|
| true info (upper) | – | 1.00 | 0.98 | 0.89 | 0.67 | 0.48 | 0.81 | – | – | – | – |
| M4 s1 deployed | – | 1.00 | 0.96 | 0.72 | 0.42 | 0.13 | 0.28 | – | – | – | – |
| MLP H=16 DAgger round 3 (5.4) | no latch | 1.00 | 0.95 | 0.78 | 0.54 | 0.31 | 0.74 | 0.13 | 0.008 | 0.10 / 0.18 / 0.26 / 0.38 / 0.04 | no |
| GRU-50 g0 (offline data) | no latch | 1.00 | 0.96 | 0.80 | 0.55 | 0.33 | 0.75 | 0.17 | 0.007 | 0.10 / 0.14 / 0.22 / 0.34 / 0.04 | no |
| GRU-50 DAgger 1 | no latch | 1.00 | 0.96 | 0.80 | 0.55 | 0.34 | 0.76 | 0.13 | 0.004 | 0.08 / 0.14 / 0.22 / 0.40 / 0.04 | no |
| GRU-50 DAgger 2 | no latch | 1.00 | 0.97 | 0.82 | 0.57 | 0.35 | 0.76 | 0.10 | 0.004 | 0.08 / 0.14 / 0.20 / 0.36 / 0.04 | no |
| GRU-50 DAgger 3 | no latch | 1.00 | 0.96 | 0.82 | 0.58 | 0.34 | 0.76 | 0.13 | 0.006 | 0.10 / 0.14 / 0.21 / 0.32 / 0.04 | no |

## per class, best closed loop (GRU-50 DAgger 2, no latch) — upright, and at the end of the run among survivors: any dead actuator missed / any healthy actuator flagged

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

- GRU-50 g0 (offline data) B2: 1.000
- GRU-50 g0 (offline data) S3: 1.000
- GRU-50 DAgger 1 B2: 0.950
- GRU-50 DAgger 1 S3: 0.954
- GRU-50 DAgger 2 B2: 0.933
- GRU-50 DAgger 2 S3: 0.930
- GRU-50 DAgger 3 B2: 0.774
- GRU-50 DAgger 3 S3: 0.773
