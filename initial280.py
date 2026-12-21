"""Exploratory reset audit after each matched pair has closed."""
import numpy as np
from analysis280 import dataset,write_csv,p,pairs
from gripdeck.world import World

def initial(e):
    w=World(e['task'],e['seed'])
    try:
        if w.fetch:
            d=np.linalg.norm(w.obs['achieved_goal']-w.obs['desired_goal'])
            success=bool(w.base._is_success(w.obs['achieved_goal'],w.obs['desired_goal']))
            return success,round(float(d)*1000,3)
        # Sawyer success is evaluated at reset on an independent copy with zero input.
        _,info=w.base.evaluate_state(w.obs.copy(),np.zeros(4,dtype=np.float32))
        return bool(info['success']),None
    finally:w.close()

if __name__=='__main__':
    data=dataset()
    rows=[]
    for e in pairs(data):
        valid,dist=initial(e)
        rows.append(dict(**e,at_goal=valid,fetch_reset_distance_mm=dist))
    write_csv(p/'initial.csv',rows)
    print(len(rows),'pairs, initially satisfied',[(r['task'],r['seed']) for r in rows if r['at_goal']])
