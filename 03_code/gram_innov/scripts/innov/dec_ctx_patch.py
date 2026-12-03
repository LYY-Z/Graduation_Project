"""gram_dec: optional wrench as PRIVILEGED CONTEXT (TRAIN_WRENCH_CTX=1): 'complete the explanation space'.
Appends [Fx/50, Fy/50, Fz/100, Tx/8, Ty/8, Tz/8] of the wrapper's wrench to the context. Wrench is created before the
first _set_context. Idempotent; preserves line endings."""
import pathlib
p = pathlib.Path("source/envs/context_env_wrapper.py")
raw = p.read_bytes().decode(); crlf = "\r\n" in raw; s = raw.replace("\r\n", "\n")
if "TRAIN_WRENCH_CTX" in s:
    raise SystemExit("already patched")
old = ("        self._setup_context_args(inputs_cfg)\n        self._set_context()\n"
       "        # [innov 7.25] sustained nuisance wrench during training (not part of the context)\n"
       "        self._train_wrench = None\n"
       "        if os.environ.get(\"TRAIN_WRENCH\", \"\"):\n"
       "            from source.wrench_util import Wrench\n"
       "            self._train_wrench = Wrench(self, self.device, os.environ[\"TRAIN_WRENCH\"])\n")
assert s.count(old) == 1
new = ("        self._setup_context_args(inputs_cfg)\n"
       "        # [innov 7.25] sustained base wrench during training; nuisance unless TRAIN_WRENCH_CTX=1 (then privileged context)\n"
       "        self._train_wrench = None\n"
       "        self._wrench_ctx = os.environ.get(\"TRAIN_WRENCH_CTX\", \"0\") == \"1\"\n"
       "        if os.environ.get(\"TRAIN_WRENCH\", \"\") or self._wrench_ctx:\n"
       "            from source.wrench_util import Wrench\n"
       "            self._train_wrench = Wrench(self, self.device, os.environ.get(\"TRAIN_WRENCH\", \"\"))\n"
       "        self._set_context()\n")
s = s.replace(old, new)
old2 = "        self.context_dim = self.context.shape[1]\n"
assert s.count(old2) == 1
s = s.replace(old2,
    "        if getattr(self, \"_wrench_ctx\", False):\n"
    "            w = self._train_wrench.state() / torch.tensor([50.0, 50.0, 100.0, 8.0, 8.0, 8.0], device=self.device)\n"
    "            self.context = torch.cat([self.context, w.to(self.device)], dim=-1)\n" + old2)
old3 = "        if self._train_wrench is not None:\n            self._train_wrench.apply()\n"
assert s.count(old3) == 1
s = s.replace(old3, "        if self._train_wrench is not None and self._train_wrench.on:\n            self._train_wrench.apply()\n")
p.write_bytes((s.replace("\n", "\r\n") if crlf else s).encode())
print("ctx patch applied, crlf =", crlf)
