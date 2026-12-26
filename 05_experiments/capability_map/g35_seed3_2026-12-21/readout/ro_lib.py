"""ro_lib.py -- paths, seal gate, model-key manifest, per-class readings and the pre-registered decision rules. 【运行前需自行设置：把占位符 /path/to/ws 换成自己的值】
Rules: thesis_closing_experiments_2026-12-21.CN.md v3.1 (frozen). The ONLY np.load of an evaluation file is in Gate.load()."""
import os, re, sys, glob, hashlib, datetime
import numpy as np

ROOT = os.environ.get("RO_ROOT", "/path/to/ws/gram_innov")
CA = os.environ.get("RO_CA", f"{ROOT}/results/ca")            # main G1W evaluations
G35 = os.environ.get("RO_G35", f"{ROOT}/tmp/g35")
EQ = f"{G35}/evalq/out"                                        # backlog evaluations (B3/B4/B5/B7): sealed for every key
MARK = f"{G35}/RULES_FROZEN.txt"                               # written by the main thread only

BL = ["main0", "main1", "main2", "main3", "main4", "k10", "w20", "fb0", "fa0"]
K13 = ["fa0", "fb0", "k10", "main0", "main1", "main2", "w20"]  # B4 blocks (k0..k3)
KS = ("none", "k1", "k2", "k3", "k4")
NETS = ("LSC", "MSYM", "PHC")
NAME = {"LSC": "四腿共用", "MSYM": "普通加对称", "PHC": "普通网络", "A1": "公平对照A1", "FIX": "共用-不对齐(T4)",
        "NOBIT": "共用-去前后标志(T5a)", "KP": "共用-k4抽样提高(T5b)", "PANC": "PANC(5000及以前)", "PANCL": "PANCL", "PLRK": "PLRK", "AUG": "AUG", "MML": "MML"}
RPS = (5000, 10000, 14500, 19000, 23499)

# ---------------------------------------------------------------- old (already seen) keys: seeds 1, 2 and the seed-1 literature arms (plan 4.R "已看过的数据")
OLD_KEYS = set()
for pre, rps in (("R18LSC", (1000, 2500, 5000, 10000, 13000, 14499)), ("R18LSCS2", (5000, 10000, 14500, 19000, 23499)),
                 ("R18MSYM", (5000, 7500, 10000)), ("R18MSYML", (5000, 10000, 14500, 19000, 23499)), ("R18MSYMS2", (5000, 7500, 10000, 14499)),
                 ("R18PHC", (5000, 9999)), ("R18PHCL", (5000, 10000, 14500, 19000, 23499)), ("R18PHCS2", (5000, 9999)),
                 ("R18PANC", (2500, 4999)), ("R18PANCL", (5000, 10000, 14500, 19000, 23499)), ("R18PLRK", (5000, 9999)),
                 ("R18AUG", (4999,)), ("R18MML", (4999,))):
    OLD_KEYS |= {f"{pre}{r}" for r in rps}


class Sealed(Exception):
    pass


def marker():
    return os.path.exists(MARK)


def verdicts(g35=None):
    """{run name: 'VALID' | 'INVALID'} from VALIDITY_LOG.txt (contains only the no-fault class, plan 3.2)."""
    out = {}
    p = f"{g35 or G35}/VALIDITY_LOG.txt"
    if os.path.exists(p):
        for l in open(p, encoding="utf-8", errors="replace"):
            m = re.match(r"\S+ VERDICT (\S+) .*=> (VALID|INVALID)", l)
            if m and m.group(1) not in out:
                out[m.group(1)] = m.group(2)
    return out


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


class Gate:
    """Hard seal gate.  Without tmp/g35/RULES_FROZEN.txt only  results/ca/G1W_<old key>_<block>.npz  may be opened.
    With the marker, a new (seed >= 3 / A1 / ablation) run additionally needs a validity verdict (3.2b condition 1)."""

    def __init__(self):
        self.opened = []

    def check(self, path, key, run):
        ap = os.path.realpath(path)
        main_old = key in OLD_KEYS and os.path.dirname(ap) == os.path.realpath(CA) and re.fullmatch(rf"G1W_{key}_(main[0-4]|k10|w20|fb0|fa0)\.npz", os.path.basename(ap))
        if main_old:
            return
        if not marker():
            raise Sealed(f"SEALED: {os.path.basename(path)} is not a seed-1/2 main reading and tmp/g35/RULES_FROZEN.txt does not exist")
        if key not in OLD_KEYS:
            if run is None or run not in verdicts():
                raise Sealed(f"SEALED: run {run} (key {key}) has no validity verdict in VALIDITY_LOG.txt yet (plan 3.2b)")

    def load(self, path, key, run):
        self.check(path, key, run)
        self.opened.append(path)
        return np.load(path)


