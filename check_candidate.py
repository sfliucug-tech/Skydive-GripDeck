"""Post-hoc engineering check on recorded actions, with no new agent decisions."""
from analysis280 import dataset,write_csv,p
from gripdeck.world import World
from gripdeck.optics import Views
from gripdeck.run import read_trace
from candidate import ContactHistory
def verify(r):
    w=World(r['task'],r['seed'])
    v=Views(w);h=ContactHistory();signals=[]
    def take(w):
        s=h.sample(w,v)
        signals.append((w.steps,s['lost'],s['continuous_ms']))
    alerts=[]
    try:
        for i,ev in enumerate(read_trace(p/r['log'])[1:-1],1):
            diff=w.move(ev['command'],r['mode'],take)
            assert ev['digest']==diff['digest']
            if h.lost:alerts.append(i)
    finally:
        v.close();w.close()
    return dict(episode=r['episode'],task=r['task'],mode=r['mode'],stable=r['stable'],alert_commands=','.join(map(str,alerts)),max_ms=max((s[2] for s in signals),default=0))
if __name__=='__main__':
    data=[verify(r) for r in dataset() if r['lifted'] is not None]
    write_csv(p/'candidate-offline.csv',data)
    print('Alerts visible at command boundaries',[(r['episode'],r['alert_commands']) for r in data if r['alert_commands']])
