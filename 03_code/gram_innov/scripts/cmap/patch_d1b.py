# 12-12 D1 / branch B (design §6, §6.1): patch, starting from the ORIGINAL files, with default-off switches
#   runner (algs/gram/gram_on_policy_runner.py): GRAM_DEP_TRAIN=1 (actor deployable input), GRAM_FLAG_DELAY_MAX=K (actor flag delay);
#            critic keeps the true context in both cases.
#   fault_family (envs/fault_family.py): GRAM_PASSIVE_RAND=cmax,Fmax (+ GRAM_PASSIVE_CORNER=p) passive resistance of dead joints.
# Usage: python patch_d1b.py <source dir>
#   runner: original = gram_on_policy_runner.py.bak_1212d1 (written by patch_d1.py before the v1 patch); the current v1 file is
#   kept as .bak_1212d1v1. fault_family: backup .bak_1212d1b first. Writes via temp file + rename.
import os, shutil, sys

S = sys.argv[1]
RN = os.path.join(S, "algs", "gram", "gram_on_policy_runner.py")
FF = os.path.join(S, "envs", "fault_family.py")


def put(p, s):
    t = p + ".tmp_d1b"
    open(t, "w", encoding="utf-8").write(s)
    os.replace(t, p)


# ---------------------------------------------------------------- runner
orig = open(RN + ".bak_1212d1", encoding="utf-8").read()
assert "GRAM_FLAG_DELAY_MAX" not in orig
A1 = "        for it in range(start_iter, tot_iter):\n"
B1 = '''        _fd = None   # 12-12 D1 / branch B: actor-only deployable input and / or fault-flag delay (default off); critic: true context
        if int(os.environ.get("GRAM_FLAG_DELAY_MAX", "0")) > 0 or os.environ.get("GRAM_DEP_TRAIN", "0") == "1":
            from source.algs.gram.flag_delay import FlagDelay
            from source.algs.gram.d1_train import deploy_context, nominal_motor
            assert _ffo is not None and not _xct and os.environ.get("GRAM_HIDE_MOTOR_CONTEXT", "0") != "1", "D1 needs GRAM_FAULT_FAMILY=1"
            assert tuple(_ffo.base.shape) == (self.env.num_envs, 16), tuple(_ffo.base.shape)
            _fd_dep = os.environ.get("GRAM_DEP_TRAIN", "0") == "1"
            _fd = FlagDelay(self.env.num_envs, 16, int(os.environ.get("GRAM_FLAG_DELAY_MAX", "0")), self.device)
            _fd_w = _ffo.w
            _fd_nom = nominal_motor(_fd_w)
            _fd_nc = self.alg.storage.context.shape[-1]
            self.alg.storage.context = torch.zeros((*self.alg.storage.context.shape[:-1], 2 * _fd_nc), device=self.alg.storage.context.device)
            self.alg.context_true = self.env.get_context()   # the live true context: critic (act, returns, update)
            _fd_prev = None
            print(f"[D1] actor input: {'deployable (mass, friction, joint bias nominal; healthy motors nominal ' + format(_fd_nom, '.3f') + ', dead motors their dead value)' if _fd_dep else 'true context'}; "
                  f"flag delay d ~ U{{0..{_fd.dmax}}} policy steps independently per motor that changes (0 = none); critic reads the TRUE context; "
                  f"storage context {tuple(self.alg.storage.context.shape)}", flush=True)
'''
A2 = '                    if getattr(self.env, "dynamic_context", False):\n'
B2 = '''                    if _fd is not None:   # 12-12 D1 / branch B
                        if i == 0 and _fd_prev is not None:   # previous transition as stored: actor half, critic half
                            _sc = self.alg.storage.context[self.num_steps_per_env - 1]
                            _fd_chk = ((_sc[:, :_fd_nc] - _fd_prev[0]).abs().max().item(), (_sc[:, _fd_nc:] - _fd_prev[1]).abs().max().item(),
                                       int((_sc[:, :_fd_nc] != _sc[:, _fd_nc:]).sum()))
                        _true = self.env.get_context()
                        _pre = deploy_context(_fd_w, _true) if _fd_dep else _true.clone()
                        _h = torch.full_like(_true[:, -16:], _fd_nom) if _fd_dep else -1 + 2 * (_ffo.base - _ffo.ctx_lo) / _ffo.ctx_rng
                        if i == 0 and it > start_iter and ((it - start_iter) in (10,) or (it - start_iter) % 50 == 0 or it == tot_iter - 1):
                            _dd = _true[:, -16:] < -1.5
                            _hm = int(((_h - _pre[:, -16:]).abs() > 1e-5)[~_dd.any(-1)].sum())
                            _nm = (_pre[:, :-16] - _pre[:1, :-16]).abs().max().item()
                            print(_fd.line(f"it {it}") + f" | stored actor-half / critic-half max abs error vs what was fed {_fd_chk[0]:.1e} / "
                                  f"{_fd_chk[1]:.1e}, entries where they differ {_fd_chk[2]} | actor pre-delay: healthy-value mismatches in "
                                  f"fault-free envs {_hm}, dead-entry disagreement with the true context {int(((_pre[:, -16:] < -1.5) != _dd).sum())}, "
                                  f"non-motor entries spread over envs {_nm:.1e} (env 0: {[round(x, 3) for x in _pre[0, :3].tolist()]}...) | "
                                  f"true non-motor spread {(_true[:, :-16] - _true[:1, :-16]).abs().max().item():.3f}", flush=True)
                        _act = _pre
                        _act[:, -16:] = _fd.step(_pre[:, -16:], self.env.unwrapped.episode_length_buf == 0, _h)
                        self.alg.context = _act
                        self.alg.context_true = _true
                        if i == self.num_steps_per_env - 1:
                            _fd_prev = (_act.clone(), _true.clone())
'''
A3 = "                        if _xct and _xct_c:\n                            self.alg.storage.context[self.alg.storage.step].copy_("
B3 = "                        if (_xct and _xct_c) or _fd is not None:\n                            self.alg.storage.context[self.alg.storage.step].copy_("
for a in (A1, A2, A3):
    assert orig.count(a) == 1, (a, orig.count(a))
