"""Offline verification. Never sends a command to any live endpoint."""
import json,csv,sys,os,time,subprocess,hashlib,traceback
from pathlib import Path
from collections import Counter
import numpy as np
import imageio_ffmpeg as ff
from gripdeck.world import World
from watch import load,p
cache=p/'checked';cache.mkdir(exist_ok=True)
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def verify(path,h,rows):
    w=World(h['task'],h['seed'])
    assert h['digest']==w.fingerprint()
    assert h['episode']>0 and h['actor']=='Skydive'
    pick=h['task'] in ('pick-place-v3','FetchPickAndPlace-v4')
    result=rows[-1]
    prev=0
    lifts=[]
    contact=[]
    if pick:
        name='object0' if w.fetch else 'obj'
        idx=w.model.body(name).id
        z0=float(w.data.xpos[idx][2])
        left,right=([w.model.body('robot0:'+s+'_gripper_finger_link').id] if w.fetch else [w.model.body(s+'pad').id,w.model.body(s+'claw').id] for s in (['l','r'] if w.fetch else ['left','right']))
        goal_z=float(w.visual_goal()[2])-z0
    def inspect(w):
        if not pick:return
        z=float(w.data.xpos[idx][2])
        touch=set()
        for c in w.data.contact:
            if c.dist>0:continue
            a,b=map(int,w.model.geom_bodyid[c.geom])
            if idx==a:touch.add(b)
            if idx==b:touch.add(a)
        contact.append(int(bool(set(left)&touch))+int(bool(set(right)&touch)))
        lifts.append(z-z0)
    drift=[]
    reverse=0
    steps=[]
    for ev in rows[1:-1]:
        assert ev['type']=='move'
        act=w.move(ev['command'],h['mode'],inspect)
        assert all(act[k]==ev[k] for k in ('digest','native','stable','step','peak','actual_mm','last'))
        req=np.array(ev['target_mm']);got=np.array(ev['actual_mm'])
        if np.linalg.norm(req)>0:
            drift.append(float(np.linalg.norm(req-got)))
            if np.dot(got,req)<0:reverse+=1
        steps.append(ev['command']['op'])
    assert result['count']==len(steps) and result['count']<=18 and w.steps==result['steps']
    assert (w.peak,w.stable,w.last)==(result['peak'],result['stable'],result['last'])
    assert result['reason'] in ('stable','horizon','budget','ended')
    best=0
    for z,k in zip(lifts,contact):
        prev=prev+1 if k==2 and z>=0.030 else 0
        best=max(best,prev)
    row={k:h[k] for k in ('episode','stage','group','leg','task','seed','mode','digest')}
    row.update({k:result[k] for k in ('peak','last','stable','count','steps','reason')})
    row.update(point_actions=sum(s in ('xy','xz') for s in steps),closes=steps.count('close'),mean_abs_error_mm=round(float(np.mean(drift)),2) if drift else None,reverse=reverse,
      lifted=bool(best>=w.required) if pick else None,bilateral=bool(2 in contact) if pick else None,
      peak_z_mm=round(1000*max(lifts,default=0),1) if pick else None,
      supported_ms=round(1000*w.dt*best,2) if pick else None,goal_delta_z_mm=round(1000*goal_z,2) if pick else None,
      log=path.relative_to(p).as_posix(),sha=digest(path),clip=None,clip_sha=None)
    w.close()
    if result['clip']:
        file=path.with_suffix('.mp4')
        assert file.name==result['clip'] and file.stat().st_size>300
        subprocess.run([ff.get_ffmpeg_exe(),'-loglevel','error','-nostdin','-xerror','-i',str(file),'-f','null','-'],timeout=20,check=True)
        row.update(clip=file.relative_to(p).as_posix(),clip_sha=digest(file))
    return row
def audit():
    records=load()
    out=[]
    initials={}
    for ep,(path,h,rows) in records.items():
        if rows[-1]['type']!='end':continue
        file=cache/f'{ep:03d}.json'
        r=json.loads(file.read_text()) if file.exists() else None
        if r is None or r['sha']!=digest(path):
            r=verify(path,h,rows)
            file.write_text(json.dumps(r,ensure_ascii=False))
            print(ep,r['task'],r['mode'],r['stable'],r['lifted'],flush=True)
        key=r['task'],r['seed']
        assert initials.setdefault(key,r['digest'])==r['digest']
        out.append(r)
    if out:
        temp=p/'metrics.tmp'
        with temp.open('w',encoding='utf-8-sig',newline='') as stream:
            writer=csv.DictWriter(stream,fieldnames=list(out[0]))
            writer.writeheader();writer.writerows(out)
        temp.replace(p/'metrics.csv')
    return out
if __name__=='__main__':
    while True:
        rows=audit()
        if '--follow' not in sys.argv or len(rows)==280:break
        time.sleep(8)
