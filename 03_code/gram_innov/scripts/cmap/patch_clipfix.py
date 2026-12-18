"""12-13 plan item 23: GRAM_CLIP_FIX / GRAM_GRADNORM_LOG (both default off) in GRAMPPO.update(). Helpers in clipfix.py.
Usage: patch_clipfix.py <src gram_ppo.py> <dst file>   (dst may equal src; the caller makes the .bak_20261213clip backup)."""
import sys

src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding="utf-8").read()
assert "GRAM_CLIP_FIX" not in s, "already patched"

A = "        generator = self.storage.mini_batch_generator(self.num_mini_batches, self.num_learning_epochs)\n"
assert s.count(A) == 1, s.count(A)
s = s.replace(A, A + (
    '        _CF = os.environ.get("GRAM_CLIP_FIX", "0") == "1"   # 12-13 plan item 23 (default off): every minibatch, each group clipped\n'
    '        _GN = None\n'
    '        if os.environ.get("GRAM_GRADNORM_LOG", "0") == "1":   # 12-13 plan item 23 (default off, read only): pre-clip grad norms\n'
    '            from source.algs.gram.clipfix import GradNormLog\n'
    '            if getattr(self, "_gnlog", None) is None:\n'
    '                self._gnlog = GradNormLog()\n'
    '            _GN = self._gnlog; _GN.begin(self)\n'))

B = ("            nn.utils.clip_grad_norm_(self.actor_critic.ac_adapt_params, self.max_grad_norm)\n"
     "            if not self.actor_critic.robust_as_zeros:\n"
     "                nn.utils.clip_grad_norm_(self.actor_critic.ac_robust_params, self.max_grad_norm)\n"
     "            nn.utils.clip_grad_norm_(self.actor_critic.context_params, self.max_grad_norm)\n"
     "            self.optimizer.step()\n")
assert s.count(B) == 1, s.count(B)
s = s.replace(B, (
    "            if _GN is not None:\n"
    "                _GN.record(self)\n"
    "            if _CF:   # 12-13 plan item 23: the three groups as lists (the attributes below are one-shot iterators)\n"
    "                from source.algs.gram.clipfix import clip_all\n"
    "                clip_all(self)\n"
    "            else:\n"
    "                nn.utils.clip_grad_norm_(self.actor_critic.ac_adapt_params, self.max_grad_norm)\n"
    "                if not self.actor_critic.robust_as_zeros:\n"
    "                    nn.utils.clip_grad_norm_(self.actor_critic.ac_robust_params, self.max_grad_norm)\n"
    "                nn.utils.clip_grad_norm_(self.actor_critic.context_params, self.max_grad_norm)\n"
    "            self.optimizer.step()\n"))

C = "        num_updates = self.num_learning_epochs * self.num_mini_batches\n"
assert s.count(C) == 1, s.count(C)
s = s.replace(C, "        if _GN is not None:\n            _GN.end(self)\n" + C)
open(dst, "w", encoding="utf-8", newline="\n").write(s)
print("patched", dst)
