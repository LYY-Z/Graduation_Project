"""12-11 P0-2: add switch W_P0 (default off) to code/gram_w/source/ca_eval.py.
  W_P0=1 -> mode 'dep' (deployable input, source/p0_eval.deploy_context; shared-leg actors read the same context) and
            per-window metric sums (source/p0_eval.P0Rec; npz keys <mode>_p0_*). Unset -> code path unchanged.
Usage: patch_p0.py <ca_eval.py> [--check]   writes <ca_eval.py>.bak_1211p0 once (if absent), then replaces the file
atomically (tmp + rename). Stage A (W_P0) and stage B (W_P0_MIRPAIR, mirror pairs) have their own markers; a file with
stage A only gets stage B. Idempotent: exits 0 without change if both markers are present. --check: only test the anchors."""
import os
import sys

MARK = "# 12-11 P0-2 W_P0"
EDITS = [
    ('    CA_CHECK = E("W_CA_CHECK", "0") == "1"; SW_CHECK = E("W_SW_CHECK", "0") == "1"\n',
     '    CA_CHECK = E("W_CA_CHECK", "0") == "1"; SW_CHECK = E("W_SW_CHECK", "0") == "1"\n'
     '    P0 = E("W_P0", "0") == "1"   ' + MARK + ' (default off): mode dep (deployable input) + per-window metric sums\n'
     '    if P0:\n'
     '        from source.p0_eval import P0Rec, deploy_context\n', "insert"),
    ('    if EPLEN > 0:\n        env_cfg.episode_length_s = EPLEN\n',
     '    if P0 and E("W_P0_ENVSEED", "1") == "1":   ' + MARK + ' / P0-6: seed the env BEFORE creation (startup randomization of mass,\n'
     '        # (P0-6) friction, joint offsets happens inside gym.make; env.seed(seed) further down comes too late for it)\n'
     '        env_cfg.seed = int(getattr(args_cli, "seed", None) or 1)\n'
     '        print("[P0] env_cfg.seed set before env creation:", env_cfg.seed, flush=True)\n'
     '    if EPLEN > 0:\n        env_cfg.episode_length_s = EPLEN\n', "insert"),
    ('                elif lat_mode == "full":\n                    z = zt\n',
     '                elif P0 and lat_mode == "dep":   ' + MARK + ': deployable input\n'
     '                    ctx_hat = deploy_context(env, ctx, nact); z = ac.encode_context(ctx_hat)\n'
     '                    if t in (0, onset - 1, onset + 1, onset + 50):\n'
     '                        _dd = (ctx[:, -nact:] < -1.5)\n'
     '                        print(f"[P0] dep t={t}: entries != true ctx {(ctx_hat != ctx).float().mean().item():.4f} | motor entries == true where dead "\n'
     '                              f"{bool((ctx_hat[:, -nact:][_dd] == ctx[:, -nact:][_dd]).all())} | distinct motor values {torch.unique(ctx_hat[:, -nact:]).tolist()}"\n'
     '                              f" | ctx_hat[0, :2] {ctx_hat[0, :2].tolist()}", flush=True)\n'
     '                elif lat_mode == "full":\n                    z = zt\n', "replace"),
    ('or (DET and lat_mode in ("det", "detv", "deto", "fa"))   # 12-11 S7.47 E2',
     'or (DET and lat_mode in ("det", "detv", "deto", "fa")) or (P0 and lat_mode == "dep")   # 12-11 S7.47 E2', "replace"),
    ('            win = {k: torch.zeros(n, device=dev) for k in ("verr_5_10", "n_5_10", "verr_10_20", "n_10_20", "prog_5_20", "upfrac")}\n',
     '            win = {k: torch.zeros(n, device=dev) for k in ("verr_5_10", "n_5_10", "verr_10_20", "n_10_20", "prog_5_20", "upfrac")}\n'
     '            p0r = P0Rec(n, T, onset, dev, int(E("W_P0_B2", "550"))) if P0 else None   ' + MARK + '\n', "insert"),
    ('                    win["upfrac"] += upr\n',
     '                    win["upfrac"] += upr\n'
     '                if P0 and t < T - 1:   ' + MARK + '\n'
     '                    p0r.step(t, cmdn, dd.root_lin_vel_b[:, :2], dd.root_ang_vel_b[:, 2], wl_)\n', "insert"),
    ('            for k, v in win.items():\n                npz[mode + "_win_" + k] = v.cpu().numpy()\n',
     '            for k, v in win.items():\n                npz[mode + "_win_" + k] = v.cpu().numpy()\n'
     '            if P0:   ' + MARK + '\n                p0r.save(npz, mode)\n', "insert"),
]
MARKB = "# 12-11 P0-2b W_P0_MIRPAIR/W_P0_PASSIVE"
EDITS_B = [
    ('    if P0:\n        from source.p0_eval import P0Rec, deploy_context\n',
     '    if P0:\n        from source.p0_eval import MirrorPair, P0Rec, deploy_context, set_passive\n'
     '    MIRK = int(E("W_P0_MIRPAIR", "0")) if P0 else 0   ' + MARKB + ': mirror-pair check (K pairs per 2K groups)\n'
     '    PASSIVE = [float(x) for x in E("W_P0_PASSIVE", "").split(",")] if (P0 and E("W_P0_PASSIVE", "")) else None   ' + MARKB + ' / P0-7: "c,F"\n'
     '    mirp = None   ' + MARKB + '\n', "replace"),
    ('            legs.stiffness[:] = kp_orig; legs.damping[:] = kd_orig\n            ctx = set_fault(onset <= 0)\n',
     '            legs.stiffness[:] = kp_orig; legs.damping[:] = kd_orig\n'
     '            if MIRK:   ' + MARKB + ': mirror the startup draws of env i into env i + K\n'
     '                mirp = mirp or MirrorPair(u, robot, legs, wheels, base_leg, base_wheel, MIRK)\n'
     '                mirp.params()\n'
     '            if PASSIVE:   ' + MARKB + ' / P0-7: no passive resistance before the fault onset\n'
     '                assert onset > 0 and MASK is not None, "W_P0_PASSIVE needs W_DMASK and W_ONSET > 0"\n'
     '                set_passive(robot, Mart, PASSIVE, False, verbose=(mode == modes[0]))\n'
     '            ctx = set_fault(onset <= 0)\n', "insert"),
    ('                if t == onset:\n                    if onset > 0:\n                        ctx = set_fault(True)\n',
     '                if t == onset:\n                    if onset > 0:\n                        ctx = set_fault(True)\n'
     '                    if PASSIVE:   ' + MARKB + ' / P0-7: passive resistance on the dead joints from the onset on\n'
     '                        set_passive(robot, Mart, PASSIVE, True, verbose=(mode == modes[0]))\n', "insert"),
    ('            obs, _ = env.reset()\n            if INIT:\n',
     '            obs, _ = env.reset()\n'
     '            if MIRK:   ' + MARKB + ': mirrored post-reset state / command, fresh observation for the mirrored envs\n'
     '                mirp.state()\n'
     '                _jm = torch.zeros(n, dtype=torch.bool, device=dev); _jm[mirp.jj] = True\n'
     '                obs = torch.where(_jm[:, None], u.observation_manager.compute()["policy"].to(obs.device), obs)\n'
     '                print(f"[P0] mirror pair check {mode}: pairs {len(mirp.ii)} K {MIRK} | max abs diff after write {mirp.check(ctx)}", flush=True)\n'
     '            if INIT:\n', "insert"),
]


def apply(src, edits=None):
    for old, new, _ in (edits if edits is not None else EDITS + EDITS_B):
        assert src.count(old) == 1, f"anchor not unique / missing ({src.count(old)}): {old[:80]!r}"
        src = src.replace(old, new)
    return src


if __name__ == "__main__":
    f = sys.argv[1]
    s = open(f).read()
    if MARK in s and MARKB in s:
        print("already patched:", f)
        sys.exit(0)
    out = apply(s, EDITS_B) if MARK in s else apply(s)   # stage A present -> add only stage B
    if "--check" in sys.argv:
        print("anchors OK")
        sys.exit(0)
    compile(out, f, "exec")
    if not os.path.exists(f + ".bak_1211p0"):
        open(f + ".bak_1211p0", "w").write(s)
    elif MARK in s and not os.path.exists(f + ".bak_1211p0a"):
        open(f + ".bak_1211p0a", "w").write(s)   # stage-A state before adding stage B
    tmp = f + ".tmp_p0"
    open(tmp, "w").write(out)
    os.replace(tmp, f)
    print("patched:", f)
