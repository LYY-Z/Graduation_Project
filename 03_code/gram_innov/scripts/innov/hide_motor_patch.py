"""Add an opt-in switch (env var GRAM_HIDE_MOTOR_CONTEXT=1) that zeroes the 12 motor-strength context dims.
Keeps the context 26-dim so the network shape is unchanged. Default behaviour is untouched. Run from repo root."""
import pathlib

p = pathlib.Path("source/envs/context_env_wrapper.py")
s = p.read_text()
old = "            self.context = torch.cat([self.context, motor_scale_context], dim=-1)\n"
assert s.count(old) == 1, "anchor not unique"
new = (
    "            # [innov] optional: hide motor information from the teacher (value-of-identification experiment)\n"
    "            if os.environ.get(\"GRAM_HIDE_MOTOR_CONTEXT\", \"0\") == \"1\":\n"
    "                motor_scale_context = torch.zeros_like(motor_scale_context)\n"
    + old
)
s = s.replace(old, new)
if "\nimport os\n" not in s:
    s = "import os\n" + s if not s.startswith("#") else s.replace("\n\n", "\n\nimport os\n", 1)
p.write_text(s)
print("patched")
