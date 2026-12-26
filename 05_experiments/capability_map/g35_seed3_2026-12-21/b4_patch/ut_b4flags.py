"""Unit test of the B4 patch (12-21). Run from the COPY tree (code/gram_w_b4p) with the project python, once per network type: 【运行前需自行设置：把占位符 /path/to/ws 换成自己的值】
    python ut_b4flags.py plain | msym | lsc      (sets GRAM_MIRROR_AVG / GRAM_LEGSHARE itself)
OLD = code/gram_w/source/ca_eval.py (current evaluation tree), NEW = source/ca_eval.py of the copy.  The blocks of ca_eval that hand the context to the actor are cut out
verbatim and executed on a real GRAMActorCritic (as scripts/cmap/ut_mavgdep.py does); the det-family flag edit is cut out the same way.
T0  flag_edit semantics against an independent reference (python loops), all three rules, k = 1..4 flags per robot, edge cases
T1  switches off: NEW block == OLD block bit-identically (mode dep and mode full), flag edit statement is a no-op
T2  (msym) det-family modes (deto:D, fa, det): OLD raises AssertionError; NEW with W_P0_MAVG_DEP=1 reads ctx_hat (== OLD full block run on ctx_hat, bitwise); NEW with W_P0_MAVG_DEP=0 still raises
T3  (msym) the two forwards of the mirror average both use the same (edited) context: hand-computed 0.5 (f(o, E(c)) + M f(M o, E(M c))) == NEW output bitwise
T4  injected wrong flags reach the policy input: the tensor the actor reads (ac._ma_ctx / ac._ls_ctx / encoder input) is bit-identical to the expected edited context, differs from the
    unedited one exactly at the expected motors (+-5), and the action mean differs from the unedited run and equals an independent actor evaluation on the edited context."""
import os, sys, copy, itertools
kind = sys.argv[1]
os.environ.pop("GRAM_MIRROR_AVG", None); os.environ.pop("GRAM_LEGSHARE", None)
if kind == "msym": os.environ["GRAM_MIRROR_AVG"] = "1"
if kind == "lsc": os.environ["GRAM_LEGSHARE"] = "1"
import torch
sys.path.insert(0, os.getcwd())
from source.flag_edit import flag_edit
from source.algs.gram.gram_actor_critic import GRAMActorCritic
OLDF = "/path/to/ws/gram_innov/code/gram_w/source/ca_eval.py"; NEWF = "source/ca_eval.py"
ok = True
def chk(name, cond):
    global ok; ok &= bool(cond); print(("PASS " if cond else "FAIL ") + f"[{kind}] " + name, flush=True)
