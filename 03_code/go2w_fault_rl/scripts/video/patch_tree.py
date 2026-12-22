"""Applies the 4 video hooks to the COPY tree's source/ca_eval.py (each anchor must occur exactly once)."""
import sys
f = sys.argv[1]; s = open(f).read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:60]); s = s.replace(a, b)
rep('    if FRAMES:\n        env_cfg.viewer.origin_type',
    '    VREP = os.environ.get("W_VIDREPLAY", ""); VTRAJ = os.environ.get("W_VIDTRAJ", ""); vtr = None   # 12-22 video hooks (copy tree only)\n'
    '    if VREP:\n        from source.vid_hooks import prep_cfg\n        prep_cfg(env_cfg)\n'
    '        env = ContextRslRlVecEnvWrapper(gym.make(args_cli.task, cfg=env_cfg, render_mode="rgb_array"), cfg_in)\n'
    '    elif FRAMES:\n        env_cfg.viewer.origin_type')
rep('    for mode in modes:\n        lat_mode, ov_mode = parse_mode(mode)',
    '    if VREP:\n        from source.vid_hooks import replay\n        _vi = replay(u, robot, VREP)\n'
    '        json.dump({"video_replay": _vi}, open(out + ".json", "w"))\n        import sys as _s\n        _s.stdout.flush(); os._exit(0)   # simulation_app.close() hangs with cameras enabled\n'
    '    if VTRAJ:\n        from source.vid_hooks import VidTraj\n        vtr = VidTraj(VTRAJ, u, robot, cmd_term, MASK, fgrp, names, onset, T, dev)\n'
    '    for mode in modes:\n        lat_mode, ov_mode = parse_mode(mode)')
rep('            for t in range(T):\n                if FRAMES and',
    '            for t in range(T):\n                if vtr is not None and mode == modes[0]:\n                    vtr.step(t, alive)\n                if FRAMES and')
rep('    np.savez_compressed(out + ".npz", **npz)', '    np.savez_compressed(os.environ.get("W_VID_NPZ", out) + ".npz", **npz)')
open(f, "w").write(s); print("patched", f)
