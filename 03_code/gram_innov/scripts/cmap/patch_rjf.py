# -*- coding: utf-8 -*-
"""12-11 §7.47 RJF patch (all default off). Usage: patch_rjf.py <gram_innov root>
  GRAM_RJF_CTX=1    actor_critic (train + eval copies): context encoder (= teacher estimator theta^T) reads e_t = rjf_et(context)
                    (3 dims) instead of the 30-dim context.
  GRAM_RJF_HPREV=1  actor_critic (train + eval copies): history encoder (= student estimator theta^S) reads the frames before
                    the current one (o_{t-H} .. o_{t-1}); run with --obs_history_length H+1.
  GRAM_RJF_CURR=1   runner (train copy): Kim et al. Algorithm 1 curriculum, literally, thresholds GRAM_RJF_TH="th1,th2,th3";
                    needs GRAM_FF_RJM=1 (its stage variable and joint groups) and replaces the old RJM advance rule.
  ca_eval (eval copy): new mode "hist" = actor with the student estimator's latent (deployment of Kim et al.).
Backups .bak_1211rjf; helper rjf.py copied next to gram_actor_critic.py in both copies."""
import os, shutil, sys

R = sys.argv[1]; TAG = ".bak_1211rjf"


def patch(path, reps):
    s = open(path).read()
    for old, new in reps:
        assert s.count(old) == 1, (path, old[:80], s.count(old))
        s = s.replace(old, new)
    if not os.path.exists(path + TAG):
        shutil.copy2(path, path + TAG)
    open(path, "w").write(s)
    print("patched", path)


AC = [
    ("        context_layers.append(nn.Linear(num_context, context_hidden_dims[0]))",
     "        self.rjf_ctx = os.environ.get(\"GRAM_RJF_CTX\", \"0\") == \"1\"   # 12-11 S7.47 RJF (default off): Kim et al. e_t\n"
     "        if self.rjf_ctx:\n"
     "            assert num_context == 30, num_context\n"
     "            print(\"[RJF] GRAM_RJF_CTX=1: teacher estimator input e_t = [friction (ctx 1), restitution (0, constant in this env), \"\n"
     "                  \"joint mask index 0..12 (leg motor ctx 14..25 < -1.5)]\", flush=True)\n"
     "        context_layers.append(nn.Linear(3 if self.rjf_ctx else num_context, context_hidden_dims[0]))"),
    ("        latent = self.context_encoder(context)\n",
     "        if getattr(self, \"rjf_ctx\", False):   # 12-11 S7.47 RJF\n"
     "            from source.algs.gram.rjf import rjf_et\n"
     "            context = rjf_et(context)\n"
     "        latent = self.context_encoder(context)\n"),
    ("        encode_layers.append(nn.Linear(num_actor_obs * self.obs_history_length, history_encoder_hidden_dims[0]))",
     "        self.rjf_hprev = os.environ.get(\"GRAM_RJF_HPREV\", \"0\") == \"1\"   # 12-11 S7.47 RJF: o_{t-H} .. o_{t-1}\n"
     "        if self.rjf_hprev:\n"
     "            assert not history_epinet and self.obs_history_length >= 2\n"
     "            print(f\"[RJF] GRAM_RJF_HPREV=1: history encoder input = the {self.obs_history_length - 1} frames before the current one\", flush=True)\n"
     "        encode_layers.append(nn.Linear(num_actor_obs * (self.obs_history_length - (1 if self.rjf_hprev else 0)), history_encoder_hidden_dims[0]))"),
    ("    def encode_history(self, observations_history):\n        latent = self.history_encoder(observations_history)\n",
     "    def encode_history(self, observations_history):\n"
     "        if getattr(self, \"rjf_hprev\", False):   # 12-11 S7.47 RJF: drop the newest (current) frame\n"
     "            observations_history = observations_history[:, :-1]\n"
     "        latent = self.history_encoder(observations_history)\n"),
]
RUN = [
    ("        _rjm_thr = float(os.environ.get(\"GRAM_RJM_THR\", \"16.47\"))\n",
     "        _rjm_thr = float(os.environ.get(\"GRAM_RJM_THR\", \"16.47\"))\n"
     "        _rjf = os.environ.get(\"GRAM_RJF_CURR\", \"0\") == \"1\"   # 12-11 S7.47 RJF: Kim et al. Algorithm 1, literally (default off)\n"
     "        if _rjf:\n"
     "            from source.algs.gram.rjf import rjf_level\n"
     "            assert _rjm is not None and _rjm.rjm_stage == 0, \"GRAM_RJF_CURR needs GRAM_FF_RJM=1 and stage 0\"\n"
     "            _rjf_th = [float(x) for x in os.environ[\"GRAM_RJF_TH\"].split(\",\")]\n"
     "            assert len(_rjf_th) == 3 and _rjf_th[0] < _rjf_th[1] < _rjf_th[2], _rjf_th\n"
     "            print(f\"[RJFC] Algorithm 1: every iteration R_avg = mean return of the last 100 finished episodes (no clearing); \"\n"
     "                  f\"if R_avg > {_rjf_th[0]}: level 1 (+knee); if also > {_rjf_th[1]}: 2 (+hip pitch); if also > {_rjf_th[2]}: \"\n"
     "                  f\"3 (+hip roll); else unchanged; level {_rjm.rjm_stage}\", flush=True)\n"),
    ("                if _rjm is not None:   # 12-10 S7.37 RJM stage curriculum\n",
     "                if _rjm is not None and _rjf:   # 12-11 S7.47 RJF\n"
     "                    _ra = statistics.mean(rewbuffer) if len(rewbuffer) else float(\"nan\")\n"
     "                    _nl = rjf_level(_rjm.rjm_stage, _ra, _rjf_th)\n"
     "                    if _nl != _rjm.rjm_stage:\n"
     "                        print(f\"[RJFC] it {it}: R_avg {_ra:.3f} -> level {_rjm.rjm_stage} => {_nl}\", flush=True)\n"
     "                        _rjm.rjm_stage = _nl\n"
     "                    if it % 100 == 0:\n"
     "                        print(f\"[RJFC] it {it}: level {_rjm.rjm_stage}, R_avg {_ra:.3f}, allowed {_rjm.rjm_allowed()}\", flush=True)\n"
     "                elif _rjm is not None:   # 12-10 S7.37 RJM stage curriculum\n"),
]
CA = [
    ("                elif lat_mode == \"zero\":\n",
     "                elif lat_mode == \"hist\":   # 12-11 S7.47 RJF: deployment latent from the student history estimator (Kim et al.)\n"
     "                    z = ac.encode_history(oh)\n"
     "                elif lat_mode == \"zero\":\n"),
]

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    for c in ("gram_wfam", "gram_w"):
        patch(f"{R}/code/{c}/source/algs/gram/gram_actor_critic.py", AC)
        shutil.copy2(f"{here}/rjf.py", f"{R}/code/{c}/source/algs/gram/rjf.py")
    patch(f"{R}/code/gram_wfam/source/algs/gram/gram_on_policy_runner.py", RUN)
    patch(f"{R}/code/gram_w/source/ca_eval.py", CA)
