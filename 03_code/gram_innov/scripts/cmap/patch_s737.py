"""12-10 S7.37: default-off switches for the RJM (Kim et al. ICRA 2024 +Masking) and PLR (Jiang et al. ICML 2021) baselines.
  gram_wfam fault_family.py : GRAM_FF_RJM=1 (single leg joint, stage curriculum), GRAM_FF_MASK_ACTION=1 (dead actuators' actions
                              set to 0 before env.step), GRAM_FF_PLR=1 (+ GRAM_PLR_BETA / GRAM_PLR_RHO), plr_sampler.py next to it
  gram_wfam context_env_wrapper.py : step() applies the action mask
  gram_wfam gram_on_policy_runner.py : RJM stage advance (GRAM_RJM_THR), PLR level bookkeeping + scores + report
  gram_w ca_eval.py : W_MASK_ACTION=1 (same masking in evaluation, from the fault onset on)
All off by default. Backups .bak_1210s737. Usage: patch_s737.py <gram_wfam/source> <gram_w/source>"""
import os
import shutil
import sys

W, E = sys.argv[1], sys.argv[2]


def patch(p, reps):
    s = open(p, encoding="utf-8").read()
    assert "S7.37" not in s, p
    shutil.copy(p, p + ".bak_1210s737")
    for a, b, mode in reps:
        assert s.count(a) == 1, (p, a[:80], s.count(a))
        s = s.replace(a, b + a if mode == "before" else a + b)
    open(p + ".s737tmp", "w", encoding="utf-8", newline="\n").write(s)
    shutil.copymode(p, p + ".s737tmp"); os.replace(p + ".s737tmp", p)   # atomic: a process starting now reads old or new
    print("patched", p)


