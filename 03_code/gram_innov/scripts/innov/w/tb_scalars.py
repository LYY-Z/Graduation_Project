import sys,glob
from tensorboard.backend.event_processing.event_accumulator import EventAccumulator
R='/data3/robotic_dog/lyy_ws/gram_innov/runs/unitree_go2w_custom/'
for run in sys.argv[1:]:
    f=sorted(glob.glob(R+run+'/events*'))
    ea=EventAccumulator(R+run,size_guidance={'scalars':0}); ea.Reload()
    tags=ea.Tags()['scalars']
    if run==sys.argv[1]: print('\n'.join(tags))
    print('==',run)
    steps=[4000,5000,5500,5800,6000,6100,6200,6300,6400,6500,7000,9000,10000,12000,14999]
    for t in tags:
        d={e.step:e.value for e in ea.Scalars(t)}
        ks=sorted(d)
        def at(s):
            # mean over window of 50 its before s
            v=[d[k] for k in ks if s-50<k<=s]
            return sum(v)/len(v) if v else float('nan')
        print(f"{t[:45]:45s} "+" ".join(f"{at(s):9.3g}" for s in steps))
