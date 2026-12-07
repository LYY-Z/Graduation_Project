DAG_TRAINED d3 12-07_21:50 -rw-rw-r-- 1 robotic_dog robotic_dog 2809057 12月  7 21:50 
## summary (upright rate; 1-dead = mean of the 4 one-dead classes, 2-dead = mean of the 6 two-dead classes)

| classifier | latch | none | 1 dead | 2 dead | 3 dead | 4 dead | whole leg | worst gap to true info, 1-/2-dead classes | false flag at 20 s, fault-free robots | median time to fully correct, 1 / 2 / 3 / 4 dead / whole leg (s) | rule met |
|---|---|---|---|---|---|---|---|---|---|---|---|
| true info (upper) | – | 1.00 | 0.98 | 0.89 | 0.67 | 0.48 | 0.81 | – | – | – | – |
| M4 s1 deployed | – | 1.00 | 0.96 | 0.72 | 0.42 | 0.13 | 0.28 | – | – | – | – |
| original (true-info data, onset −2 s … +1.2 s) | no latch | 0.98 | 0.74 | 0.47 | 0.17 | 0.05 | 0.44 | 0.60 | 0.605 | 0.42 / 1.25 / never / never / 1.25 | no |
| original (true-info data, onset −2 s … +1.2 s) | latch N=3 | 0.96 | 0.65 | 0.38 | 0.13 | 0.05 | 0.29 | 0.63 | 0.286 | 0.57 / never / never / never / never | no |
| original (true-info data, onset −2 s … +1.2 s) | latch N=8 | 1.00 | 0.73 | 0.45 | 0.17 | 0.07 | 0.26 | 0.58 | 0.051 | 0.80 / never / never / never / never | no |
| true-info data, whole run (control) | no latch | 1.00 | 0.76 | 0.49 | 0.17 | 0.06 | 0.37 | 0.59 | 0.106 | 0.38 / 1.45 / never / never / never | no |
| true-info data, whole run (control) | latch N=3 | 1.00 | 0.68 | 0.41 | 0.15 | 0.07 | 0.29 | 0.60 | 0.075 | 0.52 / never / never / never / never | no |
| true-info data, whole run (control) | latch N=8 | 1.00 | 0.73 | 0.44 | 0.15 | 0.09 | 0.28 | 0.55 | 0.020 | 0.88 / never / never / never / never | no |
| DAgger round 1 | no latch | 1.00 | 0.92 | 0.76 | 0.47 | 0.23 | 0.72 | 0.21 | 0.023 | 0.12 / 0.24 / 0.36 / 0.84 / 0.06 | no |
| DAgger round 1 | latch N=3 | 1.00 | 0.86 | 0.61 | 0.31 | 0.12 | 0.64 | 0.40 | 0.109 | 0.18 / 0.52 / never / never / 0.10 | no |
| DAgger round 1 | latch N=8 | 1.00 | 0.87 | 0.64 | 0.35 | 0.17 | 0.49 | 0.37 | 0.031 | 0.26 / 0.56 / never / never / 0.24 | no |
| DAgger round 2 | no latch | 1.00 | 0.96 | 0.77 | 0.55 | 0.29 | 0.74 | 0.15 | 0.011 | 0.12 / 0.20 / 0.28 / 0.48 / 0.04 | no |
| DAgger round 2 | latch N=3 | 1.00 | 0.90 | 0.66 | 0.39 | 0.13 | 0.66 | 0.35 | 0.065 | 0.16 / 0.36 / never / never / 0.10 | no |
| DAgger round 2 | latch N=8 | 1.00 | 0.88 | 0.66 | 0.39 | 0.18 | 0.50 | 0.31 | 0.011 | 0.25 / 0.48 / never / never / 0.20 | no |
| DAgger round 3 | no latch | 1.00 | 0.95 | 0.78 | 0.54 | 0.31 | 0.74 | 0.13 | 0.008 | 0.10 / 0.18 / 0.26 / 0.38 / 0.04 | no |
| DAgger round 3 | latch N=3 | 1.00 | 0.90 | 0.68 | 0.36 | 0.15 | 0.66 | 0.31 | 0.051 | 0.16 / 0.36 / never / never / 0.08 | no |
| DAgger round 3 | latch N=8 | 1.00 | 0.87 | 0.68 | 0.39 | 0.19 | 0.52 | 0.31 | 0.013 | 0.24 / 0.48 / never / never / 0.20 | no |

## per class, best closed loop (DAgger round 3, no latch) — upright, and at the end of the run among survivors: any dead actuator missed / any healthy actuator flagged

| class | true info | closed loop | M4 s1 deployed | missed (survivors) | false flag (survivors) |
|---|---|---|---|---|---|
| none | 1.00 | 1.00 | 1.00 | 0.00 | 0.01 |
| 1_hip | 0.96 | 0.93 | 0.90 | 0.10 | 0.08 |
| 1_thigh | 1.00 | 0.94 | 0.98 | 0.05 | 0.09 |
| 1_calf | 0.98 | 0.94 | 0.97 | 0.03 | 0.09 |
| 1_wheel | 1.00 | 0.98 | 1.00 | 0.11 | 0.07 |
| 2_sameleg_joints | 0.89 | 0.77 | 0.59 | 0.40 | 0.24 |
| 2_sameleg_joint+wheel | 0.87 | 0.76 | 0.56 | 0.19 | 0.28 |
| 2_diagonal | 0.89 | 0.76 | 0.76 | 0.27 | 0.13 |
| 2_mirrored | 0.84 | 0.71 | 0.64 | 0.16 | 0.07 |
| 2_sameside | 0.85 | 0.72 | 0.75 | 0.16 | 0.11 |
| 2_two_wheels | 0.99 | 0.96 | 1.00 | 0.31 | 0.13 |
| 3_random | 0.67 | 0.54 | 0.42 | 0.45 | 0.23 |
| 4_random | 0.48 | 0.31 | 0.13 | 0.60 | 0.19 |
| whole leg | 0.81 | 0.74 | 0.28 | 0.01 | 0.00 |
F | 16 | 0.73 | 0.39 | 0.21 | 0.10 | 0.98 | 0.99 | false alarm (any actuator called dead when none is): before onset 0.002; robots never faulted, after onset time 0.005
d1 | 16 | 0.53 | 0.26 | 0.15 | 0.08 | 0.85 | 0.97 | false alarm (any actuator called dead when none is): before onset 0.012; robots never faulted, after onset time 0.042
d2 | 16 | 0.60 | 0.34 | 0.21 | 0.11 | 0.89 | 0.98 | false alarm (any actuator called dead when none is): before onset 0.009; robots never faulted, after onset time 0.025
d3 | 16 | 0.63 | 0.36 | 0.24 | 0.12 | 0.91 | 0.98 | false alarm (any actuator called dead when none is): before onset 0.008; robots never faulted, after onset time 0.021
