"""Exercise both camera axes on all native models, without driving an evaluation."""
from gripdeck.world import CATALOG,World
from gripdeck.optics import Views
import runpy,sys
s=runpy.run_path('ui/'+sys.argv[1]+'/sensors.py')['measure']
for name in CATALOG:
    w=World(name,11)
    v=Views(w)
    before=w.fingerprint()
    d=s(w,v)
    assert len(d["touch"])==2 and d['separation']>=0 and w.fingerprint()==before
    print(name,d['separation'],d['touch'])
    v.close()
    w.close()
