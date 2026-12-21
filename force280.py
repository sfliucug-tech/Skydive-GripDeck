"""Preserve geometric measure; additional solver-force check was triggered by trial 138."""
from analysis280 import dataset,write_csv,p
from gripdeck.run import read_trace
from gripdeck.world import World
import mujoco as mj
import numpy as np

def review(r):
    w=World(r['task'],r['seed'])
    name='object0' if w.fetch else 'obj'
    obj=w.model.body(name).id
    z0=float(w.data.xpos[obj][2])
    fingers=[{w.model.body('robot0:'+q+'_gripper_finger_link').id} if w.fetch else
             {w.model.body(q+'pad').id,w.model.body(q+'claw').id} for q in (['l','r'] if w.fetch else ['left','right'])]
    series=[]
    def sample(w):
        z=float(w.data.xpos[obj][2])-z0
        forces=np.zeros(2)
        distances=np.full(2,np.inf)
        for i,c in enumerate(w.data.contact):
            a,b=w.model.geom_bodyid[c.geom]
            if obj not in (a,b): continue
            other=a if b==obj else b
            for j,ids in enumerate(fingers):
                if other not in ids:continue
                distances[j]=min(distances[j],float(c.dist))
                wrench=np.zeros(6)
                if c.efc_address>=0:mj.mj_contactForce(w.model,w.data,i,wrench)
                forces[j]+=max(0.,wrench[0])
        series.append(dict(episode=r['episode'],tick=w.steps,rise_mm=z*1000,force_l=forces[0],force_r=forces[1],dist_l_mm=distances[0]*1000,dist_r_mm=distances[1]*1000))
    try:
        for e in read_trace(p/r['log'])[1:-1]:
            actual=w.move(e['command'],r['mode'],sample)
            assert actual['digest']==e['digest']
        def longest(fn):
            run=0;high=0
            for t in series:
                run=run+1 if t['rise_mm']>=30 and fn(t) else 0
                high=max(high,run)
            return high
        geom=longest(lambda t:max(t['dist_l_mm'],t['dist_r_mm'])<=0)
        assert (geom>=w.required)==r['lifted']
        counts=[longest(lambda t:min(t['force_l'],t['force_r'])>level) for level in (1e-6,.1,1.)]
        data={k:r[k] for k in ('episode','stage','task','mode','seed','stable','lifted','peak_z_mm','goal_delta_z_mm')}
        data.update(force_positive=counts[0]>=w.required,force_gt_0p1=counts[1]>=w.required,
                    force_gt_1=counts[2]>=w.required,force_ms=round(w.dt*1000*counts[0],3),geom_ms=round(w.dt*1000*geom,3))
        return data,series
    finally:w.close()

if __name__=='__main__':
    results=[review(r) for r in dataset() if r['lifted'] is not None]
    write_csv(p/'force.csv',[r for r,_ in results])
    write_csv(p/'contact_ticks.csv',[t for _,series in results for t in series])
    print('n,geom,force,0.1,1',len(results),*(sum(r[k] for r,_ in results) for k in ('lifted','force_positive','force_gt_0p1','force_gt_1')))
    print('disagree',[r['episode'] for r,_ in results if r['lifted']!=r['force_positive']])
