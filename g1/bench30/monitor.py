import json,sys,time,pathlib
def info():
    groups=[[json.loads(y) for y in x.read_text().splitlines() if y] for x in sorted(pathlib.Path('rounds').glob('*.jsonl'))]
    return [x for x in groups if x]
def show():
    g=info()
    print(time.strftime('%T'), ' | '.join(f"{k[0]['round']} {k[-1].get('result','进行中')} {k[-1].get('count',0)}步" for k in g[-10:]),flush=True)
    for k in g[-2:]:
        print(','.join(e['action'].replace('right_','R.').replace('left_','L.') for e in k[1:]),flush=True)
if __name__=='__main__':
    wait=int(sys.argv[1]) if len(sys.argv)>1 else 0
    start=time.monotonic()
    g=info()
    while time.monotonic()-start<wait and 'result' not in g[-1] and len(info())==len(g) and not info()[-1][-1].get('result'):
        time.sleep(2)
    show()
