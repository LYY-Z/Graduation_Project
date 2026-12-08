"""12-08 §7.7 (coordinator 23:50): for a mid key, the 8 trained (A) combinations with the lowest and the 8 with the highest upright
at 5 s (MIDA_<key>), from the existing MIDA_ / MIDAt0_ files (no new runs):
 (1) fall time (first termination step, full_tfall) after the fault (5 s file, onset step 250) / after reset (t=0 file):
     share of the fallen within 0-0.5 / 0.5-2 / 2-5 / >5 s; pre-fall base height (full_fail_h) and tilt (angle between body z
     and vertical from the pre-fall projected gravity full_fail_pg), means over the fallen robots.
 (2) training-side step share: episodes draw an entry of the 640-entry list uniformly (each combination 7/640, empty 192/640);
     an episode ends on base contact (illegal_contact) or at 20 s (1000 steps); no termination reward term in env.yaml.
     L0 = mean episode length (steps) of the combination in the t=0 file = mean of min(tfall, 1000) (tfall = -1 -> 1000).
     Lmix = expected training episode length with the training onset rule (50 % onset 0 -> L0; 50 % onset u ~ U{1..750}:
     length = min(1000, u + d) with d = steps from fault to fall in the 5 s file, resampled from its robots; never fell -> 1000).
     Step share relative to a combination that always survives 20 s = L / 1000. Share of all training steps = 7*L / S,
     S = sum over the 640 entries (empty entries 1000 steps, other A combinations their own L).
Usage: ca_mid_fall.py results/ca KEY"""
import os, sys
import numpy as np
RD, key = sys.argv[1], sys.argv[2]
P = open(os.path.join(RD, "mid64_pick.txt")).read().splitlines()
A = next(l.split("=", 1)[1] for l in P if l.startswith("A_LIST=")).split(";")
NM = {l.split("|")[1]: l.split("|")[2] for l in P if l[:2] == "A|"}
d5, d0 = np.load(os.path.join(RD, f"MIDA_{key}.npz")), np.load(os.path.join(RD, f"MIDAt0_{key}.npz"))
m = "full"; rng = np.random.default_rng(0)
up5 = d5[m + "_surv"] * d5[m + "_up998"]; g5, g0 = d5["fgrp"], d0["fgrp"]
u5 = np.array([up5[g5 == k].mean() for k in range(64)])


def fall(d, g, k, on):
    tf = d[m + "_tfall"][g == k]; f = tf >= 0; t = (tf[f] - on) * 0.02
    h = [((t >= a) & (t < b)).mean() if f.sum() else np.nan for a, b in ((0, .5), (.5, 2), (2, 5), (5, 99))]
    pg = d[m + "_fail_pg"][g == k][f]; hh = d[m + "_fail_h"][g == k][f]
    tilt = np.degrees(np.arccos(np.clip(-pg[:, 2] / np.maximum(np.linalg.norm(pg, axis=1), 1e-9), -1, 1))) if f.sum() else np.array([np.nan])
    return f.sum(), f.size, h, (hh.mean() if f.sum() else np.nan), np.nanmean(tilt)


def lens(k):
    tf0 = d0[m + "_tfall"][g0 == k]; L0 = np.where(tf0 >= 0, np.minimum(tf0, 1000), 1000).mean()
    tf5 = d5[m + "_tfall"][g5 == k]; dd = np.where(tf5 >= 250, tf5 - 250, 10 ** 6)   # fell before onset (rare): treat as no fall
    u = rng.integers(1, 751, 20000); ds = rng.choice(dd, 20000)
    Lmid = np.minimum(1000, u + ds).mean(); Fmid = np.minimum(1000 - u, ds).mean()   # Fmid: steps with the fault active
    return L0, 0.5 * L0 + 0.5 * Lmid, 0.5 * L0 + 0.5 * Fmid


L = np.array([lens(k) for k in range(64)])   # (64, 2)
S = 192 * 1000 + 7 * L[:, :2].sum(0)         # total expected steps per 640 episodes, for L0 and Lmix
low, high = np.argsort(u5)[:8], np.argsort(u5)[::-1][:8]
print(f"### {key}: fall times and step shares (A, 8 lowest and 8 highest upright at 5 s)\n")
print("| group | combination | upright 5 s | fell 5 s (n) | after fault 0-0.5 / 0.5-2 / 2-5 / >5 s | pre-fall height / tilt | fell t=0 (n) | after reset 0-0.5 / 0.5-2 / 2-5 / >5 s | pre-fall height / tilt | L0 steps (/1000) | Lmix steps (/1000) | share of all steps L0 / Lmix | faulted steps per episode (training onset rule) |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for lab, ids in (("low", low), ("high", high)):
    for k in ids:
        n5, N5, h5, hh5, t5 = fall(d5, g5, k, 250); n0, N0, h0, hh0, t0 = fall(d0, g0, k, 0)
        fmt = lambda h: " / ".join("–" if np.isnan(x) else f"{x:.2f}" for x in h)
        print(f"| {lab} | {A[k]} ({NM.get(A[k], '')}) | {u5[k]:.2f} | {n5}/{N5} | {fmt(h5)} | {hh5:.2f} m / {t5:.0f}° | {n0}/{N0} | {fmt(h0)} | {hh0:.2f} m / {t0:.0f}° "
              f"| {L[k, 0]:.0f} ({L[k, 0] / 1000:.2f}) | {L[k, 1]:.0f} ({L[k, 1] / 1000:.2f}) | {100 * 7 * L[k, 0] / S[0]:.2f} % / {100 * 7 * L[k, 1] / S[1]:.2f} % | {L[k, 2]:.0f} |")
print(f"\nEpisode share of each combination: 7/640 = {100 * 7 / 640:.2f} %. A combination that always survives 20 s: "
      f"{100 * 7 * 1000 / S[0]:.2f} % / {100 * 7 * 1000 / S[1]:.2f} % of all steps. No-fault entries: {100 * 192000 / S[0]:.1f} % / {100 * 192000 / S[1]:.1f} %.")
print(f"Mean over the 8 low: L0 {L[low, 0].mean():.0f}, Lmix {L[low, 1].mean():.0f}; 8 high: L0 {L[high, 0].mean():.0f}, Lmix {L[high, 1].mean():.0f}; all 64: L0 {L[:, 0].mean():.0f}, Lmix {L[:, 1].mean():.0f}. "
      f"Faulted steps per episode: 8 low {L[low, 2].mean():.0f}, 8 high {L[high, 2].mean():.0f}, all 64 {L[:, 2].mean():.0f}.")
print("Note: L uses the evaluated policy at this checkpoint; during training the policy (and so L) changed over time.")