GATE = Gate()


# ---------------------------------------------------------------- manifest
def key_of(arm, seed, rp):
    """eval key of (arm, seed, nominal read point); None = this run has no such read point."""
    if arm == "LSC":
        if seed == 1:
            return {5000: "R18LSC5000", 10000: "R18LSC10000", 14500: "R18LSC14499"}.get(rp)
        return f"R18LSCS{seed}{rp}"
    if arm == "MSYM":
        if seed == 1:
            return f"R18MSYM{rp}" if rp in (5000, 10000) else f"R18MSYML{rp}"
        if seed == 2:
            return {5000: "R18MSYMS25000", 10000: "R18MSYMS210000", 14500: "R18MSYMS214499"}.get(rp)
        return f"R18MSYMS{seed}{rp}"
    if arm == "PHC":
        if seed == 1:
            return {5000: "R18PHC5000", 10000: "R18PHC9999"}.get(rp, f"R18PHCL{rp}")
        if seed == 2:
            return {5000: "R18PHCS25000", 10000: "R18PHCS29999"}.get(rp)
        return f"R18PHCS{seed}{rp}"
    r = 9999 if rp == 10000 else rp
    return {"A1": "R18A1S", "FIX": "R18LSCFXS", "NOBIT": "R18LSCNBS", "KP": "R18LSCKPS"}[arm] + f"{seed}{r}"


def run_of(arm, seed, rp=10000):
    if arm in ("LSC", "MSYM", "PHC"):
        if seed == 1 and arm in ("MSYM", "PHC") and rp >= 14500:
            return f"go2w_r18{arm.lower()}23_s1"
        return f"go2w_r18{arm.lower()}_s{seed}"
    return f"go2w_r18{dict(A1='a1', FIX='lscfix', NOBIT='lscnobit', KP='lsckp')[arm]}_s{seed}"


# planned seeds per read point (plan 4.2 table; 2.2) and the replacement seed of each arm (3.2b)
PLAN = {("LSC", 5000): [1, 2, 3, 4], ("LSC", 10000): [1, 2, 3, 4], ("LSC", 14500): [1, 2, 3, 4], ("LSC", 19000): [2, 3, 4], ("LSC", 23499): [2, 3, 4],
        ("MSYM", 5000): [1, 2, 3, 4], ("MSYM", 10000): [1, 2, 3, 4], ("MSYM", 14500): [1, 2, 3, 4], ("MSYM", 19000): [1, 3, 4], ("MSYM", 23499): [1, 3, 4],
        ("PHC", 5000): [1, 2, 3, 4], ("PHC", 10000): [1, 2, 3, 4], ("PHC", 14500): [1, 3, 4], ("PHC", 19000): [1, 3, 4], ("PHC", 23499): [1, 3, 4],
        ("A1", 5000): [1, 2, 3], ("A1", 10000): [1, 2, 3], ("FIX", 5000): [1, 2, 3], ("FIX", 10000): [1, 2, 3],
        ("NOBIT", 5000): [1, 2], ("NOBIT", 10000): [1, 2], ("KP", 5000): [1], ("KP", 10000): [1]}
REPL = {"LSC": 5, "MSYM": 5, "PHC": 5, "A1": 4, "FIX": 4, "NOBIT": 3, "KP": 2}
AUTO_REPL = {"LSC", "MSYM", "PHC", "A1"}


def queued_runs():
    p = f"{G35}/queue.txt"
    return {l.split("|")[0] for l in open(p, encoding="utf-8") if l.startswith("go2w_")} if os.path.exists(p) else set()


def cut_runs():
    """runs dropped by the schedule rule of plan 2.3, listed by hand (one run name per line) in readout/CUT_RUNS.txt"""
    p = f"{G35}/readout/CUT_RUNS.txt"
    return {l.strip() for l in open(p, encoding="utf-8") if l.strip() and not l.startswith("#")} if os.path.exists(p) else set()


