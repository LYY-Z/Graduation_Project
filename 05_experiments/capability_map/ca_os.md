(OS_B2_M4s1: same robot upright in original run and rerun agree 0.76; upright 0.63 vs 0.63)
(OS_S3_M4s1: same robot upright in original run and rerun agree 0.78; upright 0.28 vs 0.27)
### M4 s1: 2264 robots, upright 0.44

| quantity at onset | bin edges (20/40/60/80 %) | upright, bins 1-5 (low → high) | best − worst |
|---|---|---|---|
| cmd |vx| | 0.20 / 0.40 / 0.61 / 0.80 | 0.45 0.42 0.42 0.43 0.49 | 0.07 |
| cmd |vy| | 0.20 / 0.39 / 0.59 / 0.81 | 0.46 0.50 0.47 0.43 0.36 | 0.14 |
| cmd |wz| (turning) | 0.03 / 0.07 / 0.11 / 0.18 | 0.45 0.40 0.45 0.48 0.43 | 0.08 |
| actual |vx| | 0.20 / 0.41 / 0.62 / 0.82 | 0.44 0.43 0.39 0.45 0.50 | 0.11 |
| actual |vy| | 0.04 / 0.26 / 0.51 / 0.73 | 0.44 0.43 0.50 0.47 0.37 | 0.13 |
| actual |wz| | 0.04 / 0.08 / 0.13 / 0.21 | 0.45 0.44 0.43 0.45 0.43 | 0.02 |
| speed error |v-cmd| | 0.07 / 0.11 / 0.15 / 0.22 | 0.46 0.46 0.44 0.46 0.39 | 0.07 |
| base height | 0.37 / 0.38 / 0.39 / 0.39 | 0.39 0.44 0.43 0.49 0.47 | 0.10 |
| lean toward dead side (roll, deg) | -3.43 / -0.43 / 0.32 / 3.17 | 0.49 0.45 0.58 0.37 0.32 | 0.26 |
| lean toward dead end (pitch, deg) | -2.37 / -0.39 / 0.27 / 2.30 | 0.29 0.39 0.60 0.44 0.49 | 0.31 |
| dead leg hip | -0.22 / -0.05 / 0.11 / 0.29 | 0.45 0.42 0.47 0.47 0.38 | 0.09 |
| dead leg thigh | 0.08 / 0.29 / 0.88 / 1.30 | 0.46 0.38 0.37 0.59 0.41 | 0.22 |
| dead leg calf | -1.46 / -1.33 / -1.20 / -1.09 | 0.53 0.43 0.36 0.44 0.45 | 0.16 |
| dead legs' wheel load share | 0.10 / 0.24 / 0.35 / 0.47 | 0.42 0.43 0.41 0.39 0.57 | 0.18 |

logistic (configuration fixed effects + 14 standardized quantities): held-out AUC configuration only 0.778 → with state 0.784. Largest effects (odds ratio per +1 SD): dead leg thigh 0.34; actual |vy| 0.61; speed error |v-cmd| 0.62

(OS_B2_M3: same robot upright in original run and rerun agree 0.75; upright 0.55 vs 0.54)
(OS_S3_M3: same robot upright in original run and rerun agree 0.81; upright 0.17 vs 0.15)
### M3: 2264 robots, upright 0.34

| quantity at onset | bin edges (20/40/60/80 %) | upright, bins 1-5 (low → high) | best − worst |
|---|---|---|---|
| cmd |vx| | 0.20 / 0.40 / 0.61 / 0.80 | 0.33 0.35 0.32 0.34 0.35 | 0.03 |
| cmd |vy| | 0.20 / 0.39 / 0.59 / 0.82 | 0.45 0.36 0.33 0.29 0.25 | 0.21 |
| cmd |wz| (turning) | 0.02 / 0.05 / 0.08 / 0.13 | 0.33 0.31 0.32 0.34 0.38 | 0.08 |
| actual |vx| | 0.20 / 0.39 / 0.60 / 0.79 | 0.34 0.34 0.33 0.34 0.34 | 0.02 |
| actual |vy| | 0.14 / 0.37 / 0.56 / 0.77 | 0.44 0.39 0.31 0.30 0.25 | 0.19 |
| actual |wz| | 0.04 / 0.07 / 0.12 / 0.19 | 0.40 0.33 0.30 0.31 0.34 | 0.10 |
| speed error |v-cmd| | 0.05 / 0.08 / 0.11 / 0.15 | 0.34 0.36 0.36 0.37 0.26 | 0.11 |
| base height | 0.39 / 0.39 / 0.40 / 0.40 | 0.38 0.29 0.32 0.35 0.34 | 0.09 |
| lean toward dead side (roll, deg) | -3.87 / -0.47 / 0.47 / 4.16 | 0.38 0.30 0.38 0.31 0.32 | 0.09 |
| lean toward dead end (pitch, deg) | -4.91 / -1.31 / 1.24 / 4.78 | 0.25 0.30 0.42 0.33 0.39 | 0.18 |
| dead leg hip | -0.25 / -0.06 / 0.10 / 0.27 | 0.38 0.34 0.29 0.34 0.33 | 0.09 |
| dead leg thigh | 0.59 / 0.82 / 1.11 / 1.34 | 0.32 0.36 0.30 0.30 0.41 | 0.11 |
| dead leg calf | -1.69 / -1.58 / -1.44 / -1.24 | 0.30 0.37 0.31 0.35 0.36 | 0.07 |
| dead legs' wheel load share | 0.01 / 0.23 / 0.38 / 0.51 | 0.24 0.39 0.36 0.33 0.36 | 0.14 |

