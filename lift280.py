import json
from analysis280 import dataset,p,write_csv
from gripdeck.run import read_trace
from gripdeck.world import World
import numpy as np
def inspect(r):
    w=World(r['task'],r['seed'])
    name='object0' if w.fetch else 'obj'
    obj=w.model.body(name).id
    z0=float(w.data.xpos[obj][2])
    pads=([w.model.body('robot0:'+q+'_gripper_finger_link').id] if w.fetch else [w.model.body(q+'pad').id,w.model.body(q+'claw').id] for q in (['l','r'] if w.fetch else ['left','right']))
    a,b=map(set,pads)
    held=0;segments=[];closed=False;first_t=None;first_segment=None;ever=False
    def sample(w):
        nonlocal held,ever,first_t,first_segment
        contacts=set()
        for c in w.data.contact:
            if c.dist>0:continue
            g,h=w.model.geom_bodyid[c.geom]
            if obj==g:contacts.add(h)
            if obj==h:contacts.add(g)
        good=bool((contacts&a) and (contacts&b) and w.data.xpos[obj][2]-z0>=.03)
        held=held+1 if good else 0
        if closed:segments[-1]=max(segments[-1],held)
        if held>=w.required:
            ever=True
            if first_t is None:
                first_t=w.steps
                first_segment=len(segments) if closed else 0
    try:
        for e in read_trace(p/r['log'])[1:-1]:
            c=e['command']
            if c['op']=='close' and not closed:
                closed=True;segments.append(0)
            elif c['op']=='open':closed=False
            actual=w.move(c,r['mode'],sample)
            assert actual['digest']==e['digest']
        assert ever==r['lifted']
        return dict(episode=r['episode'],stage=r['stage'],task=r['task'],mode=r['mode'],seed=r['seed'],stable=r['stable'],physical=r['lifted'],first_attempt=first_segment==1,after_retry=(first_segment or 0)>1,close_cycles=len(segments),first_confirm_step=first_t,confirmed_cycle=first_segment,duration_ms=r['supported_ms'],height_mm=r['peak_z_mm'],log=r['log'])
    finally:w.close()
if __name__=='__main__':
    records=[inspect(r) for r in dataset() if r['lifted'] is not None]
    write_csv(p/'grasp.csv',records)
    print('first, retry, n',sum(x['first_attempt'] for x in records),sum(x['after_retry'] for x in records),len(records))
    print([x['episode'] for x in records if x['after_retry']])