def build_manifest():
    """rows: dict(arm, seed, rp, key, run, status).  status:  ok | pending_validity | invalid | cut | replacement_not_queued
    invalid rows are kept (appendix) but never enter a comparison; a replacement row is added for them."""
    V, Q, CUT = verdicts(), queued_runs(), cut_runs()
    rows = []
    for (arm, rp), seeds in PLAN.items():
        for s in seeds:
            todo = [(s, False)]
            while todo:
                seed, is_repl = todo.pop(0)
                key, run = key_of(arm, seed, rp), run_of(arm, seed, rp)
                base = run_of(arm, seed)
                old = key in OLD_KEYS
                if old:
                    st = "ok"
                elif run in CUT:
                    st = "cut"
                elif V.get(base) == "INVALID":
                    st = "invalid"
                elif V.get(base) == "VALID":
                    st = "ok"
                elif is_repl and base not in Q and arm not in AUTO_REPL:
                    st = "replacement_not_queued"
                else:
                    st = "pending_validity"
                rows.append(dict(arm=arm, seed=seed, rp=rp, key=key, run=base, status=st, replaces=s if is_repl else ""))
                if st == "invalid" and not is_repl:
                    todo.append((REPL[arm], True))
    for arm, rp, key in [("PANC", 5000, "R18PANC4999"), ("PANCL", 5000, "R18PANCL5000"), ("PANCL", 10000, "R18PANCL10000"), ("PANCL", 14500, "R18PANCL14500"),
                         ("PANCL", 19000, "R18PANCL19000"), ("PANCL", 23499, "R18PANCL23499"), ("PLRK", 5000, "R18PLRK5000"), ("PLRK", 10000, "R18PLRK9999"),
                         ("AUG", 5000, "R18AUG4999"), ("MML", 5000, "R18MML4999")]:
        rows.append(dict(arm=arm, seed=1, rp=rp, key=key, run="literature", status="ok", replaces=""))
    return rows


MCOLS = ["arm", "seed", "rp", "key", "run", "status", "replaces"]


def write_manifest(rows, path):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\t".join(MCOLS) + "\n")
        for r in rows:
            f.write("\t".join(str(r[c]) for c in MCOLS) + "\n")


def read_manifest(path):
    L = [l.rstrip("\n").split("\t") for l in open(path, encoding="utf-8") if l.strip() and not l.startswith("#")]
    rows = []
    for l in L[1:]:
        r = dict(zip(L[0], l + [""] * len(L[0])))
        r["seed"] = int(r["seed"]); r["rp"] = int(r["rp"])
        rows.append(r)
    return rows


# ---------------------------------------------------------------- readings
MLEG = (1, 0, 3, 2)


