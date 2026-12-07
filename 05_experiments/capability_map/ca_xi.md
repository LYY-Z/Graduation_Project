# EXP-I: direct identification of dead actuators

robots 24576 (6 runs; train 19660, test 4916), window 160 steps (onset at index 100), features per step 69 (obs 53 + previous action 16), device cuda

training samples (alive robot-steps): 1985761


### H = 16 steps (0.32 s), held-out robots (no extra disturbance)

exact match of the whole 16-dim health vector (all 16 right), at 0.1 / 0.2 / 0.5 / 1.0 s after onset (n at 0.1 s):

| group | 0.1 s | 0.2 s | 0.5 s | 1.0 s | n |
|---|---|---|---|---|---|
| 0 dead (no fault) | 0.98 | 0.98 | 0.98 | 0.98 | 965 |
| 1 dead | 0.35 | 0.54 | 0.71 | 0.72 | 814 |
| 2 dead | 0.17 | 0.34 | 0.50 | 0.46 | 835 |
| 3 dead | 0.09 | 0.19 | 0.36 | 0.35 | 312 |
| 4 dead (random) | 0.02 | 0.13 | 0.20 | 0.16 | 346 |
| whole leg | 0.80 | 0.89 | 0.94 | 0.95 | 1643 |

same groups, split of the errors: all dead actuators found / no healthy actuator called dead (0.1 / 0.2 / 0.5 / 1.0 s)

| group | found 0.1 s / no false flag | found 0.2 s / no false flag | found 0.5 s / no false flag | found 1.0 s / no false flag |
|---|---|---|---|---|
| 0 dead (no fault) | 1.00 / 0.98 | 1.00 / 0.98 | 1.00 / 0.98 | 1.00 / 0.98 |
| 1 dead | 0.50 / 0.82 | 0.68 / 0.84 | 0.82 / 0.88 | 0.82 / 0.89 |
| 2 dead | 0.29 / 0.70 | 0.51 / 0.73 | 0.66 / 0.78 | 0.61 / 0.77 |
| 3 dead | 0.17 / 0.57 | 0.32 / 0.65 | 0.48 / 0.76 | 0.48 / 0.66 |
| 4 dead (random) | 0.05 / 0.58 | 0.18 / 0.69 | 0.26 / 0.76 | 0.22 / 0.65 |
| whole leg | 0.81 / 0.95 | 0.89 / 0.98 | 0.94 / 0.99 | 0.96 / 0.98 |
| per-actuator accuracy (all groups) | 0.948 | 0.967 | 0.979 | 0.979 | |
| dead hip detected (recall) | 0.80 | 0.87 | 0.92 | 0.90 | |
| dead thigh detected (recall) | 0.75 | 0.86 | 0.92 | 0.92 | |
| dead calf detected (recall) | 0.78 | 0.89 | 0.93 | 0.93 | |
| dead wheel detected (recall) | 0.62 | 0.74 | 0.81 | 0.81 | |

false alarm (any actuator called dead when none is): before onset 0.016; robots never faulted, after onset time 0.018


### H = 16 steps (0.32 s), disturbed runs (pushes, constant forces, commands outside the training range; never in training)

exact match of the whole 16-dim health vector (all 16 right), at 0.1 / 0.2 / 0.5 / 1.0 s after onset (n at 0.1 s):

| group | 0.1 s | 0.2 s | 0.5 s | 1.0 s | n |
|---|---|---|---|---|---|
| 0 dead (no fault) | 0.96 | 0.96 | 0.96 | 0.96 | 2386 |
| 1 dead | 0.18 | 0.29 | 0.38 | 0.37 | 1892 |
| 2 dead | 0.07 | 0.17 | 0.28 | 0.26 | 1992 |
| 3 dead | 0.03 | 0.12 | 0.20 | 0.20 | 792 |
| 4 dead (random) | 0.02 | 0.07 | 0.10 | 0.10 | 915 |
| whole leg | nan | nan | nan | nan | 0 |

same groups, split of the errors: all dead actuators found / no healthy actuator called dead (0.1 / 0.2 / 0.5 / 1.0 s)

| group | found 0.1 s / no false flag | found 0.2 s / no false flag | found 0.5 s / no false flag | found 1.0 s / no false flag |
|---|---|---|---|---|
| 0 dead (no fault) | 1.00 / 0.96 | 1.00 / 0.96 | 1.00 / 0.96 | 1.00 / 0.96 |
| 1 dead | 0.28 / 0.86 | 0.39 / 0.87 | 0.48 / 0.87 | 0.46 / 0.89 |
| 2 dead | 0.15 / 0.75 | 0.28 / 0.76 | 0.40 / 0.76 | 0.38 / 0.77 |
| 3 dead | 0.07 / 0.66 | 0.19 / 0.65 | 0.29 / 0.69 | 0.29 / 0.71 |
| 4 dead (random) | 0.03 / 0.63 | 0.09 / 0.66 | 0.15 / 0.68 | 0.15 / 0.67 |
| whole leg | nan / nan | nan / nan | nan / nan | nan / nan |
| per-actuator accuracy (all groups) | 0.921 | 0.938 | 0.953 | 0.955 | |
| dead hip detected (recall) | 0.43 | 0.56 | 0.61 | 0.58 | |
| dead thigh detected (recall) | 0.38 | 0.55 | 0.67 | 0.67 | |
| dead calf detected (recall) | 0.40 | 0.57 | 0.68 | 0.65 | |
| dead wheel detected (recall) | 0.13 | 0.26 | 0.36 | 0.35 | |

false alarm (any actuator called dead when none is): before onset 0.038; robots never faulted, after onset time 0.043


## summary: exact match at 0.2 s after onset, held-out robots

| H | 1 dead | 2 dead | 3 dead | 4 dead | whole leg | no fault |
|---|---|---|---|---|---|---|
| 16 | 0.54 | 0.34 | 0.19 | 0.13 | 0.89 | 0.98 |