ML = (1, 0, 3, 2)
# ---------------- T0 flag_edit
def ref_edit(flags, drop, swap):   # flags: list of bool(16) -> list of bool(16); independent python reference
    f = list(flags); fl = [i for i in range(16) if f[i]]
    if not fl or (not drop and not swap): return f
    a = fl[0]; g = list(f); g[a] = False
    if swap == "leg":
        t, l = a // 4, a % 4; tgt = None
        for k in (1, 2, 3):
            b = 4 * ((t + k) % 4) + l
            if not f[b]: tgt = b; break
        g[tgt if tgt is not None else a] = True
    if swap == "mirror": g[4 * (a // 4) + ML[a % 4]] = True
    return g
g_ = torch.Generator().manual_seed(7); bad = 0; N = 600
fl = torch.zeros(N, 16, dtype=torch.bool)
for i in range(N):
    k = i % 5                                                    # 0..4 flags
    for j in torch.randperm(16, generator=g_)[:k].tolist(): fl[i, j] = True
fl[0] = False; fl[1, [0, 4, 8, 12]] = True; fl[2, [0, 1]] = True; fl[3, [4]] = True; fl[4, [0, 1, 2, 3]] = False    # leg-full case, mirror-collision case
fl[5] = False; fl[5, [0, 4, 8, 12]] = True; fl[5, 0] = True       # leg 0 fully flagged: leg swap must keep the flag
ent = torch.where(fl, torch.tensor(-5.0), torch.tensor(0.0))
for drop, swap in ((False, ""), (True, ""), (False, "leg"), (False, "mirror")):
    out = flag_edit(ent.clone(), drop=drop, swap=swap)
    ex = torch.tensor([ref_edit(fl[i].tolist(), drop, swap) for i in range(N)])
    exe = torch.where(ex, torch.tensor(-5.0), torch.tensor(0.0))
    chk(f"T0 flag_edit drop={drop} swap={swap!r} == reference ({N} robots)", torch.equal(out, exe))
    if (drop, swap) == (False, ""): chk("T0 off returns the input unchanged (same object)", flag_edit(ent, False, "") is ent)
chk("T0 drop removes exactly one flag where there was one", int(((ent < -1.5).sum(1) - (flag_edit(ent, True, "") < -1.5).sum(1)).min()) == 0 and
    int(((ent < -1.5).sum(1) - (flag_edit(ent, True, "") < -1.5).sum(1)).max()) == 1)
chk("T0 leg swap keeps the number of flags; mirror swap keeps it unless the target was flagged",
    torch.equal((flag_edit(ent, False, "leg") < -1.5).sum(1), (ent < -1.5).sum(1)) and bool(((flag_edit(ent, False, "mirror") < -1.5).sum(1) <= (ent < -1.5).sum(1)).all()))
# ---------------- the two cut-out blocks
def cut(path, a_marker, b_marker, indent):
    s = open(path).read(); i = s.index(a_marker); j = s.index(b_marker, i)
    return "\n".join(l[indent:] for l in s[i:j].splitlines())
BLK_A = '                    if getattr(ac, "legshare", False):   # 12-08 S2: shared-leg actor reads the raw context'
BLK_B = "                    ac.update_distribution(obs, z, rmask)"
OLD, NEW = cut(OLDF, BLK_A, BLK_B, 20), cut(NEWF, BLK_A, BLK_B, 20)
FE_A = "                    if FLAGEDIT and (lat_mode == \"deto\""; FE_B = "                    z = ac.encode_context(ctx_hat)"
FE = cut(NEWF, FE_A, FE_B, 20)
chk("blocks cut out; NEW differs from OLD only in the _madep line", OLD != NEW and sum(1 for a, b in zip(OLD.splitlines(), NEW.splitlines()) if a != b) == 1)
torch.manual_seed(0)
import yaml, glob
RUNDIR = sorted(glob.glob("/path/to/ws/gram_innov/runs/unitree_go2w_custom/*_go2w_r18%s_s1" % {"plain": "phc", "msym": "msym", "lsc": "lsc"}[kind]))[-1]
PC = yaml.safe_load(open(RUNDIR + "/params/agent.yaml"))["policy"]; PC.pop("class_name", None)   # the config of the real seed-1 run of this network type
ac = GRAMActorCritic(53, 53, 16, 30, **copy.deepcopy(PC)).eval()
n = 64; obs = torch.randn(n, 53); rm = torch.zeros(n, 1); nact = 16
def mk_ctx(seed):
    g = torch.Generator().manual_seed(seed); c = torch.randn(n, 30, generator=g)
    flags = torch.zeros(n, 16, dtype=torch.bool)
    for i in range(n):
        for j in torch.randperm(16, generator=g)[: 1 + i % 4].tolist(): flags[i, j] = True
    c[:, -16:] = torch.where(flags, torch.tensor(-5.0), torch.tensor(0.0)); c[:, :3] = 0.0     # deployable-style: nominal mass / friction / bias
    return c
chat0 = mk_ctx(1); ctx_true = chat0.clone()
def run(code, mode, c, ch, madep, z=None):
    os.environ["W_P0_MAVG_DEP"] = "1" if madep else "0"
    zz = ac.encode_context(ch) if z is None else z
    g = dict(ac=ac, ctx=c, ctx_hat=ch, lat_mode=mode, P0=True, DET=True, os=os, t=0, onset=250, getattr=getattr, obs=obs, z=zz, rmask=rm, torch=torch, print=lambda *a, **k: None)
    exec(code + "\nac.update_distribution(obs, z, rmask)", g)
    return ac.action_mean.clone()
def run_fe(drop, swap, ch):
    g = dict(FLAGEDIT=bool(drop or swap), FDROP=drop, FSWAP=swap, flag_edit=flag_edit, lat_mode="deto:2", ctx_hat=ch.clone(), nact=16, t=0, onset=250, mode="deto:2", torch=torch)
    exec(FE, g); return g["ctx_hat"]
# T1 switches off
for m in ("dep", "full"):
    for md in (0, 1):
        if kind == "msym" and m == "dep" and md == 0: continue            # old and new both raise here (tested in T2)
        try: a_o = run(OLD, m, ctx_true, chat0, md)
        except AssertionError: a_o = "raise"
        try: a_n = run(NEW, m, ctx_true, chat0, md)
        except AssertionError: a_n = "raise"
        chk(f"T1 switches off, mode {m}, W_P0_MAVG_DEP={md}: NEW == OLD bit-identically", (a_o == a_n) if isinstance(a_o, str) else torch.equal(a_o, a_n))
chk("T1 flag edit statement with both switches off leaves ctx_hat untouched", torch.equal(run_fe(False, "", chat0), chat0))
# T2 / T3 (mirror-averaged network)
if kind == "msym":
    for mode in ("deto:2", "fa", "det", "deto:0"):
        try: run(OLD, mode, ctx_true, chat0, 1); chk(f"T2 OLD raises in mode {mode} with W_P0_MAVG_DEP=1", False)
        except AssertionError as e: chk(f"T2 OLD raises AssertionError in mode {mode} (as before)", str(e) == mode)
        try: run(NEW, mode, ctx_true, chat0, 0); chk(f"T2 NEW without W_P0_MAVG_DEP raises in mode {mode}", False)
        except AssertionError as e: chk(f"T2 NEW without W_P0_MAVG_DEP still raises AssertionError in mode {mode}", str(e) == mode)
        a_new = run(NEW, mode, ctx_true, chat0, 1)
        chk(f"T2 NEW mode {mode}, W_P0_MAVG_DEP=1 reads ctx_hat (== OLD full block run on ctx_hat), bitwise", torch.equal(a_new, run(OLD, "full", chat0, chat0, 0)))
    chk("T2 mode dep unchanged: NEW == OLD", torch.equal(run(NEW, "dep", ctx_true, chat0, 1), run(OLD, "dep", ctx_true, chat0, 1)))
    def hand(ch):   # 0.5 (f(o, E(c)) + M f(M o, E(M c)))   -- both forwards from the SAME ch
        z = ac.encode_context(ch); a = ac.actor(torch.cat([obs, z], -1))
        om = obs[:, ac.ma_op] * ac.ma_os; lm = ac.encode_context(ch[:, ac.ma_cp] * ac.ma_cs)
        am = ac.actor(torch.cat([om, lm], -1)); return 0.5 * (a + am[:, ac.ma_ap] * ac.ma_as)
    with torch.no_grad():
        for drop, swap in ((False, ""), (True, ""), (False, "leg"), (False, "mirror")):
            ch1 = chat0.clone(); ch1[:, -16:] = run_fe(drop, swap, chat0)[:, -16:] if (drop or swap) else chat0[:, -16:]
            # the cut-out `ac._ma_ctx` the policy reads
            run(NEW, "deto:2", ctx_true, ch1, 1)
            chk(f"T3 mirror average, drop={drop} swap={swap!r}: both forwards from the same context: hand-computed == NEW", torch.equal(hand(ch1), run(NEW, "deto:2", ctx_true, ch1, 1)))
# T4
with torch.no_grad():
    base = run(NEW, "deto:2", ctx_true, chat0, 1) if kind != "plain" else None
    for drop, swap in ((True, ""), (False, "leg"), (False, "mirror")):
        edited = run_fe(drop, swap, chat0)
        fl0, fl1 = chat0[:, -16:] < -1.5, edited[:, -16:] < -1.5
        exp_fl = torch.tensor([ref_edit(fl0[i].tolist(), drop, swap) for i in range(n)])
        chk(f"T4 drop={drop} swap={swap!r}: edited context == reference flags, non-motor entries untouched", torch.equal(fl1, exp_fl) and torch.equal(edited[:, :-16], chat0[:, :-16]))
        diff = (edited[:, -16:] - chat0[:, -16:]); changed = (diff != 0)
        chk("T4 ... changed entries are exactly +-5 and only where the flag pattern changed", torch.equal(changed, fl0 != fl1) and bool((diff[changed].abs() == 5.0).all()))
        a_ed = run(NEW, "deto:2", ctx_true, edited, 1)
        reads = {"msym": ac._ma_ctx if kind == "msym" else None, "lsc": ac._ls_ctx if kind == "lsc" else None}.get(kind)   # the tensor the actor read in that call
        a_un = run(NEW, "deto:2", ctx_true, chat0, 1)
        if kind == "plain":
            reads = None; zz = ac.encode_context(edited)
            chk("T4 plain: action mean == independent actor evaluation on encode_context(edited)", torch.equal(a_ed, ac.actor(torch.cat([obs, zz], -1))))
        else:
            chk(f"T4 {kind}: the context tensor the actor reads is bit-identical to the edited one", reads is not None and torch.equal(reads.float(), edited.float()))
            if kind == "lsc": chk("T4 lsc: action mean == independent actor(obs, edited ctx)", torch.equal(a_ed, ac.actor(obs, edited.float())))
        chk("T4 action mean differs from the unedited run (the wrong flag has an effect)", not torch.equal(a_ed, a_un))
print("ALL PASS" if ok else "SOME FAIL"); sys.exit(0 if ok else 1)