def mirror_cls(c):
    """class = tuple of dead motor ids (a = 4*type + leg)"""
    return tuple(sorted(4 * (a // 4) + MLEG[a % 4] for a in c))


def collides(c):
    """mirror-leg wrong-flag injection hits an already flagged motor (S-B4-4): smallest flagged id's mirror is also dead"""
    return bool(c) and mirror_cls((c[0],))[0] in c


def kname(c):
    return "none" if not c else f"k{len(c)}"


def files_ready(base):
    """base = path without extension; a finished evaluation has .json and .npz and is not locked"""
    return (os.path.exists(base + ".json") and os.path.exists(base + ".npz") and os.path.getsize(base + ".npz") > 10000
            and not os.path.isdir(os.path.join(os.path.dirname(base), ".lock", os.path.basename(base))))


METRICS = ["S", "D0.3", "D0.5", "D0.7", "Dex0.1", "Dex0.3", "D_w1", "D_w2"]


def robot_metrics(z, p):
    """per-robot success arrays for mode prefix p.  D0.5 = g29_read.rob (the thesis main reading)."""
    S = (z[p + "_surv"] > 0.5) & (z[p + "_up998"] > 0.5)
    if p + "_tb_tevalfall" in z.files:
        S = S & (z[p + "_tb_tevalfall"] < 0)
    out, extra = {"S": S}, {}
    for w in (0, 1, 2):
        if f"{p}_p0_w{w}_along" not in z.files:
            continue
        ab = z[f"p0_w{w}_ab"]; Lw = float(ab[1] - ab[0])
        al, cm = z[f"{p}_p0_w{w}_along"] / Lw, z[f"{p}_p0_w{w}_cmd"] / Lw
        if w == 0:
            for t in (0.3, 0.5, 0.7):
                out[f"D{t}"] = S & ((cm < 0.2) | (al >= t * cm))
            for ex in (0.1, 0.3):
                out[f"Dex{ex}"] = S & ((cm < ex) | (al >= 0.5 * cm))
            extra["ratio"] = np.where(S & (cm >= 0.2), al / np.where(cm > 0, cm, 1.0), np.nan)
        else:
            out[f"D_w{w}"] = S & ((cm < 0.2) | (al >= 0.5 * cm))
    return out, extra


class Reading:
    """one model read point under one condition: per-class values {metric: {class tuple: mean}}"""

    def __init__(self):
        self.cls, self.n, self.ratio = {m: {} for m in METRICS}, {}, {}
        self.cmd = []     # (k, |cmd|, direction, S, D0.5) per robot
        self.cells = {}   # CGRID: (vx, vy, kname) -> [sumS, sumD, n]
        self.delay = []   # detector delay samples (s)
        self._acc = {m: {} for m in METRICS}

    def add(self, z, p, want_cmd=False):
        fm = np.asarray(z["fmask"]).astype(bool)
        ok, ex = robot_metrics(z, p)
        u, inv = np.unique(fm, axis=0, return_inverse=True)
        inv = inv.reshape(-1)
        cl = [tuple(int(a) for a in np.nonzero(r)[0]) for r in u]
        cnt = np.bincount(inv, minlength=len(cl))
        for m, v in ok.items():
            s = np.bincount(inv, weights=v.astype(float), minlength=len(cl))
            for i, c in enumerate(cl):
                a = self._acc[m].setdefault(c, [0.0, 0])
                a[0] += s[i]; a[1] += int(cnt[i])
        if "ratio" in ex:
            r = ex["ratio"]
            for i, c in enumerate(cl):
                v = r[inv == i]
                self.ratio.setdefault(kname(c), []).append(v[~np.isnan(v)])
        k = fm.sum(1)
        co = z[p + "_cmd_orig"] if want_cmd and p + "_cmd_orig" in z.files else None
        if co is not None:
            sp = np.linalg.norm(co[:, :2], axis=1)
            d = np.where(sp < 0.2, "|v|<0.2(只看存活)", np.where(np.abs(co[:, 0]) >= np.abs(co[:, 1]), np.where(co[:, 0] >= 0, "前进", "后退"), "侧向"))
            self.cmd.append((k, sp, d, ok["S"], ok["D0.5"]))
        if "grid_cmd" in z.files and p == "dep":
            g = np.round(z["grid_cmd"], 3)
            for vx, vy in np.unique(g, axis=0):
                m_ = (g[:, 0] == vx) & (g[:, 1] == vy)
                for kk in range(5):
                    s_ = m_ & (k == kk)
                    if s_.any():
                        a = self.cells.setdefault((float(vx), float(vy), "none" if kk == 0 else f"k{kk}"), [0.0, 0.0, 0])
                        a[0] += float(ok["S"][s_].sum()); a[1] += float(ok["D0.5"][s_].sum()); a[2] += int(s_.sum())
        if p + "_cs_tclose" in z.files:                    # CUSUM closed loop: step of the latched flag (det_rule.Cusum.summary)
            t = z[p + "_cs_tclose"].astype(np.int64)
            sel = fm & (t >= 250)
            self.delay.append((t[sel] + 1 - 250) * 0.02)

    def done(self):
        for m in METRICS:
            self.cls[m] = {c: a[0] / a[1] for c, a in self._acc[m].items()}
        self.n = {c: a[1] for c, a in self._acc["S"].items()}
        return self

    def kvals(self, m="D0.5", keep=None):
        """{kname: mean over classes of that k} (class-equal weighting, the thesis convention)"""
        g = {}
        for c, v in self.cls[m].items():
            if keep is None or keep(c):
                g.setdefault(kname(c), []).append(v)
        return {k: float(np.mean(v)) for k, v in g.items()}


def mirrored_average(a, b):
    """two-sided value per class: (a[c] + b[mirror c]) / 2 -- B3 (b = mirrored-side evaluation of the dev classes)"""
    r = Reading()
    for m in METRICS:
        r.cls[m] = {c: 0.5 * (v + b.cls[m][mirror_cls(c)]) for c, v in a.cls[m].items() if mirror_cls(c) in b.cls[m]}
    missing = [c for c in a.cls["S"] if mirror_cls(c) not in b.cls["S"]]
    if missing:
        raise ValueError(f"mirrored side lacks {len(missing)} classes")
    return r


def merge_sides(r):
    """B7: classes evaluated on both sides (class and its mirror) -> one value per mirror pair (mean of the two)"""
    o = Reading()
    for m in METRICS:
        g = {}
        for c, v in r.cls[m].items():
            g.setdefault(min(c, mirror_cls(c)), []).append(v)
        o.cls[m] = {c: float(np.mean(v)) for c, v in g.items()}
    return o


# ---------------------------------------------------------------- decision rules (plan 4.0 - 4.4, 4.6)
R9 = lambda x: round(float(x), 9)   # floating noise at exactly the threshold (same convention as g29_read.late)
HI, NS, LO, UN = "更高", "读不出差别", "较低", "未定"


def pooled_s(*arms):
    """4.0-5: pooled SD by degrees of freedom; arms = lists of per-seed values of one class-k"""
    num = sum((len(a) - 1) * np.var(a, ddof=1) for a in arms if len(a) > 1)
    den = sum(len(a) - 1 for a in arms if len(a) > 1)
    return float(np.sqrt(num / den)) if den else float("nan")


def h_main(lsc, msym, phc):
    s = pooled_s(lsc, msym, phc)
    return max(0.05, 2 * s) if s == s else 0.05


def h_pair(a, b, hm):
    s = pooled_s(a, b)
    return max(0.05, 2 * s if s == s else 0.0, hm)


def cross(a, b):
    return [float(x - y) for x in a for y in b]


def category(b, h, pairs):
    """4.0-9.  b, h, pairs: {k: ...} over the judging classes (k2, k3; H6: k3 only).
    较低: any class b < -h.  更高: every class b > h and every cross pair > 0.  读不出差别: every |b| <= h.  else 未定."""
    ks = list(b)
    if any(R9(b[k]) < -R9(h[k]) for k in ks):
        return LO
    if all(R9(b[k]) > R9(h[k]) and all(R9(p) > 0 for p in pairs[k]) for k in ks):
        return HI
    if all(R9(abs(b[k])) <= R9(h[k]) for k in ks):
        return NS
    return UN


def why_undetermined(b, h, pairs):
    w = []
    for k in b:
        if R9(b[k]) > R9(h[k]):
            n = sum(R9(p) <= 0 for p in pairs[k])
            if n:
                w.append(f"{k} 均值差过界但有 {n} 个交叉配对 <= 0")
        else:
            w.append(f"{k} 均值差未过界")
    return "；".join(w)


T3CELL = {(HI, HI): "S3", (HI, NS): "S1", (HI, LO): "S1", (HI, UN): "S1",
          (NS, HI): "S2", (NS, NS): "S5", (NS, LO): "S4", (NS, UN): "S4",
          (LO, HI): "S4", (LO, NS): "S4", (LO, LO): "S4", (LO, UN): "S4",
          (UN, HI): "S4", (UN, NS): "S4", (UN, LO): "S4", (UN, UN): "S4"}


def t5a_rule(delta, seed_delta, h):
    """4.4 T5a + main-thread rulings 1, 2 (freeze record 12-22).  delta[rp][k] = arm mean - mean of the valid LSC seeds;
    seed_delta[rp][k] = list of (seed value - LSC mean); h[rp][k].
    读不出差别: |delta| <= h for k2, k3 at both read points.  有差: |delta| > h for k2 and k3 at 10000; 5000 only needs the same sign
    (no bound); every per-seed delta has that sign too.  else 未定."""
    rps, ks = (5000, 10000), ("k2", "k3")
    if all(R9(abs(delta[r][k])) <= R9(h[r][k]) for r in rps for k in ks):
        return NS
    vals = [delta[r][k] for r in rps for k in ks] + [x for r in rps for k in ks for x in seed_delta[r][k]]
    same = all(R9(v) > 0 for v in vals) or all(R9(v) < 0 for v in vals)
    return "有差" if same and all(R9(abs(delta[10000][k])) > R9(h[10000][k]) for k in ks) else UN


def b4_keep(cond):
    """class filter of a B4 condition AND of its d=0 baseline (ruling 6): mirror mis-placement drops the colliding classes from both"""
    return (lambda c: not collides(c)) if cond == "mirror" else None


def t5b_rule(kp4, lsc4):
    d = kp4 - float(np.mean(lsc4))
    if R9(d) >= 0.10 and R9(kp4) > R9(max(lsc4)):
        return "S_UP"
    if R9(d) <= 0.03:
        return "S_NONE"
    return "S_ASIS"


def b1_confirm(lsc34, msym34):
    """4.6 confirmation on the new seeds: all cross-pair |LSC - MSYM| survival differences <= 0.05 (k2 and k3)"""
    return all(R9(abs(p)) <= 0.05 for k in ("k2", "k3") for p in cross(lsc34[k], msym34[k]))


# ---------------------------------------------------------------- descriptive statistics (B9)
def _betacf(a, b, x):
    qab, qap, qam = a + b, a + 1, a - 1
    c, d = 1.0, 1.0 - qab * x / qap
    d = 1.0 / (d if abs(d) > 1e-30 else 1e-30); h = d
    for m in range(1, 300):
        for aa in (m * (b - m) * x / ((qam + 2 * m) * (a + 2 * m)), -(a + m) * (qab + m) * x / ((a + 2 * m) * (qap + 2 * m))):
            d = 1.0 + aa * d; d = 1.0 / (d if abs(d) > 1e-30 else 1e-30)
            c = 1.0 + aa / c; c = c if abs(c) > 1e-30 else 1e-30
            h *= d * c
    return h


def t_cdf(t, df):
    from math import lgamma, exp, log
    x = df / (df + t * t)
    if x >= 1:
        return 0.5
    a, b = df / 2.0, 0.5
    bt = exp(lgamma(a + b) - lgamma(a) - lgamma(b) + a * log(x) + b * log(1 - x))
    ib = bt * _betacf(a, b, x) / a if x < (a + 1) / (a + b + 2) else 1 - bt * _betacf(b, a, 1 - x) / b
    return 1 - 0.5 * ib if t > 0 else 0.5 * ib


def t_ppf(p, df):
    lo, hi = 0.0, 1e4
    for _ in range(100):
        m = 0.5 * (lo + hi)
        lo, hi = (m, hi) if t_cdf(m, df) < p else (lo, m)
    return 0.5 * (lo + hi)


def intervals(a, b, s, df):
    """mean difference with pooled-SD t interval (s, df) and Welch interval, 95 and 90 %"""
    d = float(np.mean(a) - np.mean(b)); na, nb = len(a), len(b); out = {"d": d}
    if df > 0 and s == s:
        se = s * np.sqrt(1 / na + 1 / nb)
        for lv, p in ((95, .975), (90, .95)):
            q = t_ppf(p, df); out[f"t{lv}"] = (d - q * se, d + q * se)
    if na > 1 and nb > 1:
        va, vb = np.var(a, ddof=1) / na, np.var(b, ddof=1) / nb
        if va + vb > 0:
            dfw = (va + vb) ** 2 / (va ** 2 / (na - 1) + vb ** 2 / (nb - 1))
            for lv, p in ((95, .975), (90, .95)):
                q = t_ppf(p, dfw); out[f"w{lv}"] = (d - q * np.sqrt(va + vb), d + q * np.sqrt(va + vb))
        sa, sb = np.std(a, ddof=1), np.std(b, ddof=1)
        out["welch_rules"] = bool(max(sa, sb) > 3 * min(sa, sb))
    return out


def bootstrap(A, B, n=2000, seed=0):
    """two-level bootstrap: A, B = (seeds x classes) arrays of one k; 95% interval of the mean difference (descriptive)"""
    g = np.random.default_rng(seed); nc = A.shape[1]; d = np.empty(n)
    for i in range(n):
        c = g.integers(0, nc, nc)
        d[i] = A[g.integers(0, len(A), len(A))][:, c].mean() - B[g.integers(0, len(B), len(B))][:, c].mean()
    return float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))


def now():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")
