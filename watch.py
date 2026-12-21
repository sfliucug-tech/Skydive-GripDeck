"""Read-only progress monitor. Does not communicate with the UI or simulator."""
from pathlib import Path
import json,time,sys
from collections import Counter
p=Path(__file__).resolve().parent/'study'
def load():
    records={}
    for path in (p/'runs').glob('*/*.jsonl'):
        try:
            rows=[json.loads(line) for line in path.read_text().splitlines()]
            h=rows[0]
            records[h['episode']]=(path,h,rows)
        except (IndexError,json.JSONDecodeError):continue
    return {i:records[i] for i in sorted(records)}
def summary():
    records=load()
    completed=[dict(**r[-1],ep=h['episode'],stage=h['stage']) for _,h,r in records.values() if r[-1]['type']=='end']
    path,head,rows=list(records.values())[-1]
    print(time.strftime('%T'),len(completed),'finished,',sum(e['stable'] for e in completed),'confirmed,',sum(e['peak'] for e in completed),'ever | latest',head['episode'],head['task'],head['mode'],len(rows)-1,'events, idle',int(time.time()-path.stat().st_mtime),'sec')
    print(' '.join(str(r['ep'])+':'+r['task'].replace('-v3','').replace('-v4','')+('/P' if r['mode']=='point' else '/S')+' '+('OK' if r['stable'] else ('peak' if r['peak'] else 'miss'))+'('+str(r['count'])+')' for r in completed[-5:]))
    return len(completed)
if __name__=='__main__':
    wait=float(sys.argv[1]) if len(sys.argv)>1 else 0
    target=int(sys.argv[2]) if len(sys.argv)>2 else 280
    stop=time.monotonic()+wait
    while time.monotonic()<stop:
        logs=list((p/'runs').glob('*/*.jsonl'))
        if logs and time.time()-max(r.stat().st_mtime for r in logs)>42:break
        if len(logs)>=target and len([1 for r in logs if '"type": "end"' in r.read_text()])>=target:break
        time.sleep(2)
    summary()
