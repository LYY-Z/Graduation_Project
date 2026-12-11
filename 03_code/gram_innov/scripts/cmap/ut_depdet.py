# 12-12 D1 unit test for patch_depdet.py. Usage (from gram_innov): <py> scripts/cmap/ut_depdet.py code/gram_w/source
import difflib, os, sys, types, importlib.util
import torch

S = sys.argv[1]
R = []
def check(name, ok, info=""):
    R.append(ok); print(("PASS " if ok else "FAIL ") + name + (f"  [{info}]" if info else ""), flush=True)

cur = open(os.path.join(S, "ca_eval.py"), encoding="utf-8").read().split("\n")
bak = open(os.path.join(S, "ca_eval.py.bak_1212depdet"), encoding="utf-8").read().split("\n")
ops = [o for o in difflib.SequenceMatcher(None, bak, cur, autojunk=False).get_opcodes() if o[0] != "equal"]
ins = [cur[j1:j2] for t, i1, i2, j1, j2 in ops]
ind = lambda l: len(l) - len(l.lstrip())
ok = all(t == "insert" for t, *_ in ops) and len(ops) == 2 and ins[0][0].strip().startswith('DEPDET = P0 and E("W_P0_DEPDET", "0") == "1"') \
    and len(ins[0]) == 1 and ins[1][0].strip().startswith("if DEPDET:") and all(ind(l) > ind(ins[1][0]) for l in ins[1][1:])
check("1 insert-only: no original line changed; one DEPDET definition (False unless W_P0=1 and W_P0_DEPDET=1) and one block under 'if DEPDET:'",
      ok, f"{[(t, i2 - i1, j2 - j1) for t, i1, i2, j1, j2 in ops]}")

# behaviour: run the patched snippet (from 'cm_ = ctx[:, -nact:]' to the line before 'if lat_mode == "det":') with a fake env
kd = next(i for i, l in enumerate(cur) if l.strip().startswith("if DEPDET:"))
k0 = kd - 2
assert cur[k0].strip() == "cm_ = ctx[:, -nact:]", cur[k0]
k1 = next(i for i in range(k0, len(cur)) if cur[i].strip() == 'if lat_mode == "det":')
snip = "\n".join(l[20:] for l in cur[k0:k1])
spec = importlib.util.spec_from_file_location("p0_eval", os.path.join(S, "p0_eval.py")); pe = importlib.util.module_from_spec(spec); spec.loader.exec_module(pe)
g = torch.Generator().manual_seed(0); n = 500
sc_l = torch.rand((n, 12), generator=g) * 0.4 + 0.8; sc_w = torch.rand((n, 4), generator=g) * 0.4 + 0.8
dm = torch.rand((n, 16), generator=g) < 0.15; sc_l[dm[:, :12]] = 0; sc_w[dm[:, 12:]] = 0
act = lambda s: types.SimpleNamespace(get_effort_scale=lambda: s)
env = types.SimpleNamespace(base_mass_context_include=True, base_mass_context_scale=True, base_mass_context_scale_min=-1.0, base_mass_context_scale_range=4.0,
                            friction_mult_context_include=True, friction_mult_context_scale=True, friction_mult_context_scale_min=0.5,
                            friction_mult_context_scale_range=0.75, action_mult_context_include=False, joint_bias_context_include=True,
                            joint_bias_context_scale=True, joint_bias_context_scale_min=-0.1, joint_bias_context_scale_range=0.2,
                            motor_strength_mult_context_include=True, motor_strength_mult_context_scale=True,
                            motor_strength_mult_context_scale_min=0.8, motor_strength_mult_context_scale_range=0.4,
                            unwrapped=types.SimpleNamespace(scene={"robot": types.SimpleNamespace(actuators={"base_legs": act(sc_l), "wheels": act(sc_w)})}))
ctx = torch.rand((n, 30), generator=g) * 2 - 1
for dep in (False, True):
    ns = {"ctx": ctx, "nact": 16, "env": env, "deploy_context": pe.deploy_context, "DEPDET": dep, "t": 0, "mode": "det", "torch": torch}
    exec(snip, ns)
    h = ns["ctx_hat"]
    if not dep:
        check("2 switch off: ctx_hat = ctx.clone() exactly as before (all 30 entries true)", torch.equal(h, ctx) and h is not ctx)
    else:
        nom = torch.tensor([-1 + 2 * 1.0 / 4.0, -1 + 2 * 0.5 / 0.75] + [0.0] * 12)
        check("3 switch on: ctx_hat = deploy_context(env, ctx): mass, friction, 12 joint biases nominal (same for all envs); the motor entries "
              "are then overwritten by the detector as before", torch.allclose(h[:, :14], nom.expand(n, 14), atol=1e-6) and torch.equal(h, pe.deploy_context(env, ctx, 16))
              and torch.equal(ctx[:, :14], ns["ctx"][:, :14]), f"env 0 {[round(x, 3) for x in h[0, :3].tolist()]}")
print("ALL PASS" if all(R) else f"FAILED {R.count(False)} of {len(R)}", flush=True)
