## A. system x fault class (B2 160 configurations + 4 whole legs, fault at 5 s, 4096 robots; upright)

| system | 1 dead | 2 dead (leg joints) | 2 wheels | 3 dead | 4 dead | whole leg | tracking (no fault) |
|---|---|---|---|---|---|---|---|
| M4 s1 deployed (old best) | 0.96 | 0.66 | 1.00 | 0.42 | 0.13 | 0.28 | 0.88 |
| P2 no-info PPO + kdead | 0.89 | 0.65 | 1.00 | 0.45 | 0.19 | 0.62 | 0.87 |
| P3 GRAM + kdead (deployed) | 0.99 | 0.79 | 1.00 | 0.58 | 0.27 | 0.71 | 0.83 |
| P3 GRAM + kdead, latent zero | 0.96 | 0.70 | 1.00 | 0.49 | 0.21 | 0.52 | 0.77 |
| P3 GRAM + kdead, teacher (true context) | 0.98 | 0.85 | 0.99 | 0.69 | 0.32 | 0.81 | 0.82 |
| EXP-P + DAgger round-3 classifier | 0.95 | 0.74 | 0.96 | 0.54 | 0.31 | 0.74 | 0.86 |
| P5 h1: fallback P2 for 0.3 s after detection | 0.91 | 0.68 | 0.97 | 0.50 | 0.28 | 0.66 | 0.85 |
| P5 h1: fallback 1.0 s | 0.90 | 0.64 | 0.97 | 0.46 | 0.24 | 0.65 | 0.85 |
| P5 h2: P2 while unsure | 0.92 | 0.65 | 0.99 | 0.46 | 0.18 | 0.70 | 0.85 |
| P5 h3: P2 after detection (detection only) | 0.90 | 0.63 | 0.99 | 0.45 | 0.20 | 0.62 | 0.85 |
| EXP-P true info, 10000 it | 0.98 | 0.87 | 0.99 | 0.67 | 0.48 | 0.81 | 0.85 |
| EXP-P true info, resumed 15000 it | 0.98 | 0.87 | 0.98 | 0.70 | 0.53 | 0.78 | 0.88 |
| EXP-P true info, resumed 20000 it | 0.99 | 0.88 | 0.99 | 0.71 | 0.51 | 0.80 | 0.88 |
| EXP-P true info, 2x wider, 5000 it | 0.97 | 0.80 | 1.00 | 0.63 | 0.47 | 0.78 | 0.87 |
| EXP-P true info, 2x wider, 10000 it | 0.97 | 0.83 | 0.99 | 0.70 | 0.47 | 0.76 | 0.91 |
| EXP-P true info, 2x wider, 15000 it | not available |
| P4 EXP-P hard-case distribution, true info | not available |

## B. specialist configurations a-g (S3 groups; fault at 5 s unless stated): upright

| system | a FL thigh+knee | b FL knee+wheel | c diag knees FL+RR | d thighs FL+FR | e whole leg FL | f FL thigh+knee + RR knee | g 4 dead | tracking (no fault) |
|---|---|---|---|---|---|---|---|---|
| specialist, switch at onset | 0.91 | 0.98 | 0.99 | 0.92 | 0.64 | 0.88 | 0.90 | – |
| specialist, fault from t=0 | 1.00 | 1.00 | 0.99 | 0.91 | 0.99 | 0.99 | 0.96 | – |
| EXP-P true info 10000 it | 0.71 | 0.82 | 0.88 | 0.85 | 0.70 | 0.57 | 0.76 | 0.86 |
| EXP-P true info, fault from t=0 | 0.86 | 0.97 | 0.93 | 0.89 | 0.97 | 0.75 | 0.88 | 0.86 |
| EXP-P resumed 20000 it | 0.86 | 0.90 | 0.86 | 0.90 | 0.72 | 0.65 | 0.76 | 0.88 |
| EXP-P 2x wider 10000 it | 0.76 | 0.86 | 0.91 | 0.88 | 0.65 | 0.68 | 0.69 | 0.90 |
| EXP-P 2x wider 15000 it | not available |
| mini-generalist 5000 it | 0.94 | 0.95 | 0.99 | 0.92 | 0.92 | 0.95 | 0.00 | 0.79 |
| mini-generalist 5000 it, fault from t=0 | 0.99 | 0.98 | 0.99 | 0.92 | 0.98 | 0.99 | 0.00 | 0.78 |
| mini-generalist 10000 it | 0.99 | 0.99 | 1.00 | 0.91 | 0.97 | 0.99 | 0.00 | 0.86 |
| mini-generalist 10000 it, fault from t=0 | 0.99 | 0.98 | 1.00 | 0.90 | 0.99 | 1.00 | 0.00 | 0.85 |

