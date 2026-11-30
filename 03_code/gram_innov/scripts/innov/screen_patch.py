"""Extend screen_eval_v2.py to record grouped alphas (gram_group). No-op for other models."""
import pathlib
p = pathlib.Path("source/screen_eval_v2.py"); s = p.read_text()
def sub(old, new):
    global s
    assert s.count(old) == 1, old[:60]
    s = s.replace(old, new)
sub("        reward_trace = []  # mean per-step reward over alive envs (recovery curve)\n",
    "        reward_trace = []  # mean per-step reward over alive envs (recovery curve)\n"
    "        group = getattr(ac, \"group_uncertainty\", False)\n"
    "        ga_env_trace, ga_act_trace = [], []\n"
    "        ga_env_sum = torch.zeros(n, device=dev)\n"
    "        ga_act_sum = torch.zeros(n, device=dev)\n")
sub("            steps += alive\n",
    "            if group:\n"
    "                a_env, a_act = ac.calculate_group_alphas(obs_history)\n"
    "                ga_env_sum += a_env * alive\n"
    "                ga_act_sum += a_act * alive\n"
    "                ga_env_trace.append(((a_env * alive).sum() / alive.sum().clamp(min=1)).item())\n"
    "                ga_act_trace.append(((a_act * alive).sum() / alive.sum().clamp(min=1)).item())\n"
    "            steps += alive\n")
sub("            \"alive_frac_end\": alive.mean().item(),\n        }\n",
    "            \"alive_frac_end\": alive.mean().item(),\n        }\n"
    "        if group:\n"
    "            res[\"alpha_env_mean\"] = (ga_env_sum / steps_c).mean().item()\n"
    "            res[\"alpha_act_mean\"] = (ga_act_sum / steps_c).mean().item()\n"
    "            res[\"alpha_env_trace\"] = [round(x, 4) for x in ga_env_trace]\n"
    "            res[\"alpha_act_trace\"] = [round(x, 4) for x in ga_act_trace]\n")
sub("        extra = f\" post={res['post_fault_return_mean']:.3f}\" if midrun_step >= 0 else \"\"\n",
    "        extra = f\" post={res['post_fault_return_mean']:.3f}\" if midrun_step >= 0 else \"\"\n"
    "        if group:\n"
    "            extra += f\" a_env={res['alpha_env_mean']:.3f} a_act={res['alpha_act_mean']:.3f}\"\n")
p.write_text(s); print("screen patch applied")
