"""Blinded-to-operator diagnostics for the transport subset. Only read sealed logs."""
import numpy as np
from analysis280 import dataset,p,write_csv
from gripdeck.run import read_trace
from gripdeck.world import World

def measure(r):
    w=World(r['task'],r['seed'])
    def position():
        return (w.obs['achieved_goal'] if w.fetch else w.obs[4:7]).copy()
    start=position()
    target=w.visual_goal()
    series=[]
    k=0
    op=''
    def sample(w):
        xyz=position()
        series.append(dict(episode=r['episode'],command=k,action=op,step=w.steps,closed=w.closing,
            rise_mm=round(float(1000*(xyz[2]-start[2])),2),distance_mm=round(float(np.linalg.norm(target-xyz)*1000),2),
            xy_error_mm=round(float(np.linalg.norm((target-xyz)[:2])*1000),2),z_error_mm=round(float((xyz[2]-target[2])*1000),2),
            native=w.last))
    try:
        for k,e in enumerate(read_trace(p/r['log'])[1:-1],1):
            op=e['command']['op']
            assert w.move(e['command'],r['mode'],sample)['digest']==e['digest']
        if not series:return None,[]
        nearest=min(series,key=lambda x:x['distance_mm'])
        first_rise=next((a for a in series if a['rise_mm']>=30),None)
        first_release=next((a for a in series if first_rise and a['action']=='open' and a['step']>first_rise['step']),None)
        after=next((a for a in series if first_rise and a['step']>first_rise['step'] and a['rise_mm']<15),None)
        meta=dict(episode=r['episode'],task=r['task'],mode=r['mode'],seed=r['seed'],
           stable=r['stable'],closes=r['closes'],min_error_mm=nearest['distance_mm'],
           nearest_at=nearest['command'],last_error_mm=series[-1]['distance_mm'],
           first_rise=first_rise and first_rise['command'],first_release=first_release and first_release['command'],
           distance_at_release_mm=first_release and first_release['distance_mm'],
           fall=after and after['command'],fall_while_closed=after and after['closed'])
        return meta,series
    finally:w.close()

if __name__=='__main__':
    items=[measure(r) for r in dataset() if r['lifted'] is not None]
    write_csv(p/'transport.csv',[r for r,s in items if r])
    write_csv(p/'transport_ticks.csv',[t for r,s in items for t in s])
    for r,s in items:
        if r and not r['stable']:print(r)