new = orig.replace(A1, B1 + A1).replace(A2, B2 + A2).replace(A3, B3)
shutil.copy2(RN, RN + ".bak_1212d1v1")
put(RN, new)
print("patched", RN)

# ---------------------------------------------------------------- fault_family
f = open(FF, encoding="utf-8").read()
assert "GRAM_PASSIVE_RAND" not in f
C1 = "        self.nstep = 0\n        self.stats = {}\n"
D1 = '''        self.pas = None   # 12-12 D1 / branch B: GRAM_PASSIVE_RAND="cmax,Fmax" passive resistance of dead joints (default off)
        if os.environ.get("GRAM_PASSIVE_RAND", ""):
            from source.algs.gram.d1_train import PassiveRes
            assert getattr(self, "mode", None) in ("kdead", "sets") and not getattr(self, "multi", False), "GRAM_PASSIVE_RAND: kdead / sets, one onset"
            _cm, _fm = [float(x) for x in os.environ["GRAM_PASSIVE_RAND"].split(",")]
            self.pas = PassiveRes(r.root_physx_view, self.act_j, n, _cm, _fm, float(os.environ.get("GRAM_PASSIVE_CORNER", "0")))
            self.pas_init = True
            print(f"[PASSIVE] GRAM_PASSIVE_RAND: dead joints (legs and wheels) get PhysX joint friction static = dynamic = F, viscous = c from "
                  f"the fault onset; per episode c ~ U[0, {_cm}] N m s/rad, F ~ U[0, {_fm}] N m; in faulted episodes with prob "
                  f"{self.pas.pc} exactly ({_cm}, {_fm}); cleared at reset; friction props before: max {self.pas.before:.3f}", flush=True)
'''
C2 = "                self._bal_print()\n        self.nstep += 1\n"
D2 = '''                self._bal_print()
        if self.pas is not None:   # 12-12 D1 / branch B: passive resistance follows the dead set (reset, onset)
            _dead = self.active[:, None] & self.kmask
            if self.pas_init:
                self.pas.new_episode(self.ar, self.ftype >= 0); self.pas.write(self.ar, _dead); self.pas_init = False
            else:
                if len(rst):
                    self.pas.new_episode(rst, self.ftype[rst] >= 0)
                _ids = torch.unique(torch.cat([rst, go]))
                if len(_ids):
                    self.pas.write(_ids, _dead[_ids])
            if self.nstep in (240,) or (self.nstep > 0 and self.nstep % 1200 == 0):
                print(self.pas.line(f"it~{self.nstep // 24}", _dead), flush=True)
        self.nstep += 1
'''
for a in (C1, C2):
    assert f.count(a) == 1, (a, f.count(a))
shutil.copy2(FF, FF + ".bak_1212d1b")
put(FF, f.replace(C1, D1 + C1).replace(C2, D2))
print("patched", FF)