logistic (configuration fixed effects + 14 standardized quantities): held-out AUC configuration only 0.825 → with state 0.843. Largest effects (odds ratio per +1 SD): speed error |v-cmd| 0.59; actual |vy| 0.71; cmd |vy| 0.78

(OS_B2_RLf1: same robot upright in original run and rerun agree 1.00; upright 0.39 vs 0.39)
(OS_S3_RLf1: same robot upright in original run and rerun agree 1.00; upright 0.09 vs 0.09)
### K2 (robot_lab): 2264 robots, upright 0.23

| quantity at onset | bin edges (20/40/60/80 %) | upright, bins 1-5 (low → high) | best − worst |
|---|---|---|---|
| cmd |vx| | 0.20 / 0.39 / 0.59 / 0.79 | 0.28 0.21 0.23 0.22 0.23 | 0.07 |
| cmd |vy| | 0.21 / 0.40 / 0.61 / 0.80 | 0.30 0.28 0.22 0.17 0.19 | 0.14 |
| cmd |wz| (turning) | 0.01 / 0.02 / 0.03 / 0.05 | 0.24 0.24 0.21 0.22 0.27 | 0.06 |
| actual |vx| | 0.19 / 0.39 / 0.58 / 0.79 | 0.27 0.24 0.22 0.22 0.23 | 0.05 |
| actual |vy| | 0.13 / 0.40 / 0.60 / 0.79 | 0.32 0.28 0.21 0.18 0.19 | 0.14 |
| actual |wz| | 0.04 / 0.08 / 0.14 / 0.21 | 0.23 0.22 0.25 0.24 0.22 | 0.03 |
| speed error |v-cmd| | 0.04 / 0.07 / 0.09 / 0.12 | 0.25 0.22 0.23 0.22 0.24 | 0.03 |
| base height | 0.38 / 0.39 / 0.39 / 0.40 | 0.17 0.19 0.27 0.27 0.28 | 0.11 |
| lean toward dead side (roll, deg) | -1.05 / -0.14 / 0.12 / 1.01 | 0.21 0.24 0.34 0.22 0.15 | 0.19 |
| lean toward dead end (pitch, deg) | -0.99 / -0.10 / 0.16 / 0.95 | 0.19 0.24 0.31 0.23 0.21 | 0.12 |
| dead leg hip | -0.11 / -0.03 / 0.02 / 0.10 | 0.28 0.23 0.22 0.25 0.19 | 0.09 |
| dead leg thigh | 0.76 / 0.79 / 0.82 / 0.85 | 0.23 0.22 0.27 0.26 0.19 | 0.08 |
| dead leg calf | -1.64 / -1.59 / -1.54 / -1.49 | 0.17 0.22 0.22 0.28 0.27 | 0.11 |
| dead legs' wheel load share | 0.09 / 0.22 / 0.36 / 0.48 | 0.22 0.26 0.25 0.23 0.22 | 0.04 |

logistic (configuration fixed effects + 14 standardized quantities): held-out AUC configuration only 0.834 → with state 0.835. Largest effects (odds ratio per +1 SD): cmd |vy| 0.77; base height 1.24; cmd |vx| 0.82

(OS_B2_PP: same robot upright in original run and rerun agree 0.82; upright 0.87 vs 0.86)
(OS_S3_PP: same robot upright in original run and rerun agree 0.80; upright 0.81 vs 0.77)
### EXP-P true info: 2264 robots, upright 0.81

| quantity at onset | bin edges (20/40/60/80 %) | upright, bins 1-5 (low → high) | best − worst |
|---|---|---|---|
| cmd |vx| | 0.20 / 0.40 / 0.61 / 0.80 | 0.81 0.81 0.82 0.80 0.83 | 0.03 |
| cmd |vy| | 0.20 / 0.39 / 0.59 / 0.81 | 0.85 0.89 0.86 0.79 0.68 | 0.21 |
| cmd |wz| (turning) | 0.03 / 0.06 / 0.10 / 0.16 | 0.79 0.76 0.83 0.85 0.84 | 0.09 |
| actual |vx| | 0.20 / 0.41 / 0.63 / 0.84 | 0.79 0.81 0.81 0.83 0.83 | 0.04 |
| actual |vy| | 0.04 / 0.25 / 0.50 / 0.72 | 0.84 0.86 0.87 0.78 0.71 | 0.16 |
| actual |wz| | 0.04 / 0.08 / 0.12 / 0.19 | 0.85 0.82 0.79 0.83 0.78 | 0.07 |
| speed error |v-cmd| | 0.08 / 0.13 / 0.18 / 0.25 | 0.84 0.81 0.82 0.82 0.78 | 0.06 |
| base height | 0.38 / 0.39 / 0.39 / 0.40 | 0.81 0.82 0.81 0.82 0.81 | 0.02 |
| lean toward dead side (roll, deg) | -5.13 / -0.64 / 0.72 / 5.21 | 0.89 0.81 0.81 0.79 0.76 | 0.13 |
| lean toward dead end (pitch, deg) | -6.26 / -2.04 / 1.36 / 6.01 | 0.73 0.72 0.85 0.94 0.83 | 0.22 |
| dead leg hip | -0.25 / -0.06 / 0.12 / 0.30 | 0.82 0.79 0.80 0.83 0.84 | 0.05 |
| dead leg thigh | 0.36 / 0.58 / 0.86 / 1.30 | 0.76 0.76 0.76 0.86 0.93 | 0.17 |
| dead leg calf | -1.64 / -1.38 / -1.23 / -1.11 | 0.84 0.86 0.85 0.78 0.74 | 0.12 |
| dead legs' wheel load share | 0.11 / 0.23 / 0.34 / 0.47 | 0.79 0.88 0.79 0.77 0.83 | 0.11 |

