import sys

p = sys.argv[1]
s = open(p).read()


def rep(old, new):
    global s
    assert s.count(old) == 1, ("anchor count", s.count(old), old[:70])
    s = s.replace(old, new)


# 1. input dimension of the actor
rep("""        mlp_input_dim_a = num_actor_obs + num_latent
""", """        # 12-21 A1 fair control, GRAM_ACT_RAW30=1 (default off): the plain actor reads [obs, raw 30-dim deployment context] (no
        # normalisation, same quantity as the shared-leg actor) instead of [obs, 8-dim encoder latent]. Needs GRAM_MIRROR_AVG=1.
        # The context encoder then only feeds the critic. Raw context = self._ma_ctx (set in calculate_latent for every path).
        self.act_raw30 = os.environ.get("GRAM_ACT_RAW30", "0") == "1"
        if self.act_raw30:
            assert (os.environ.get("GRAM_MIRROR_AVG", "0") == "1" and os.environ.get("GRAM_LEGSHARE", "0") != "1" and num_actor_obs == 53
                    and num_context == 30 and num_actions == 16 and (robust_as_zeros or not robust_use_latent_actor) and os.environ.get("GRAM_RJF_CTX", "0") != "1"), \\
                "GRAM_ACT_RAW30 needs GRAM_MIRROR_AVG=1, plain actor, 53 obs, 30 ctx, 16 actions, no latent input of the robust actor, no RJF ctx"
            mlp_input_dim_a = num_actor_obs + num_context
            print(f"[RAW30] GRAM_ACT_RAW30=1: actor input = {num_actor_obs} obs + {num_context} raw context = {mlp_input_dim_a} (no latent)", flush=True)
        else:
            mlp_input_dim_a = num_actor_obs + num_latent
""")

# 2. log_std: 4 parameters per joint type
rep("""            self.log_std = nn.Parameter(torch.log(init_noise_std * torch.ones(4 if self.legshare else num_actions)))   # S2: tied per joint type
""", """            self.log_std = nn.Parameter(torch.log(init_noise_std * torch.ones(4 if (self.legshare or self.sigma_type) else num_actions)))   # S2: tied per joint type
""")
rep("""        # Action noise
        self.use_log_std = use_log_std
""", """        # Action noise
        self.use_log_std = use_log_std
        # 12-21 A1 fair control, GRAM_SIGMA_TYPE=1 (default off): log_std has 4 parameters, one per joint type (hip, thigh, calf, wheel),
        # shared by the 4 legs (as the shared-leg actor's log_std, same init); expanded to 16 with type_idx = [T for T in range(4) for _ in range(4)].
        self.sigma_type = os.environ.get("GRAM_SIGMA_TYPE", "0") == "1"
        if self.sigma_type:
            assert (not self.legshare and use_log_std and num_actions == 16 and os.environ.get("GRAM_SIGMA_TIE", "0") != "1"), \\
                "GRAM_SIGMA_TYPE: plain actor, log_std, 16 actions, not together with GRAM_SIGMA_TIE"
            self.register_buffer("sigma_type_idx", torch.tensor([T for T in range(4) for _ in range(4)]), persistent=False)
            print("[STYPE] GRAM_SIGMA_TYPE=1: log_std = 4 parameters per joint type (hip, thigh, calf, wheel), shared by the 4 legs", flush=True)
""")

# 3. distribution (plain path)
rep("""    def _update_distribution_plain(self, observations, latent, robust_masks):
        actor_input = torch.cat([observations, latent], dim=-1)
""", """    def _update_distribution_plain(self, observations, latent, robust_masks):
        if getattr(self, "act_raw30", False):   # 12-21 A1: the actor reads the raw 30-dim context instead of the latent
            latent = self._raw30_ctx(observations)
        actor_input = torch.cat([observations, latent], dim=-1)
""")
rep("""        if self.use_log_std:
            log_std = robust_masks * self.robust_log_std + (1 - robust_masks) * self.log_std
            std = torch.exp(log_std)
""", """        if self.use_log_std:
            if getattr(self, "sigma_type", False):   # 12-21 A1: 4 parameters expanded to the 16 actions
                _rls = self.robust_log_std[self.sigma_type_idx] if self.robust_log_std.shape[0] == 4 else self.robust_log_std   # robust_as_zeros: same 4 parameters
                log_std = robust_masks * _rls + (1 - robust_masks) * self.log_std[self.sigma_type_idx]
            else:
                log_std = robust_masks * self.robust_log_std + (1 - robust_masks) * self.log_std
            std = torch.exp(log_std)
""")

# 4. mirror average
rep("""        a = self.actor(actor_input)
        c = self._ma_ctx
        if c is None or not self._ma_fromctx or c.shape[0] != observations.shape[0]:
""", """        a = self.actor(actor_input)
        c = self._ma_ctx
        if getattr(self, "act_raw30", False) and (c is None or c.shape[0] != observations.shape[0]):   # 12-21 A1: never fall back silently
            raise RuntimeError("GRAM_ACT_RAW30: no raw context for this batch (calculate_latent / ca_eval must set _ma_ctx)")
        if c is None or not (self._ma_fromctx or getattr(self, "act_raw30", False)) or c.shape[0] != observations.shape[0]:
""")
rep("""        lm = self.encode_context(c[:, self.ma_cp] * self.ma_cs)
        if self.latent_detach_actor:
""", """        if getattr(self, "act_raw30", False):   # 12-21 A1: mirror the raw context directly (flags are swapped left-right by ma_cp), no encoder
            lm = c[:, self.ma_cp] * self.ma_cs
        else:
            lm = self.encode_context(c[:, self.ma_cp] * self.ma_cs)
        if self.latent_detach_actor:
""")
rep("""    def calculate_latent(self, context, observations_history, from_context=True):
""", """    def _raw30_ctx(self, observations):
        c = self._ma_ctx
        if c is None or c.shape[0] != observations.shape[0]:
            raise RuntimeError("GRAM_ACT_RAW30: no raw context for this batch (calculate_latent / ca_eval must set _ma_ctx)")
        return c.to(observations.dtype)

    def calculate_latent(self, context, observations_history, from_context=True):
""")
open(p, "w").write(s)
print("patched", p)
