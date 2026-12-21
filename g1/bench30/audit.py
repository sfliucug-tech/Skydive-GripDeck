# Adapted for GripDeck from Shengqian Chen’s Skydive-Humanoid (Apache-2.0).
# Local changes: simulation-only operation and experiment instrumentation. See g1/README.md.
import csv,json,collections,statistics,subprocess,pathlib,sys,hashlib
from monitor import info
p=pathlib.Path
groups=info()
summary=[]
trace=[]
from imageio_ffmpeg import get_ffmpeg_exe
ff=get_ffmpeg_exe()
def reason(seq):
    s=seq[-1]
    if s['result']=='成功':return '稳定提起'
    if any(x.get('check') for x in seq):return '提起后接触中断'
    if any(x['wrap'] for step in seq[1:] for x in step['hands'].values()):return '包握后未稳定提起'
    if not any(x['action'].endswith('_grasp') for x in seq):return '未包握即结束'
    return '抓空或未包住'

def checkfile(file):
    out=subprocess.run([str(ff),'-nostdin','-v','error','-xerror','-i',str(file),'-progress','pipe:1','-f','null','-'],capture_output=True,check=True,text=True)
    return int([s for s in out.stdout.splitlines() if s.startswith('frame=')][-1][6:])
for rows in groups:
    s=rows[-1]
    if 'result' not in s:continue
    i=s['round']; b=s['block']
    file=p('recordings')/s['video']
    assert file.stat().st_size>500 and i==len(summary)+1
    if '--decode' in sys.argv:assert checkfile(file)==(s['frames']+1)//2
    base=rows[0]['base']*1000
    use=set(); hands=set(); grips=0
    for e in rows[1:]:
        a=e['action']; m=e['move'] if not a.startswith(('mm_','deg_','reset')) else None
        if m:use.add(e['mm'])
        if a.startswith(('left_','right_')):hands.add({'left':'左','right':'右'}[a.split('_')[0]])
        grips+=a.endswith('_grasp')
        trace.append([i,b,e['at'],e['count'],a,e['mm'],m['setpoint'] if m else '',m['measured'] if m else '',e['z_mm'],len(e['hands']['left']['contacts']),len(e['hands']['right']['contacts']),e['warning'],e.get('result','')])
    w=s['result']=='成功'
    if w:
        assert len(s['check'])==25 and all(t[0] and t[1]>=base+29.99 and t[1]>=825 and any('thumb' in dd and len(dd)>=3 for dd in t[2:]) for t in s['check'])
        assert s['stable'] and s['lifted'] and not s['tipped']
    summary.append(dict(id=i,b=b,x=rows[0]['offset'][0],y=rows[0]['offset'][1],hand=''.join(sorted(hands)),steps=s['count'],clicks=len(rows)-1,grips=grips,mm=sorted(use),outcome=s['result'],lift=round(s['z_mm']-base,1),minLift=round(min(k[1] for k in s['check'])-base,1) if w else None,contacts=max(len(h['contacts']) for h in s['hands'].values()),seconds=((s['frames']+1)//2)/25,video=str(file),sha=hashlib.sha256(file.read_bytes()).hexdigest(),reason=reason(rows),stepsList=[e['action'] for e in rows[1:]]))
for b in 'ABC':
    g=[x for x in summary if x['b']==b]
    if not g:continue
    print(b,collections.Counter(r['outcome'] for r in g),'steps',sum(r['steps'] for r in g),'mean',statistics.mean(r['steps'] for r in g),'mm',collections.Counter(tuple(r['mm']) for r in g))
    print(' '.join(str(r['id'])+r['hand']+str(r['lift']) for r in g))
with open('逐轮结果.csv','w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow('轮次 批次 右移偏置mm 前移偏置mm 使用手 动作数 记录指令数 包握次数 位移档mm 结果 末帧升高mm 验证期最小升高mm 末帧单手最大接触指数 仿真录像秒 录像 SHA256 阶段判定 指令'.split())
    for r in summary:w.writerow(r.values())
with open('逐步动作.csv','w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow('轮次 批次 时间 步数 动作 选择步幅mm 限位后目标mm 同向实测mm 罐心高度mm 左手接触指数 右手接触指数 提示 结果'.split());w.writerows(trace)
p('summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