# ---------------------------------------------------------------- fault_family.py
FF_INIT = '''        # 12-10 S7.37 (default off): RJM draw / action mask / PLR draw
        self.rjm = e("GRAM_FF_RJM", "0") == "1"; self.rjm_stage = 0
        self.mask_action = e("GRAM_FF_MASK_ACTION", "0") == "1"; self._mcol = None; self._mlog = 0
        self.plr = None
        if self.rjm or e("GRAM_FF_PLR", "0") == "1":
            assert self.mode == "kdead" and not (self.h2e or self.bal or self.multi or self.upw > 0), "S7.37 draws only wired for plain kdead"
            assert not (self.rjm and e("GRAM_FF_PLR", "0") == "1")
        if self.rjm:
            print("[RJM] GRAM_FF_RJM=1: one leg joint (of 12, no wheels) dead per faulted episode; stage 0 normal only, 1 + knees "
                  "(calf 8-11), 2 + hip pitch (thigh 4-7), 3 + hip roll (hip 0-3); normal and the allowed joints equally likely", flush=True)
        if e("GRAM_FF_PLR", "0") == "1":
            from source.envs.plr_sampler import PLRSampler, enumerate_levels
            lv_, cl_ = enumerate_levels(self.na)
            self.plr = PLRSampler(len(lv_), float(e("GRAM_PLR_BETA", "0.1")), float(e("GRAM_PLR_RHO", "0.1")), seed=int(torch.initial_seed()) % (2 ** 32))
            self.plr_masks = torch.zeros((len(lv_), self.na), dtype=torch.bool, device=self.dev)
            for i_, c_ in enumerate(lv_):
                self.plr_masks[i_, list(c_)] = True
            self.plr_cls = cl_; self.plr_names = ["+".join(map(str, c_)) for c_ in lv_]
            self.plr_pnone = (1 - self.p_wholeleg) * float(self.kp[0])   # the generalist's no-fault share (kdead draw), outside PLR
            self.level = torch.full((self.n,), -1, dtype=torch.long, device=self.dev)
            self.plr_nf = [0, 0]; self.plr_nscored = 0
            print(f"[PLR] GRAM_FF_PLR=1: {len(lv_)} levels (dead sets of 1-4 of {self.na}; whole legs {int((cl_ == 5).sum())} of the 4-sets), "
                  f"score mean |GAE| per episode, rank beta {self.plr.beta}, staleness rho {self.plr.rho}, replay prob |seen|/|levels|; "
                  f"P(no fault, outside PLR) {self.plr_pnone:.3f}; onset as kdead", flush=True)
        if self.mask_action:
            print("[FF-MASK] GRAM_FF_MASK_ACTION=1: actions of active dead actuators set to 0 before env.step (also what the "
                  "last-action observation shows)", flush=True)
'''
FF_SAMPLE = '''            if self.rjm:   # 12-10 S7.37 (70): replaces the kdead draw above
                al_ = self.rjm_allowed()
                u_ = torch.randint(0, 1 + len(al_), (k,), device=dev)
                km = torch.zeros((k, self.na), dtype=torch.bool, device=dev)
                if len(al_):
                    sel_ = (u_ > 0).nonzero().squeeze(-1)
                    km[sel_, torch.tensor(al_, device=dev)[u_[sel_] - 1]] = True
            if self.plr is not None:   # 12-10 S7.37 (90): replaces the kdead draw above
                nf_ = torch.rand(k, device=dev) < self.plr_pnone
                m_ = int((~nf_).sum())
                lv_ = torch.full((k,), -1, dtype=torch.long, device=dev)
                if m_:
                    lv_[~nf_] = torch.as_tensor(self.plr.sample(m_), device=dev)
                km = torch.zeros((k, self.na), dtype=torch.bool, device=dev)
                km[~nf_] = self.plr_masks[lv_[~nf_]]
                self.level[ids] = lv_
                self.plr_nf[0] += k - m_; self.plr_nf[1] += k
'''
FF_METHODS = '''    # ------------------------------------------------------------------ 12-10 S7.37 helpers
    def rjm_allowed(self):
        return [a for s_, grp in ((1, (8, 9, 10, 11)), (2, (4, 5, 6, 7)), (3, (0, 1, 2, 3))) if self.rjm_stage >= s_ for a in grp]

    def mask_actions(self, a):
        if self._mcol is None:
            am = self.u.action_manager; jl = []
            for tn, td in zip(am.active_terms, am.action_term_dim):
                j_ = am.get_term(tn)._joint_ids
                j_ = list(range(self.robot.num_joints)) if isinstance(j_, slice) else [int(x) for x in j_]
                jl += j_[:td]
            self._mcol = torch.tensor([jl.index(int(j)) for j in self.act_j.tolist()], device=self.dev)
            print(f"[FF-MASK] action column of each actuator {self._mcol.tolist()} (action joints {jl})", flush=True)
        dead = self.active[:, None] & self.kmask
        dc = torch.zeros_like(dead); dc[:, self._mcol] = dead
        if self._mlog < 3 and self.nstep >= 48:
            self._mlog += 1
            print(f"[FF-MASK] step {self.nstep}: masked action entries {int(dc.sum())}, envs with an active dead actuator "
                  f"{int(dead.any(-1).sum())}", flush=True)
        return a.masked_fill(dc.to(a.device), 0.0)

    def plr_scores(self, lv, absA, dones, acc_s, acc_n):
        from source.envs.plr_sampler import episode_scores
        L_, S_ = episode_scores(lv, absA, dones, acc_s, acc_n)
        if len(L_):
            self.plr.update(L_.cpu().numpy(), S_.float().cpu().numpy())
        self.plr_nscored += len(L_)

    def plr_report(self, it):
        p = self.plr; d = p.n_draw; tot = max(int(d.sum()), 1)
        sh = [float(d[self.plr_cls == c].sum()) / tot for c in (1, 2, 3, 4, 5)]
        top = np.argsort(-p.scores)[:10]
        print(f"[PLR] it {it}: draws {int(d.sum())} (replay {p.n_replay}, new {p.n_new}); share 1/2/3/4 dead/whole leg "
              + "/".join(f"{x:.3f}" for x in sh) + f"; seen {int(p.n - p.unseen.sum())}/{p.n}; episodes scored {self.plr_nscored}; "
              f"no-fault share of resets {self.plr_nf[0] / max(self.plr_nf[1], 1):.3f}; top-10 " + ", ".join(f"{self.plr_names[i]}:{p.scores[i]:.4f}" for i in top),
              flush=True)
        p.n_draw[:] = 0; p.n_replay = 0; p.n_new = 0; self.plr_nscored = 0; self.plr_nf = [0, 0]

'''
patch(W + "/envs/fault_family.py", [
    ('        self.debug_every = int(e("GRAM_FF_DEBUG_EVERY", "200"))\n', FF_INIT, "after"),
    ("            if self.upw > 0:   # 12-09 S7.27\n", FF_SAMPLE, "before"),
    ("    def _draw_kdead(self, k):\n", FF_METHODS, "before"),
])

# ---------------------------------------------------------------- context_env_wrapper.py
patch(W + "/envs/context_env_wrapper.py", [
    ("    def step(self, actions):\n",
     "        if self._ff is not None and getattr(self._ff, \"mask_action\", False):   # 12-10 S7.37 GRAM_FF_MASK_ACTION\n"
     "            actions = self._ff.mask_actions(actions)\n", "after"),
])

