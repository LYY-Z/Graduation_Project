# 12-12 D1: patch code/gram_wfam/source/algs/gram/gram_on_policy_runner.py for GRAM_FLAG_DELAY_MAX (default off).
# Usage: python patch_d1.py <runner.py>   (backup <runner.py>.bak_1212d1 written first; write via temp file + rename)
import os, shutil, sys

p = sys.argv[1]
s = open(p, encoding="utf-8").read()
assert "GRAM_FLAG_DELAY_MAX" not in s, "already patched"

A1 = "        for it in range(start_iter, tot_iter):\n"
B1 = '''        _fd = None   # 12-12 D1: fault-flag delay for the actor's motor-health context (default off)
        if int(os.environ.get("GRAM_FLAG_DELAY_MAX", "0")) > 0:
            from source.algs.gram.flag_delay import FlagDelay
            assert _ffo is not None and not _xct and os.environ.get("GRAM_HIDE_MOTOR_CONTEXT", "0") != "1", "D1 needs GRAM_FAULT_FAMILY=1"
            assert tuple(_ffo.base.shape) == (self.env.num_envs, 16), tuple(_ffo.base.shape)
            _fd = FlagDelay(self.env.num_envs, 16, int(os.environ["GRAM_FLAG_DELAY_MAX"]), self.device)
            _fd_nc = self.alg.storage.context.shape[-1]
            self.alg.storage.context = torch.zeros((*self.alg.storage.context.shape[:-1], 2 * _fd_nc), device=self.alg.storage.context.device)
            self.alg.context_true = self.env.get_context()   # the live true context: critic (act, returns, update)
            _fd_prev = None
            print(f"[FLAGDELAY] GRAM_FLAG_DELAY_MAX={_fd.dmax}: actor motor-health entries delayed by d ~ U{{0..{_fd.dmax}}} policy steps, "
                  f"independently per motor that changes; critic reads the true context; storage context {tuple(self.alg.storage.context.shape)}", flush=True)
'''
A2 = '                    if getattr(self.env, "dynamic_context", False):\n'
B2 = '''                    if _fd is not None:   # 12-12 D1
                        if i == 0 and _fd_prev is not None:   # previous transition as stored: actor half delayed, critic half true
                            _sc = self.alg.storage.context[self.num_steps_per_env - 1]
                            _fd_chk = ((_sc[:, :_fd_nc] - _fd_prev[0]).abs().max().item(), (_sc[:, _fd_nc:] - _fd_prev[1]).abs().max().item(),
                                       int((_sc[:, :_fd_nc] != _sc[:, _fd_nc:]).sum()))
                        _true = self.env.get_context()
                        _h = -1 + 2 * (_ffo.base - _ffo.ctx_lo) / _ffo.ctx_rng
                        if i == 0 and it > start_iter and ((it - start_iter) in (10,) or (it - start_iter) % 50 == 0 or it == tot_iter - 1):
                            _hm = int(((_h - _true[:, -16:]).abs() > 1e-5)[~(_true[:, -16:] < -1.5).any(-1)].sum())
                            print(_fd.line(f"it {it}") + f" | stored actor-half / critic-half max abs error vs what was fed {_fd_chk[0]:.1e} / "
                                  f"{_fd_chk[1]:.1e}, entries where they differ {_fd_chk[2]} | healthy-value formula mismatches in "
                                  f"fault-free envs {_hm}", flush=True)
                        _act = _true.clone()
                        _act[:, -16:] = _fd.step(_true[:, -16:], self.env.unwrapped.episode_length_buf == 0, _h)
                        self.alg.context = _act
                        self.alg.context_true = _true
                        if i == self.num_steps_per_env - 1:
                            _fd_prev = (_act.clone(), _true.clone())
'''
A3 = "                        if _xct and _xct_c:\n                            self.alg.storage.context[self.alg.storage.step].copy_("
B3 = "                        if (_xct and _xct_c) or _fd is not None:\n                            self.alg.storage.context[self.alg.storage.step].copy_("
for a in (A1, A2, A3):
    assert s.count(a) == 1, (a, s.count(a))
s = s.replace(A1, B1 + A1).replace(A2, B2 + A2).replace(A3, B3)
shutil.copy2(p, p + ".bak_1212d1")
t = p + ".tmp_d1"
open(t, "w", encoding="utf-8").write(s)
os.replace(t, p)
print("patched", p)
