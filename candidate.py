"""Independent post-study sandbox. Never appends to study/runs or modifies controls."""
from pathlib import Path
import runpy
import gripdeck.__main__ as app
from gripdeck.run import Session
root=Path(__file__).resolve().parent
ContactHistory=runpy.run_path(str(root/'ui/D/sensors.py'))['ContactHistory']
class Sandbox(Session):
    def open(self):
        self.history_sensor=ContactHistory()
        super().open()
    def render_frame(self,w):
        self.history_sensor.sample(w,self.views)
        super().render_frame(w)
    def state(self):
        response=super().state()
        if not self.done:response['instrument']=self.history_sensor.sample(self.w,self.views)
        return response
    def new(self,task,mode,seed):
        super().new(task,mode,seed)

if __name__=='__main__':
    app.WEB=root/'ui/D/web'
    app.Session=Sandbox
    app.main()
