from pathlib import Path
from collections import Counter
import math, json
from analysis280 import boot, exact, pairs

def test_balanced():
    plan=json.loads(Path('study/manifest.json').read_text())
    assert len(plan)==280
    assert [r['episode'] for r in plan]==list(range(1,281))
    assert Counter(r['stage'] for r in plan)==dict(A=56,B=56,C=168)
    assert len({r['task'] for r in plan})==14
    for task in set(r['task'] for r in plan):
        f=[r for r in plan if r['task']==task]
        assert {r['mode'] for r in f}=={'step','point'}
        assert len(set(r['seed'] for r in f))==10
        for stage in 'ABC':
            r=[x for x in f if x['stage']==stage and x['leg']==1]
            assert sum(x['mode']=='step' for x in r)*2==len(r)
        assert all({x['mode'] for x in f if x['seed']==s}=={'step','point'} for s in {x['seed'] for x in f})

def test_exact():
    assert exact(1,0)==exact(0,0)==1
    assert exact(0,6)==.03125
    assert math.isclose(exact(1,9),22/1024)

def test_group_interval():
    data=[dict(task=t,delta=0.5) for t in 'abc' for _ in range(3)]
    assert boot(data,n=100)==[.5,.5]

def test_productive_order():
    a=dict(stage='A',task='dummy',episode=2,mode='point',leg=2,stable=True,count=4,steps=10,lifted=None,point_actions=4,digest='demo',seed=11,group=1)
    b=dict(a,episode=1,mode='step',leg=1,stable=False,count=8)
    z=pairs([a,b])[0]
    assert z['first']=='step' and z['delta']==1 and z['first_delta']==1 and z['commands_delta']==-4
    assert pairs([b])==[]
    import pytest
    with pytest.raises(AssertionError):pairs([a,dict(b,digest='invalid')])
