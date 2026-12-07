# EXP-I: direct identification of dead actuators

robots 12288 (3 runs; train 9830, test 2458), window 160 steps (onset at index 100), features per step 69 (obs 53 + previous action 16), device cuda

training samples (alive robot-steps): 1035006


### H = 16 steps (0.32 s), held-out robots (no extra disturbance)

exact match of the whole 16-dim health vector (all 16 right), at 0.1 / 0.2 / 0.5 / 1.0 s after onset (n at 0.1 s):

| group | 0.1 s | 0.2 s | 0.5 s | 1.0 s | n |
|---|---|---|---|---|---|
| 0 dead (no fault) | 0.98 | 0.98 | 0.98 | 0.98 | 481 |
| 1 dead | 0.58 | 0.74 | 0.76 | 0.80 | 415 |
| 2 dead | 0.31 | 0.39 | 0.44 | 0.48 | 435 |
| 3 dead | 0.13 | 0.21 | 0.23 | 0.21 | 150 |
| 4 dead (random) | 0.06 | 0.12 | 0.08 | 0.10 | 173 |
| whole leg | 0.95 | 0.97 | 0.98 | 0.98 | 804 |

same groups, split of the errors: all dead actuators found / no healthy actuator called dead (0.1 / 0.2 / 0.5 / 1.0 s)

| group | found 0.1 s / no false flag | found 0.2 s / no false flag | found 0.5 s / no false flag | found 1.0 s / no false flag |
|---|---|---|---|---|
| 0 dead (no fault) | 1.00 / 0.98 | 1.00 / 0.98 | 1.00 / 0.98 | 1.00 / 0.98 |
| 1 dead | 0.70 / 0.86 | 0.85 / 0.87 | 0.89 / 0.84 | 0.87 / 0.90 |
| 2 dead | 0.48 / 0.65 | 0.59 / 0.66 | 0.61 / 0.71 | 0.62 / 0.72 |
| 3 dead | 0.25 / 0.55 | 0.36 / 0.54 | 0.41 / 0.60 | 0.36 / 0.58 |
| 4 dead (random) | 0.10 / 0.45 | 0.19 / 0.51 | 0.12 / 0.57 | 0.13 / 0.57 |
| whole leg | 0.96 / 0.99 | 0.98 / 0.99 | 0.99 / 1.00 | 0.99 / 1.00 |
| per-actuator accuracy (all groups) | 0.965 | 0.972 | 0.976 | 0.978 | |
| dead hip detected (recall) | 0.87 | 0.90 | 0.92 | 0.90 | |
| dead thigh detected (recall) | 0.88 | 0.91 | 0.93 | 0.91 | |
| dead calf detected (recall) | 0.90 | 0.93 | 0.93 | 0.93 | |
| dead wheel detected (recall) | 0.75 | 0.81 | 0.83 | 0.84 | |

false alarm (any actuator called dead when none is): before onset 0.017; robots never faulted, after onset time 0.019


## summary: exact match at 0.2 s after onset, held-out robots

| H | 1 dead | 2 dead | 3 dead | 4 dead | whole leg | no fault |
|---|---|---|---|---|---|---|
| 16 | 0.74 | 0.39 | 0.21 | 0.12 | 0.97 | 0.98 |
