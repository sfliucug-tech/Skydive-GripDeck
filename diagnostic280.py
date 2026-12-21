"""Exploratory kinematic diagnostics. Reads only sealed trace files."""
import numpy as np
import csv,json
from collections import Counter
from watch import p
from gripdeck.run import read_trace
from gripdeck.world import World
from analysis280 import dataset,write_csv

def project(a,b):
    n=np.linalg.norm(a)
    return float(np.dot(a,b)/n**2) if n>=19.999 else None

def check(row):
    rows=read_trace(p/row['log'])
    prev,block=None,False
    repeats,blocked,n=0,0,0
    for r in rows[1:-1]:
        req=np.array(r['target_mm']);actual=np.array(r['actual_mm'])
        ratio=project(req,actual)
        if ratio is not None:
            n+=1
            if block and np.dot(prev,req)>=.9*np.linalg.norm(prev)*np.linalg.norm(req):repeats+=1
        block=ratio is not None and ratio<.5
        if block:blocked+=1
        prev=req
    return dict(episode=row['episode'],task=row['task'],stage=row['stage'],mode=row['mode'],stable=row['stable'],n_motion20=n,low_travel=blocked,same_dir_next=repeats)

def slide(row):
    w=World(row['task'],row['seed'])
    x0=w.obs['achieved_goal'].copy()
    goal=w.obs['desired_goal'].copy()
    dist=lambda x:np.linalg.norm(x-goal)*1000
    ticks=[]
    def collect(w):
        x=w.obs['achieved_goal'].copy()
        ticks.append((float(dist(x)),float(np.linalg.norm(x-x0)*1000),w.last))
    try:
        for e in read_trace(p/row['log'])[1:-1]:
            assert w.move(e['command'],row['mode'],collect)['digest']==e['digest']
    finally:w.close()
    if not ticks:return None
    closest=min(x[0] for x in ticks);final=ticks[-1][0];exc=max(x[1] for x in ticks)
    return dict(episode=row['episode'],mode=row['mode'],stage=row['stage'],start_mm=round(dist(x0),1),best_mm=round(closest,1),end_mm=round(final,1),max_travel_mm=round(exc,1),ever=row['peak'],stable=row['stable'],after_minimum_mm=round(final-closest,1))

if __name__=='__main__':
    data=dataset()
    m=[check(r) for r in data]
    sd=[slide(r) for r in data if r['task']=='FetchSlide-v4']
    write_csv(p/'motion.csv',m);write_csv(p/'slide.csv',[x for x in sd if x])
    for stage in 'ABC':
        arr=[x for x in m if x['stage']==stage]
        print(stage,len(arr),*(sum(e[k] for e in arr) for k in ['n_motion20','low_travel','same_dir_next']))
