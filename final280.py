"""Rebuild task tables, matched inference, integrity checks and sensitivity statistics."""
import csv,hashlib,json
from statistics import mean
from collections import Counter
from analysis280 import p,analyze,dataset,pairs,compare,write_csv,boot
from watch import load
from pathlib import Path
def read(name):
    return list(csv.DictReader((p/name).open(encoding='utf-8-sig')))
def hashfile(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def evaluate():
    records=dataset()
    assert len(records)==280 and len(load())==280
    for st in ['A','B','C']:
        for file,sha in json.loads((p/f'freeze-{st}.json').read_text()).items():
            assert hashfile(p.parent/file)==sha
        if st!='A':
            f=json.loads((p/f'feedback-{st}.json').read_text())
            assert f['feedback280.py']==hashfile(p.parent/'feedback280.py')
            assert f['sensors.py']==hashfile(p.parent/'ui'/st/'sensors.py')
    for f in (p.parent/'ui/B/web').iterdir():
        if f.is_file():assert f.read_bytes()==(p.parent/'ui/C/web'/f.name).read_bytes()
    for r in records:
        assert hashfile(p/r['log'])==r['sha']
        if r['clip']:assert hashfile(p/r['clip'])==r['clip_sha']
    print('verified all freeze digests, trace and media hashes')
    print('clips',sum(bool(r['clip']) for r in records))
    s=analyze(records,True)
    c=[r for r in records if r['stage']=='C']
    rows=[]
    for name in sorted(set(e['task'] for e in c)):
        t=[e for e in c if e['task']==name]
        m=[e for e in records if e['task']==name]
        st,po=([e for e in t if e['mode']==u] for u in ['step','point'])
        assert len(st)==len(po)==6
        rows.append(dict(task=name,step=sum(x['stable'] for x in st),point=sum(x['stable'] for x in po),total=sum(x['stable'] for x in t),ever=sum(x['peak'] for x in t),
          step_cmd=round(mean(x['count'] for x in st),2),point_cmd=round(mean(x['count'] for x in po),2),all20=sum(x['stable'] for x in m)))
    write_csv(p/'by_task.csv',rows)
    initial=[e for e in read('initial.csv') if e['at_goal']=='True']
    excluded=set(int(e[k]) for e in initial for k in ('step_id','point_id'))
    assert len(read('initial.csv'))==140
    extra={}
    for stage in ['A','B','C','all']:
        sel=[r for r in records if stage=='all' or r['stage']==stage]
        first=Counter()
        for e in pairs(sel):
            first[e['first']]+=1
        d=[e for e in sel if e['episode'] not in excluded]
        targets=[e for e in read('force.csv') if stage=='all' or e['stage']==stage]
        eligible={e['episode'] for e in sel}
        hold=[e for e in read('retention.csv') if int(e['episode']) in eligible]
        g=[e for e in read('grasp.csv') if int(e['episode']) in eligible]
        motion=[e for e in read('motion.csv') if int(e['episode']) in eligible]
        allsuccess=[e for e in pairs(sel) if e['step'] and e['point']]
        assert len(hold)==sum(r['stable'] for r in sel)
        assert len(g)==len(targets)==sum(r['lifted'] is not None for r in sel)
        att=dict(initial=sorted(eligible & excluded),corrected=(sum(r['stable'] for r in d),len(d)),corrected_pairs=compare(pairs(d)),
             order=first,retention=Counter(r['retained'] for r in hold),
             transitions=Counter(e['task'] for e in sel if not e['stable']),
             force={k:sum(r[k]=='True' for r in targets) for k in ['force_positive','force_gt_0p1','force_gt_1','lifted']},
             force_disagree=[r['episode'] for r in targets if r['lifted']!=r['force_positive']],
             first=sum(r['first_attempt']=='True' for r in g),retry=sum(r['after_retry']=='True' for r in g),
             motion={k:sum(int(x[k]) for x in motion) for k in ('n_motion20','low_travel','same_dir_next')},
             both_cmd_diff=mean(x['commands_delta'] for x in allsuccess),
             step_commands=sum(r['count'] for r in sel if r['mode']=='step'),
             point_commands=sum(r['count'] for r in sel if r['mode']=='point'),
             point_used=sum(r['point_actions']>0 for r in sel),
             by_robot={robot:{m:dict(steps=sum(x['steps'] for x in sel if x['mode']==m and x['task'].startswith('Fetch')==is_fetch),
                stable=sum(x['stable'] for x in sel if x['mode']==m and x['task'].startswith('Fetch')==is_fetch)) for m in ('step','point')} for robot,is_fetch in [('sawyer',False),('fetch',True)]})
        extra[stage]=att
        print(stage,s[stage]['total'],s[stage]['pairs'])
    (p/'sensitivity.json').write_text(json.dumps(extra,indent=2))
    print('validation',extra['C'])
    print('all',extra['all'])
if __name__=='__main__':evaluate()
