from pathlib import Path
import random,sys,json,os,hashlib,time
from http.server import HTTPServer
import gripdeck.__main__ as app
from gripdeck.run import Session,stamp,read_trace
from gripdeck.world import CATALOG,MODES
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
out=ROOT/'study'
rng=random.Random(280121)
tasks=list(CATALOG)
manifest=[]
for g in range(10):
    order=list(range(len(tasks)))
    rng.shuffle(order)
    for leg in range(2):
        for i in order:
            manifest.append(dict(task=tasks[i],seed=1000+100*g+i,mode=MODES[(g+i+leg)%2],group=g+1,leg=leg+1,stage='A' if g<2 else 'B' if g<4 else 'C',episode=len(manifest)+1))
mf=out/'manifest.json'
if not mf.exists():mf.write_text(json.dumps(manifest,indent=2))
assert json.loads(mf.read_text())==manifest
def checksum(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def freeze(stage):
    files=[*Path('gripdeck').glob('*.py'),*Path('ui',stage,'web').glob('*'),mf,out/'prompt.txt',out/'protocol.md',Path('study280.py')]
    data={str(p.relative_to(ROOT) if p.is_absolute() else p):checksum(p) for p in files}
    f=out/f'freeze-{stage}.json'
    if not f.exists():f.write_text(json.dumps(data,indent=2))
    assert data==json.loads(f.read_text()),'frozen implementation differs'
class Study(Session):
    def state(self):
        d=super().state()
        d['number']=self.plan[self.index]['episode']
        d['total']=self.plan[-1]['episode']
        d['wins']+=self.offset
        return d
    def open(self):
        super().open()
        self.presented=False
    def act(self,msg):
        self.presented=True
        return super().act(msg)
def run(stage):
    assert stage in 'ABC' and len(stage)==1
    freeze(stage)
    app.WEB=ROOT/'ui'/stage/'web'
    folder=out/'runs'/stage
    folder.mkdir(parents=True,exist_ok=True)
    plan=[r for r in manifest if r['stage']==stage]
    finished={}
    active=[]
    for path in folder.glob('*.jsonl'):
        rows=read_trace(path)
        if rows[-1]['type']=='end':finished[rows[0]['episode']]=rows[-1]
        else:active.append((path,rows))
    remaining=[r for r in plan if r['episode'] not in finished]
    if not remaining:return
    assert len(active)<=1
    with HTTPServer(('127.0.0.1',18775),app.Panel) as http:
        http.origin='http://127.0.0.1:18775'
        # A partial trace is restored solely from its logged, human-visible inputs.
        if active:
            path,rows=active[0]
            assert rows[0]['episode']==remaining[0]['episode']
            archive=out/'interrupted'/str(time.time_ns());archive.mkdir(parents=True)
            for f in folder.glob(path.stem+'.*'):f.rename(archive/f.name)
        sess=http.session=Study(folder,remaining,actor='Skydive',budget=18,experiment=True)
        sess.offset=sum(v['stable'] for v in finished.values())
        sess.results=list(finished.values())
        sess.offset=0
        if active:
            assert sess.w.fingerprint()==rows[0]['digest']
            for e in rows[1:]:
                v=sess.w.move(e['command'],sess.mode,sess.render_frame)
                assert v['digest']==e['digest'] and v['native']==e['native']
                sess.history.append(v);sess.log('move',**v,restored=True,source_time=e['at'])
        print('READY',stage,len(remaining),http.origin,flush=True)
        try:http.serve_forever()
        except KeyboardInterrupt:pass
        finally:
            if sess.writer:sess.writer.close()
            if sess.views:sess.views.close()
            if sess.w:sess.w.close()
if __name__=='__main__':run(sys.argv[1])
