import re,sys,statistics as st,glob,os,torch
B='/data3/robotic_dog/lyy_ws/gram_innov/'
def it_stats(f,lo,hi):
    T=[];C=[];L=[];it=None
    for ln in open(f,errors='ignore'):
        m=re.search(r'Learning iteration (\d+)/',ln)
        if m: it=int(m.group(1));continue
        m=re.search(r'collection: ([\d.]+)s, learning ([\d.]+)s',ln)
        if m and it is not None and lo<=it<hi: C.append(float(m.group(1)));L.append(float(m.group(2)))
        m=re.search(r'Iteration time: ([\d.]+)s',ln)
        if m and it is not None and lo<=it<hi: T.append(float(m.group(1)))
    q=lambda x:(round(st.median(x),3),round(st.mean(x),3),len(x))
    return q(T),q(C),q(L)
for f in ['go2w_r18phc_s1','go2w_r18lsc_s1']:
    for lo,hi in [(0,10000),(0,5000),(5000,10000)]:
        print(f,lo,hi,'iter(med,mean,n)/coll/learn',it_stats(B+'runs/_console/%s.log'%f,lo,hi))
for d,m in [('2026-12-14_04-54-31_go2w_r18phc_s1','model_9999.pt'),('2026-12-14_00-37-46_go2w_r18lsc_s1','model_10000.pt'),('2026-12-14_00-37-46_go2w_r18lsc_s1','model_5000.pt'),('2026-12-14_04-54-31_go2w_r18phc_s1','model_5000.pt')]:
    p=B+'runs/unitree_go2w_custom/'+d+'/'+m
    if not os.path.exists(p): print('MISSING',p);continue
    sd=torch.load(p,map_location='cpu',weights_only=False)['model_state_dict']
    g={}
    for k,v in sd.items():
        top=k.split('.')[0]
        g[top]=g.get(top,0)+v.numel()
    print(d,m,g)
    print('  keys/shapes:',[(k,tuple(v.shape)) for k,v in sd.items()][:60])