logistic (configuration fixed effects + 14 standardized quantities): held-out AUC configuration only 0.659 → with state 0.736. Largest effects (odds ratio per +1 SD): lean toward dead end (pitch, deg) 0.48; lean toward dead side (roll, deg) 0.53; cmd |vy| 0.56

(OS_SPa_sw: same robot upright in original run and rerun agree 0.87; upright 0.91 vs 0.91)
(OS_SPe_sw: same robot upright in original run and rerun agree 0.81; upright 0.64 vs 0.64)
### specialist a+e (switch at onset): 4096 robots, upright 0.78

| quantity at onset | bin edges (20/40/60/80 %) | upright, bins 1-5 (low → high) | best − worst |
|---|---|---|---|
| cmd |vx| | 0.20 / 0.41 / 0.60 / 0.80 | 0.80 0.76 0.76 0.78 0.78 | 0.04 |
| cmd |vy| | 0.20 / 0.37 / 0.59 / 0.79 | 0.87 0.85 0.77 0.76 0.65 | 0.21 |
| cmd |wz| (turning) | 0.02 / 0.05 / 0.08 / 0.13 | 0.78 0.79 0.78 0.77 0.77 | 0.02 |
| actual |vx| | 0.20 / 0.39 / 0.59 / 0.80 | 0.78 0.77 0.77 0.79 0.79 | 0.02 |
| actual |vy| | 0.11 / 0.35 / 0.56 / 0.76 | 0.84 0.87 0.78 0.74 0.65 | 0.23 |
| actual |wz| | 0.04 / 0.07 / 0.12 / 0.18 | 0.79 0.80 0.79 0.77 0.73 | 0.07 |
| speed error |v-cmd| | 0.06 / 0.08 / 0.12 / 0.16 | 0.76 0.78 0.78 0.78 0.78 | 0.02 |
| base height | 0.39 / 0.39 / 0.40 / 0.40 | 0.77 0.75 0.76 0.78 0.82 | 0.07 |
| lean toward dead side (roll, deg) | -4.57 / -1.64 / 1.17 / 4.44 | 0.80 0.80 0.81 0.79 0.68 | 0.13 |
| lean toward dead end (pitch, deg) | -6.50 / -5.11 / -4.00 / -2.61 | 0.63 0.76 0.81 0.83 0.86 | 0.23 |
| dead leg hip | -0.27 / -0.08 / 0.08 / 0.24 | 0.84 0.78 0.77 0.77 0.73 | 0.11 |
| dead leg thigh | 0.49 / 0.63 / 0.75 / 0.90 | 0.72 0.74 0.83 0.88 0.71 | 0.16 |
| dead leg calf | -1.62 / -1.49 / -1.30 / -1.12 | 0.87 0.77 0.72 0.77 0.76 | 0.15 |
| dead legs' wheel load share | 0.01 / 0.21 / 0.32 / 0.46 | 0.78 0.91 0.79 0.68 0.74 | 0.24 |

logistic (configuration fixed effects + 14 standardized quantities): held-out AUC configuration only 0.685 → with state 0.796. Largest effects (odds ratio per +1 SD): actual |vy| 0.58; lean toward dead end (pitch, deg) 1.59; base height 1.57

### posture at onset, no-fault robots of B2 (mean over robots and the 4 legs; joint angles rad)

| model | base height m | hip | thigh | calf | actual speed m/s | front / rear wheel load share |
|---|---|---|---|---|---|---|
| M4 s1 | 0.382 | 0.25 (abs) | 0.71 | -1.30 | 0.72 | 0.50 / 0.50 |
| M3 | 0.394 | 0.26 (abs) | 0.98 | -1.49 | 0.72 | 0.56 / 0.44 |
| K2 (robot_lab) | 0.389 | 0.09 (abs) | 0.80 | -1.56 | 0.76 | 0.49 / 0.51 |
| EXP-P true info | 0.387 | 0.28 (abs) | 0.83 | -1.40 | 0.70 | 0.50 / 0.50 |
