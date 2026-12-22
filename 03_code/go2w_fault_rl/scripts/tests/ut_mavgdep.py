"""Unit test for W_P0_MAVG_DEP (run from code/gram_w with GRAM_MIRROR_AVG=1). The mirror_avg block of ca_eval (old = .bak, new = patched)
is cut out verbatim and executed on a GRAMActorCritic with the mirror-averaged actor.
T1 switch off: new block == old block bit-identically in full mode; in dep mode both raise AssertionError('dep').
T2 switch on, dep mode, ctx_hat := ctx  -> action mean bit-identical to the old block in full mode.
T3 switch on, dep mode, ctx_hat != ctx -> reads ctx_hat: equals the old full-mode block run with ctx replaced by ctx_hat, differs from true ctx.
T4 switch on, full mode -> identical to old (switch only affects dep)."""
import os, re, sys, torch
os.environ["GRAM_MIRROR_AVG"] = "1"; os.environ.pop("GRAM_LEGSHARE", None)
sys.path.insert(0, os.getcwd())
from source.algs.gram.gram_actor_critic import GRAMActorCritic
F = "source/ca_eval.py"
def block(path):
    s = open(path).read(); i = s.index('                    if getattr(ac, "mirror_avg", False):   # 12-09 S7.23')
    j = s.index("                    ac.update_distribution(obs, z, rmask)", i)
    return "\n".join(l[20:] for l in s[i:j].splitlines())
OLD, NEW = block(F + ".bak_20261213mavgdep"), block(F)
assert OLD != NEW
torch.manual_seed(0)
ac = GRAMActorCritic(53, 83, 16, 30, 8, 5).eval()
n = 64; obs = torch.randn(n, 53); ctx = torch.randn(n, 30); ctx[:8, -16:][:, 3] = -2.0
hat = ctx.clone(); hat[:, :3] = 0.0; hat[:, -16:] = torch.where(ctx[:, -16:] < -1.5, ctx[:, -16:], torch.zeros_like(ctx[:, -16:]))
rm = torch.zeros(n, 1)
def run(code, mode, c, ch, sw):
    os.environ["W_P0_MAVG_DEP"] = "1" if sw else "0"
    g = dict(ac=ac, ctx=c, ctx_hat=ch, lat_mode=mode, P0=True, os=os, t=0, onset=250, getattr=getattr)
    exec(code, g); z = ac.encode_context(ch if mode == "dep" else c)
    with torch.no_grad(): ac.update_distribution(obs, z, rm)
    return ac.action_mean.clone()
ok = True
def chk(name, cond): 
    global ok; ok &= bool(cond); print(("PASS " if cond else "FAIL ") + name)
chk("T1 off full: new == old bit-identical", torch.equal(run(NEW, "full", ctx, hat, 0), run(OLD, "full", ctx, hat, 0)))
for code, nm in ((OLD, "old"), (NEW, "new")):
    try: run(code, "dep", ctx, hat, 0); chk(f"T1 off dep: {nm} raises", False)
    except AssertionError as e: chk(f"T1 off dep: {nm} raises AssertionError({e})", str(e) == "dep")
chk("T2 on dep with ctx_hat := ctx == old full bit-identical", torch.equal(run(NEW, "dep", ctx, ctx.clone(), 1), run(OLD, "full", ctx, ctx, 0)))
a3 = run(NEW, "dep", ctx, hat, 1)
chk("T3 on dep reads ctx_hat (== old full on ctx_hat)", torch.equal(a3, run(OLD, "full", hat, hat, 0)))
chk(f"T3 ... and differs from the true-ctx output (max diff {(a3 - run(OLD, 'full', ctx, ctx, 0)).abs().max().item():.3f})", not torch.equal(a3, run(OLD, "full", ctx, ctx, 0)))
chk("T4 on full == old full", torch.equal(run(NEW, "full", ctx, hat, 1), run(OLD, "full", ctx, hat, 0)))
print("ALL PASS" if ok else "SOME FAIL")
