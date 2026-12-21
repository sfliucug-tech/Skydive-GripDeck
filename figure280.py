from analysis280 import p,dataset
import json,csv,statistics
rows=list(csv.DictReader((p/'by_task.csv').open(encoding='utf-8-sig')))
s=json.loads((p/'summary.json').read_text())
a=s['C'];pair=a['pairs']
rows.sort(key=lambda r:(int(r['total']),r['task']))
out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1040 838" width="1040" height="838" role="img" aria-label="Sustained task success for each of fourteen tasks in two interface conditions">','<rect width="1040" height="838" fill="#fff"/>','<g font-family="Helvetica, Arial, sans-serif" fill="#102c46">']
def txt(x,y,t,sz=16,col='#1c334a',weight='400',align='start'):
    out.append(f'<text x="{x}" y="{y}" font-size="{sz}" font-weight="{weight}" text-anchor="{align}" fill="{col}">{t}</text>')
def rect(x,y,w,h,c):out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" rx="3"/>')
teal='#008673';blue='#325ad4';grey='#50657a'
txt(32,36,'GRIPDECK    /    HELD-OUT STUDY     ·     84 MATCHED PAIRS',15,teal,700)
txt(32,78,'Sustained success across manipulation tasks',31,'#132d48',700)
txt(32,110,'One operator, six unseen seeds per task. Each square represents one success, sorted by count within a row.',16,grey)
rect(31,135,978,46,'#ecf2f7')
txt(45,164,'TASK',14,grey,700)
for x,k,col in [(356,'step',blue),(690,'point',teal)]:
 txt(x,164,k.upper()+'     '+str(a[k]['stable'])+' / 84',16,col,700)
for i,r in enumerate(rows):
 y=195+i*38
 if i%2:rect(31,y-4,978,36,'#f6f8fa')
 txt(45,y+19,r['task'],17)
 for x,k,col in [(356,'step',blue),(690,'point',teal)]:
  for j in range(6):rect(x+36*j,y+1,30,21,col if j<int(r[k]) else '#dae2ea')
  txt(x+228,y+18,str(r[k])+'/6',16,col,700)
rect(31,743,978,1,'#d6dee8')
txt(31,770,'Both passed: '+str(pair['both'])+'     Step only: '+str(pair['only_step'])+'     Point only: '+str(pair['only_point'])+'     Neither: '+str(pair['neither']),17,'#192f49',600)
txt(31,804,'Criterion: native success for at least 0.10 s at the command endpoint. Study protocol, not an official leaderboard.',15,grey)
out.append('</g></svg>')
(p/'paired.svg').write_text(''.join(out))
