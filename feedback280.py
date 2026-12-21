"""Use the frozen backend and add display-only feedback consistently in both modes."""
import sys,json,runpy
import study280 as base
stage=sys.argv[1]
assert stage in ('B','C')
extra=base.ROOT/'ui'/stage/'sensors.py'
check={s.name:base.checksum(s) for s in [extra,base.Path(__file__)]}
file=base.out/f'feedback-{stage}.json'
if not file.exists():file.write_text(json.dumps(check,indent=2))
assert check==json.loads(file.read_text())
measure=runpy.run_path(str(extra))['measure']

class Feedback(base.Study):
    def state(self):
        s=super().state()
        if not self.done:
            s['instrument']=measure(self.w,self.views)
        return s

base.Study=Feedback
base.run(stage)
