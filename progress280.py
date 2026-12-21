"""Progress using only completed and independently replayed records."""
from pathlib import Path
import json, time, sys
from watch import p
def refresh():
    rows=[json.loads(x.read_text()) for x in sorted((p/'checked').glob('*.json'))]
    manifest=json.loads((p/'manifest.json').read_text())
    html=(p.parent/'dashboard.html').read_text().replace('@@ROWS@@',json.dumps(rows,ensure_ascii=False)).replace('@@PLAN@@',json.dumps(manifest)).replace('@@TIME@@',time.strftime('%Y-%m-%d %H:%M:%S')).replace('@@UPDATE@@','' if len(rows)==280 else '<meta http-equiv="refresh" content="45">')
    tmp=p/'progress.tmp'
    tmp.write_text(html)
    tmp.replace(p/'index.html')
    return len(rows)
if __name__=='__main__':
    while refresh()<280 and '--follow' in sys.argv:time.sleep(15)
