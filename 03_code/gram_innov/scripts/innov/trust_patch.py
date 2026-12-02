"""[v3a] Continuous graded-trust training on top of gram_group. Run from code/gram_trust.
Robust envs: same 1/3 env, 1/3 act, 1/3 both choice as gram_group, but each masked group gets
m = 1 with prob 0.5, else m ~ U(0,1). calculate_latent already scales halves by (1 - m), so the policy is trained
on graded (continuous) shrink of each group's latent. Validation unchanged (binary). Enabled only when GRAM_TRUST_CONT=1.
Line endings of the target file are preserved."""
import pathlib
p = pathlib.Path("source/algs/gram/gram_on_policy_runner.py")
raw = p.read_bytes().decode()
crlf = "\r\n" in raw
s = raw.replace("\r\n", "\n")
old = ("            m_env = ((choice == 0) | (choice == 2)).float() * r\n"
       "            m_act = ((choice == 1) | (choice == 2)).float() * r\n")
assert s.count(old) == 1
new = old + (
    "            if os.environ.get(\"GRAM_TRUST_CONT\", \"0\") == \"1\":  # [v3a] graded trust\n"
    "                def _lvl():\n"
    "                    full = torch.rand(r.shape, device=r.device) < 0.5\n"
    "                    return torch.where(full, torch.ones_like(r), torch.rand(r.shape, device=r.device))\n"
    "                m_env = m_env * _lvl()\n"
    "                m_act = m_act * _lvl()\n")
s = s.replace(old, new)
if "\nimport os\n" not in s and not s.startswith("import os\n"):
    s = "import os\n" + s
p.write_bytes((s.replace("\n", "\r\n") if crlf else s).encode())
print("trust patch applied, crlf =", crlf)