# ---------------------------------------------------------------- gram_on_policy_runner.py
R_INIT = '''        _ffo = getattr(self.env, "_ff", None)   # 12-10 S7.37 (default off): RJM stage curriculum / PLR level scores
        _rjm = _ffo if (_ffo is not None and getattr(_ffo, "rjm", False)) else None
        _plr = _ffo if (_ffo is not None and getattr(_ffo, "plr", None) is not None) else None
        _rjm_thr = float(os.environ.get("GRAM_RJM_THR", "16.47"))
        if _plr is not None:
            _plv = torch.full((self.num_steps_per_env, self.env.num_envs), -1, dtype=torch.long, device=self.device)
            _pls = torch.zeros(self.env.num_envs, device=self.device); _pln = torch.zeros(self.env.num_envs, device=self.device)
        if _rjm is not None:
            print(f"[RJM] stage advances when R_avg (mean summed reward of the last 100 finished episodes) >= {_rjm_thr}; "
                  f"the buffer is emptied at each advance; stage now {_rjm.rjm_stage}", flush=True)
'''
R_STEP = '''                    if _plr is not None:   # 12-10 S7.37: level of the episode this transition belongs to
                        _plv[i] = _plr.level
'''
R_RET = '''                if _plr is not None:   # 12-10 S7.37 PLR: mean |GAE| (raw, = |return target - V|) per finished episode -> level score
                    _plr.plr_scores(_plv, (self.alg.storage.returns - self.alg.storage.values).abs().reshape(_plv.shape),
                                    self.alg.storage.dones.reshape(_plv.shape), _pls, _pln)
                    if it % 100 == 0:
                        _plr.plr_report(it)
                if _rjm is not None:   # 12-10 S7.37 RJM stage curriculum
                    _ra = statistics.mean(rewbuffer) if len(rewbuffer) >= 100 else float("nan")
                    if _rjm.rjm_stage < 3 and len(rewbuffer) >= 100 and _ra >= _rjm_thr:
                        _rjm.rjm_stage += 1; rewbuffer.clear()
                        print(f"[RJM] it {it}: R_avg {_ra:.3f} >= {_rjm_thr} -> stage {_rjm.rjm_stage} (allowed {_rjm.rjm_allowed()})", flush=True)
                    if it % 100 == 0:
                        print(f"[RJM] it {it}: stage {_rjm.rjm_stage}, R_avg {_ra:.3f} (threshold {_rjm_thr})", flush=True)
'''
patch(W + "/algs/gram/gram_on_policy_runner.py", [
    ('            _m7 = M736(self, os.environ["GRAM_M736"])\n', R_INIT, "after"),
    ("                    actions = self.alg.act(obs, critic_obs, obs_history, robust_masks)\n", R_STEP, "before"),
    ("                self.alg.compute_returns(critic_obs, obs_history, robust_masks)\n", R_RET, "after"),
])

# ---------------------------------------------------------------- ca_eval.py (evaluation tree)
CA_INIT = '''    MASKACT = E("W_MASK_ACTION", "0") == "1"   # 12-10 S7.37: actions of dead actuators set to 0 from the onset on (as in training)
    if MASKACT:
        assert MASK is not None and MFAULT == "dead", "W_MASK_ACTION needs W_DMASK with dead faults"
        _jl = []
        for tn, td in zip(aterms, adims):
            j_ = u.action_manager.get_term(tn)._joint_ids
            j_ = list(range(robot.num_joints)) if isinstance(j_, slice) else [int(x) for x in j_]
            _jl += j_[:td]
        MCOL = torch.zeros((n, len(_jl)), dtype=torch.bool, device=dev)
        for i_, j_ in enumerate(act_j.tolist()):
            MCOL[:, _jl.index(int(j_))] = MASK[:, i_]
        print(f"[CM] W_MASK_ACTION=1: masked action entries per env min/max {int(MCOL.sum(1).min())}/{int(MCOL.sum(1).max())}, from step {onset}", flush=True)
'''
CA_STEP = '''                if MASKACT and t >= onset:   # 12-10 S7.37
                    a = a.masked_fill(MCOL, 0.0)
'''
patch(E + "/ca_eval.py", [
    ("    col_left = torch.tensor(col_left, device=dev)\n", CA_INIT, "after"),
    ("                obs, rew, dones, ext_ = env.step(a)\n", CA_STEP, "before"),
])
