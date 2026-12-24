"""Translate disabled modern Isaac Lab options to the original RSL-RL 2.0 schema."""
import copy

def legacy_runner_cfg(cfg):
    result=copy.deepcopy(cfg)
    alg=result['algorithm']
    defaults={'normalize_advantage_per_mini_batch':False,'rnd_cfg':None,'symmetry_cfg':None}
    for key,default in defaults.items():
        if key in alg:
            value=alg.pop(key)
            if value != default:
                raise ValueError(f'Cannot preserve RSL-RL 2.0 semantics for enabled option {key}={value}')
    return result
