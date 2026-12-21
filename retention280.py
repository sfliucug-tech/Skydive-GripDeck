"""Offline counterfactual only. No substitution for logged Skydive actions."""
import math,numpy as np,sys
from analysis280 import dataset,p,write_csv
from gripdeck.run import replay

def retention(r):
    w,h,n=replay(p/r['log'])
    try:
        k=math.ceil(.5/w.dt)
        count=0;fail=None;dist=[]
        for i in range(k):
            if w.end:break
            w._tick(np.zeros(3))
            count+=1
            if w.fetch:dist.append(float(np.linalg.norm(w.obs['desired_goal']-w.obs['achieved_goal'])*1000))
            if not w.last and fail is None:fail=count
        return dict(episode=r['episode'],stage=r['stage'],task=r['task'],seed=r['seed'],mode=r['mode'],hold_steps=count,requested=k,
            retained='lost' if fail else 'retained' if count==k else 'censored',
            lost_after_ms=round(1000*w.dt*fail,2) if fail else None,
            final_distance_mm=round(dist[-1],2) if dist else None)
    finally:w.close()

if __name__=='__main__':
    rows=[retention(e) for e in dataset() if e['stable'] and (len(sys.argv)==1 or e['episode'] in map(int,sys.argv[1:]))]
    if len(sys.argv)>1:print(rows)
    else:write_csv(p/'retention.csv',rows)
