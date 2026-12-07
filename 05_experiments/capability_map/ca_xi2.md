# EXP-I offline variants on the DAgger round-3 data (12 runs, 49152 robots; held-out robots = same 20 % as xi_clf_H16_d3)

## (i) coarse targets (MLP, last 16 steps): legs-with-a-dead-actuator exact / count exact, vs 16-actuator exact (round-3 classifier)

| group | legs 0.2 s | legs 0.5 s | count 0.2 s | count 0.5 s | 16-dim 0.2 s | 16-dim 0.5 s | n |
|---|---|---|---|---|---|---|---|
| no fault | 0.98 | 0.98 | 0.98 | 0.98 | 0.98 | 0.98 | 1967 |
| 1 dead | 0.59 | 0.76 | 0.47 | 0.68 | 0.63 | 0.79 | 1615 |
| 2 dead | 0.45 | 0.65 | 0.46 | 0.65 | 0.36 | 0.58 | 1622 |
| 3 dead | 0.36 | 0.54 | 0.22 | 0.31 | 0.24 | 0.37 | 666 |
| 4 dead | 0.32 | 0.45 | 0.50 | 0.52 | 0.12 | 0.25 | 674 |
| whole leg | 0.94 | 0.97 | 0.94 | 0.96 | 0.91 | 0.94 | 3287 |

## (ii) 16-dim target, exact match of the whole vector at 0.2 / 0.5 s; false alarm = any flag on fault-free robots (all logged steps)

| classifier | 1 dead | 2 dead | 3 dead | 4 dead | whole leg | false alarm |
|---|---|---|---|---|---|---|
| MLP H=16 (round-3 classifier, reference) | 0.63 / 0.79 | 0.36 / 0.58 | 0.24 / 0.37 | 0.12 / 0.25 | 0.91 / 0.94 | 0.015 |
| MLP H=50 | 0.52 / 0.74 | 0.29 / 0.51 | 0.19 / 0.31 | 0.07 / 0.22 | 0.87 / 0.94 | 0.017 |
| GRU over last 50 steps | 0.66 / 0.87 | 0.50 / 0.76 | 0.30 / 0.55 | 0.19 / 0.37 | 0.93 / 0.98 | 0.007 |

## (iii) 2 dead, held-out closed-loop robots, 0.5 s after onset: 1045 robots, 437 not exactly right

| error type | share of wrong |
|---|---|
| missed one or both, nothing extra | 0.54 |
| both found + extra flag(s) | 0.33 |
| swapped elsewhere | 0.07 |
| swapped within the same leg | 0.04 |
| swapped to the same joint type on another leg | 0.03 |

| true dead pair | predicted dead | count |
|---|---|---|
| RL_hip + RL_calf | RL_hip | 5 |
| FL_hip + FL_wheel | FL_hip | 5 |
| FR_hip + FR_wheel | FR_wheel | 5 |
| FL_wheel + FR_wheel | FR_wheel | 5 |
| RR_hip + FL_thigh | FL_thigh | 5 |
| FR_hip + RL_wheel | FR_hip | 4 |
| FL_wheel + RL_wheel | FL_wheel | 3 |
| RL_calf + FL_wheel | RL_calf | 3 |
| FL_calf + RR_calf | FL_calf | 3 |
| FR_thigh + FR_calf | FR_calf | 3 |

## (iv) detection (any actuator flagged) vs full identification, round-3 classifier, held-out closed-loop robots

| group | detected by 0.06 / 0.1 / 0.2 / 0.5 s | fully right by 0.06 / 0.1 / 0.2 / 0.5 s | n |
|---|---|---|---|
| 1 dead | 0.49 / 0.63 / 0.80 / 0.96 | 0.36 / 0.53 / 0.74 / 0.94 | 1208 |
| 2 dead | 0.71 / 0.83 / 0.95 / 1.00 | 0.11 / 0.25 / 0.53 / 0.88 | 1208 |
| 3 dead | 0.84 / 0.94 / 0.99 / 1.00 | 0.05 / 0.12 / 0.41 / 0.75 | 505 |
| 4 dead | 0.93 / 0.98 / 1.00 / 1.00 | 0.00 / 0.03 / 0.20 / 0.51 | 510 |
| whole leg | 0.92 / 0.98 / 1.00 / 1.00 | 0.68 / 0.83 / 0.95 / 0.99 | 2445 |

fault-free closed-loop robots (n 1484): false detections (rising edges of 'any flagged') per robot per 20 s 3.53; robots with at least one false detection in the 9.7 s window 0.279; flagged step fraction 0.0183