mini-generalist 10000 it, survival / upright / tracking per configuration: a 1.00/0.99/0.81; b 1.00/0.99/0.81; c 1.00/1.00/0.85; d 0.91/0.91/0.70; e 0.97/0.97/0.57; f 0.99/0.99/0.79; g 0.00/0.00/0.01

mini-generalist 10000 it, fault from t=0, survival / upright / tracking per configuration: a 1.00/0.99/1.06; b 0.98/0.98/1.07; c 1.00/1.00/1.10; d 0.90/0.90/0.90; e 0.99/0.99/0.70; f 1.00/1.00/1.03; g 0.00/0.00/0.01
mini-generalist 10000 it on configurations it never trained on (fault at 5 s): whole legs FR/RL/RR 0.01 / 0.00 / 0.00; thigh+knee FR/RL/RR 0.01 / 0.00 / 0.04

## C. rule verdicts

- resumed to 20000 it: worst gap to the specialists on a-d 0.13 (budget/size explains it needs <= 0.05) and B2 3 dead 0.71 (needs >= 0.8); gain over EXP-P 10000 it: 2 dead +0.01, 3 dead +0.04 (flat = both < 0.03)
- 2x wider at 10000 it: worst gap to the specialists on a-d 0.15 (budget/size explains it needs <= 0.05) and B2 3 dead 0.70 (needs >= 0.8); gain over EXP-P 10000 it: 2 dead -0.04, 3 dead +0.03 (flat = both < 0.03)
- 2x wider at 15000 it: not available
- P1 mini-generalist 10000 it (fault at 5 s) vs specialist switch: gaps a -0.08, b -0.01, c -0.01, d +0.01, e -0.33, f -0.11, g +0.90 -> within 0.05 on 6/7, >= 0.1 below on 1/7
- P1 mini-generalist 10000 it, fault from t=0 vs specialist t=0: gaps a +0.01, b +0.02, c -0.00, d +0.02, e -0.00, f -0.01, g +0.96 -> within 0.05 on 6/7, >= 0.1 below on 1/7
- P1 mini-generalist 5000 it (fault at 5 s) vs specialist switch: gaps a -0.03, b +0.03, c -0.00, d -0.00, e -0.28, f -0.07, g +0.90 -> within 0.05 on 6/7, >= 0.1 below on 1/7
- P1 mini-generalist 5000 it, fault from t=0 vs specialist t=0: gaps a +0.01, b +0.01, c +0.01, d -0.01, e +0.00, f +0.00, g +0.96 -> within 0.05 on 6/7, >= 0.1 below on 1/7
- P2 no-info minus EXP-P+classifier: 1 dead -0.06, 2 dead (leg joints) -0.10, 2 wheels +0.04, 3 dead -0.10, 4 dead -0.12, whole leg -0.12, tracking (no fault) +0.02
- P5 best hybrid on 2 dead (leg joints): P5 h1: fallback P2 for 0.3 s after detection 0.68 vs P2 0.65, EXP-P+classifier 0.74 -> margin over the better parent -0.06 (gate has room needs >= +0.05)
  - P5 h1: fallback P2 for 0.3 s after detection: share of post-onset steps on P2: no fault 0.00, 2 dead 0.19
  - P5 h1: fallback 1.0 s: share of post-onset steps on P2: no fault 0.01, 2 dead 0.30
  - P5 h2: P2 while unsure: share of post-onset steps on P2: no fault 0.05, 2 dead 0.55
  - P5 h3: P2 after detection (detection only): share of post-onset steps on P2: no fault 0.12, 2 dead 0.96
