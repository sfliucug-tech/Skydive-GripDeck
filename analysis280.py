"""Matched study analysis. The unit of resampling is a task/seed pair, not an action."""
from pathlib import Path
from collections import Counter,defaultdict
from statistics import mean,median
from math import comb
import numpy as np
import json,csv,sys
from watch import p

def dataset():
    r=[json.loads(f.read_text()) for f in sorted((p/'checked').glob('*.json'))]
    plan=json.loads((p/'manifest.json').read_text())
    seen=set()
    for e in r:
        assert e['episode'] not in seen
        seen.add(e['episode'])
        assert all(e[k]==v for k,v in plan[e['episode']-1].items())
    return r

def pairs(rows):
    d=defaultdict(dict)
    for e in rows:
        k=(e['task'],e['seed'])
        assert e['mode'] not in d[k]
        d[k][e['mode']]=e
    out=[]
    for (task,seed),g in d.items():
        if len(g)<2: continue
        a=g['step'];b=g['point']
        assert a['digest']==b['digest'] and a['leg']!=b['leg'] and a['stage']==b['stage']
        out.append(dict(stage=a['stage'],group=a['group'],task=task,seed=seed,first=a['mode'] if a['leg']==1 else b['mode'],
            step_id=a['episode'],point_id=b['episode'],step=int(a['stable']),point=int(b['stable']),
            delta=int(b['stable'])-int(a['stable']),commands_delta=b['count']-a['count'],ticks_delta=b['steps']-a['steps'],
            first_delta=int(b['stable'])-int(a['stable']) if a['leg']==1 else int(a['stable'])-int(b['stable']),
            step_grasp=a['lifted'],point_grasp=b['lifted'],point_clicks=b['point_actions']))
    return out

def boot(d,key='delta',seed=280121,n=20000):
    # Hierarchical percentile interval. Resample tasks, then paired seeds within each sampled task.
    rng=np.random.default_rng(seed)
    buckets=defaultdict(list)
    for e in d:buckets[e['task']].append(float(e[key]))
    if not buckets or len(set(map(len,buckets.values())))!=1:return None
    mat=np.asarray(list(buckets.values()))
    t,k=mat.shape
    ti=rng.integers(t,size=(n,t,1))
    si=rng.integers(k,size=(n,t,k))
    res=mat[ti,si].mean(axis=(1,2))
    return [round(float(i),5) for i in np.quantile(res,[.025,.975])]

def exact(w,l):
    n=w+l
    return min(1.,2*sum(comb(n,i) for i in range(min(w,l)+1))/2**n)

def compare(d,ci=False):
    if not d:return {}
    point=sum(e['delta']>0 for e in d)
    step=sum(e['delta']<0 for e in d)
    r=dict(n=len(d),both=sum(e['step']*e['point'] for e in d),only_step=step,only_point=point,
        neither=sum(1 for e in d if e['step']==e['point']==0),delta=mean(e['delta'] for e in d),
        commands_delta=mean(e['commands_delta'] for e in d),second_minus_first=mean(e['first_delta'] for e in d),
        no_point_use=sum(e['point_clicks']==0 for e in d))
    if ci:r.update(p_exact=exact(point,step),interval=boot(d),command_interval=boot(d,'commands_delta'))
    return r

def describe(r):
    if not r:return {}
    pck=[e for e in r if e['lifted'] is not None]
    return dict(n=len(r),stable=sum(e['stable'] for e in r),peak=sum(e['peak'] for e in r),
      commands=round(mean(e['count'] for e in r),2),total_commands=sum(e['count'] for e in r),
      count_transport=len(pck),transport=sum(e['stable'] for e in pck),grasp=sum(e['lifted'] for e in pck),
      grasp_and_goal=sum(e['stable'] and e['lifted'] for e in pck),both_fingers=sum(e['bilateral'] for e in pck),
      physical_only=sum(not e['stable'] and e['lifted'] for e in pck),
      goal_only=sum(e['stable'] and not e['lifted'] for e in pck),
      stop_reasons=dict(Counter(e['reason'] for e in r)))

def write_csv(path,rows):
    if not rows:return
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def analyze(r,save=False):
    ps=pairs(r)
    summary={}
    for stage in ['A','B','C','all']:
        rows=[e for e in r if stage=='all' or e['stage']==stage]
        if not rows:continue
        v=[e for e in ps if stage=='all' or e['stage']==stage]
        d={'total':describe(rows),'pairs':compare(v,stage=='C' and len(v)==84)}
        for group in ['step','point']: d[group]=describe([e for e in rows if e['mode']==group])
        d['tasks']={task:describe([e for e in rows if e['task']==task]) for task in sorted({j['task'] for j in rows})}
        summary[stage]=d
    if save:
        write_csv(p/'pairs.csv',ps)
        (p/'summary.json').write_text(json.dumps(summary,indent=2))
    return summary
if __name__=='__main__':
    out=analyze(dataset(),True)
    for k,x in out.items():
        q=x['total']
        print(k,'stable',q['stable'],'/',q['n'],'ever',q['peak'],'grasp',q['grasp'],'/',q['count_transport'],'transport',q['transport'],'mean',q['commands'])
        print('   ',x['pairs'])
