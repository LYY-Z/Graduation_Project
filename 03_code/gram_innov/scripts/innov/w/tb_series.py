import sys
from tensorboard.backend.event_processing.event_accumulator import EventAccumulator
R='/data3/robotic_dog/lyy_ws/gram_innov/runs/unitree_go2w_custom/'
T=['Policy/mean_noise_std','Loss/value_function','Loss/learning_rate','Train/mean_reward','Episode_Reward/action_rate_l2','Loss/surrogate','Update/mean_adversary_l2']
for run in sys.argv[1:]:
    ea=EventAccumulator(R+run,size_guidance={'scalars':0}); ea.Reload()
    print('==',run)
    D={t:{e.step:e.value for e in ea.Scalars(t)} for t in T}
    steps=list(range(500,10001,500)) if 'fine' not in run else []
    steps=sorted(set(steps+list(range(5600,7001,100))))
    print('it    '+' '.join(f"{t.split('/')[-1][:10]:>10s}" for t in T))
    for s in steps:
        r=[]
        for t in T:
            v=[D[t][k] for k in D[t] if s-50<k<=s]; r.append(sum(v)/len(v) if v else float('nan'))
        print(f"{s:5d} "+" ".join(f"{x:10.4g}" for x in r))
