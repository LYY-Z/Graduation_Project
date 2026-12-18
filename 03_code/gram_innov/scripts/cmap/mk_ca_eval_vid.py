"""12-14 videos: make code/gram_w/source/ca_eval_vid.py = copy of ca_eval.py (UNCHANGED file) + default-off frame switches:
 W_FRAME_RES=WxH (default 640x480), W_FRAME_EYE=x,y,z / W_FRAME_LOOK=x,y,z (defaults (1.6,2.4,1.0) / (0,0,0)),
 W_FRAME_RANGE=a:b:s (adds range(a,b,s) to W_FRAMES), W_FRAME_ENVS=e1,e2,.. (each frame step: follow camera on each listed env,
 W_FRAME_REP renders (default 1), PNG <mode>_e<env>_t<step>.png; W_FRAME_DBG=1 also saves every repeat). Unset -> same code path as ca_eval.py."""
import hashlib
src = "code/gram_w/source/ca_eval.py"; dst = "code/gram_w/source/ca_eval_vid.py"
s = open(src).read(); print("source md5", hashlib.md5(s.encode()).hexdigest())
R = [
('''    FRAMES = [int(x) for x in os.environ.get("W_FRAMES", "").split(",") if x]
''',
'''    FRAMES = [int(x) for x in os.environ.get("W_FRAMES", "").split(",") if x]
    if os.environ.get("W_FRAME_RANGE"):   # 12-14 videos (ca_eval_vid.py only)
        _a, _b, _s = (int(x) for x in os.environ["W_FRAME_RANGE"].split(":")); FRAMES = sorted(set(FRAMES) | set(range(_a, _b, _s)))
    FENVS = [int(x) for x in os.environ.get("W_FRAME_ENVS", "").split(",") if x]
    FREP = int(os.environ.get("W_FRAME_REP", "1")); FDBG = os.environ.get("W_FRAME_DBG", "0") == "1"
    FSET = set(FRAMES)
'''),
('''        env_cfg.viewer.eye, env_cfg.viewer.lookat = (1.6, 2.4, 1.0), (0.0, 0.0, 0.0)
        env_cfg.viewer.resolution = (640, 480)
''',
'''        env_cfg.viewer.eye = tuple(float(x) for x in os.environ.get("W_FRAME_EYE", "1.6,2.4,1.0").split(","))
        env_cfg.viewer.lookat = tuple(float(x) for x in os.environ.get("W_FRAME_LOOK", "0.0,0.0,0.0").split(","))
        env_cfg.viewer.resolution = tuple(int(x) for x in os.environ.get("W_FRAME_RES", "640x480").split("x"))
        print("[VID] viewer eye", env_cfg.viewer.eye, "lookat", env_cfg.viewer.lookat, "res", env_cfg.viewer.resolution,
              "frames", len(FRAMES), f"{min(FRAMES)}..{max(FRAMES)}", "envs", FENVS or [env_cfg.viewer.env_index], "rep", FREP, flush=True)
'''),
('''                if FRAMES and (t in FRAMES or (min(FRAMES) - 100 <= t < min(FRAMES) and t % 5 == 0)) and mode == os.environ.get("W_FRAME_MODE", mode):''',
'''                if FENVS and (t in FSET or (min(FRAMES) - 100 <= t < min(FRAMES) and t % 5 == 0)) and mode == os.environ.get("W_FRAME_MODE", mode):
                    import imageio   # 12-14 videos: one follow-camera render per listed env (ca_eval_vid.py only)
                    _vc = u.viewport_camera_controller
                    _fd = os.environ.get("W_FRAME_DIR", out + "_frames"); os.makedirs(_fd, exist_ok=True)
                    for _e in FENVS:
                        _vc.set_view_env_index(_e); _vc.update_view_to_asset_root("robot")
                        for _r in range(FREP):
                            _img = u.render()
                            if FDBG and t in FSET:
                                imageio.imwrite(os.path.join(_fd, f"dbg_{mode}_e{_e:05d}_t{t:04d}_r{_r}.png"), _img)
                        if t in FSET:
                            imageio.imwrite(os.path.join(_fd, f"{mode}_e{_e:05d}_t{t:04d}.png"), _img)
                    if t in FSET and t % 50 == 0:
                        print(f"[FRAME] {mode} t={t} envs {FENVS} -> {_fd}", flush=True)
                elif FRAMES and (t in FRAMES or (min(FRAMES) - 100 <= t < min(FRAMES) and t % 5 == 0)) and mode == os.environ.get("W_FRAME_MODE", mode):'''),
('''        env = ContextRslRlVecEnvWrapper(gym.make(args_cli.task, cfg=env_cfg, render_mode="rgb_array"), cfg_in)
''',
'''        if os.environ.get("W_FRAME_NODEBUGVIS", "0") == "1":   # 12-14 videos: no command arrows (visual only)
            env_cfg.commands.base_velocity.debug_vis = False
        env = ContextRslRlVecEnvWrapper(gym.make(args_cli.task, cfg=env_cfg, render_mode="rgb_array"), cfg_in)
        if os.environ.get("W_FRAME_HIDE_OTHERS", "0") == "1" and FENVS:   # 12-14 videos: other envs' robots invisible (render only)
            import omni.usd
            from pxr import UsdGeom
            _st = omni.usd.get_context().get_stage(); _keep = set(FENVS); _nh = 0
            for _i in range(env_cfg.scene.num_envs):
                if _i not in _keep:
                    _pr = _st.GetPrimAtPath(f"/World/envs/env_{_i}/Robot")
                    if _pr.IsValid():
                        UsdGeom.Imageable(_pr).MakeInvisible(); _nh += 1
            for _i in _keep:   # cloned envs inherit env_0's opinions: author a local 'inherited' on the kept robots so hiding env_0 does not hide them
                _pr = _st.GetPrimAtPath(f"/World/envs/env_{_i}/Robot")
                if _pr.IsValid():
                    UsdGeom.Imageable(_pr).GetVisibilityAttr().Set(UsdGeom.Tokens.inherited)
            print("[VID] hidden robots of", _nh, "envs; visible", sorted(_keep), "computed visibility",
                  [UsdGeom.Imageable(_st.GetPrimAtPath(f"/World/envs/env_{_i}/Robot")).ComputeVisibility() for _i in sorted(_keep)], flush=True)
'''),
]
for a, b in R:
    assert s.count(a) == 1, a[:80]; s = s.replace(a, b)
s = s.replace('"""', '"""ca_eval_vid.py (12-14 videos): copy of ca_eval.py + default-off W_FRAME_RES / W_FRAME_EYE / W_FRAME_LOOK / W_FRAME_RANGE / W_FRAME_ENVS / W_FRAME_REP / W_FRAME_DBG / W_FRAME_NODEBUGVIS / W_FRAME_HIDE_OTHERS.\n', 1)
open(dst, "w").write(s); print("written", dst)
