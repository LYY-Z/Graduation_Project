# -*- coding: utf-8 -*-
"""12-11 §7.47 item 3 (C1c): pure helpers for the Parkour two-stage schedule with a convergence-based end of distillation.
Installed as source/algs/gram/c1c_sched.py; used by gram_on_policy_runner.py only when GRAM_DISTILL_CONV > 0 or
GRAM_DISTILL_RL_ITS > 0 (default off). Unit test: scripts/cmap/ut_c1c.py."""


def conv_decide(dl, kk, nmin, cap, conv, win=100):
    """dl = per-iteration distillation loss on specialist-guided samples (one value per finished distillation iteration),
    kk = number of distillation iterations finished. Checked only when kk >= nmin and kk % win == 0 (and 2 windows exist):
    drop = (mean(previous win) - mean(last win)) / mean(previous win); end if drop < conv, or if kk >= cap.
    Returns None (no check at this kk) or dict(end, cur, prev, drop)."""
    if kk >= cap:
        cur = sum(dl[-win:]) / max(len(dl[-win:]), 1)
        prev = sum(dl[-2 * win:-win]) / max(len(dl[-2 * win:-win]), 1) if len(dl) >= 2 * win else float("nan")
        drop = (prev - cur) / prev if prev == prev and prev != 0 else float("nan")
        return dict(end=True, cur=cur, prev=prev, drop=drop, why="cap")
    if kk < nmin or kk % win != 0 or len(dl) < 2 * win:
        return None
    cur = sum(dl[-win:]) / win
    prev = sum(dl[-2 * win:-win]) / win
    drop = (prev - cur) / prev if prev != 0 else 0.0
    return dict(end=drop < conv, cur=cur, prev=prev, drop=drop, why="converged" if drop < conv else "continue")


def c1c_marks(n, w, rl):
    """k (iteration index counted from the run start) -> mark name. n distillation its, w critic warm-up its, rl RL its."""
    rs = n + w
    return {n - 1: "distill_end", rs + rl // 2 - 1: "rl_half", rs + rl - 1: "end"}
