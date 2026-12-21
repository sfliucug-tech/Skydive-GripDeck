import os,sys,time,json,math,traceback
from pathlib import Path
from server import *
import numpy as np
import server
server.ADDR=('127.0.0.1',18769)
server.URL='http://127.0.0.1:18769'
settings=json.loads((ROOT/'positions.json').read_text())
rounds=ROOT/'rounds'
block=sys.argv[1]
begin='ABC'.index(block)*10+1
limit=begin+9
server.ROOT=ROOT/'variants'/block
def write(path,entry):
    with path.open('a',encoding='utf8') as fp:
        fp.write(json.dumps(entry,ensure_ascii=False)+'\n')
        fp.flush()
        os.fsync(fp.fileno())
def events(n):
    path=rounds/f'{n:02d}.jsonl'
    return [json.loads(x) for x in path.read_text().splitlines()] if path.exists() else []

class Trial:
    def __init__(self,c):
        self.c=c
        self.index=begin
        self.prev=''
        self.solves=0
        self.done=False
        env=c.env
        self.initial=env.init_qpos.copy()
        self.joint=env.model.jnt_qposadr[env.model.body_jntadr[env.bottle_body_id]]
        self.f,self.r=c._robot_axes_xy()
        self.setup()
    def setup(self):
        c=self.c
        while self.index<=limit:
            history=events(self.index)
            if history and 'result' in history[-1]:
                self.solves+=int(history[-1]['result']=='成功')
                self.index+=1
            else:break
        if self.index>limit:
            self.done=True;self.index=limit
            return
        self.path=rounds/f'{self.index:02d}.jsonl'
        x,y=settings[self.index-1]
        c.env.init_qpos[:]=self.initial
        c.env.init_qpos[self.joint:self.joint+2]+=((x*self.r+y*self.f)/1000)[:2]
        c.arm_mm=40;c.roll_deg=6
        c.reset()
        c.recorder=ThirdViewRecorder()
        assert c.recorder.active
        self.base=float(c.state['bottle_pos'][2])
        self.count=0
        self.duration=[]
        self.frames=0
        if not history:
            write(self.path,dict(round=self.index,block=block,at=stamp(),action='begin',offset=[x,y],base=self.base))
        else:
            for e in history[1:]:
                if e.get('action'):self.play(e['action'],True)
    def good(self):
        c=self.c
        t=c._eval_task()
        return bool(t['can_lifted'] and t['robot_stable'] and not t['tipped'] and not t['can_dropped'] and c.state['bottle_pos'][2]-self.base>=.03)
    def sample(self,c):
        self.frames+=1
        c.recorder.sample(c)
    def play(self,a,replaying=False):
        c=self.c
        d=None
        validation=[]
        if a=='reset':
            if not c.action_count:return
            d='主动结束'
        else:
            if a.startswith(('scene_','video_','step_','anchor_')):raise ValueError('restricted')
            c.on_control_step=self.sample
            try:
                c.execute_action(a)
                if self.good():
                    def inspect(ctrl):
                        self.sample(ctrl)
                        validation.append([self.good(),round(float(ctrl.state['bottle_pos'][2])*1000,2), sorted(ctrl._can_contacts('left')),sorted(ctrl._can_contacts('right'))])
                    c.on_control_step=inspect
                    c._interp_to(c.tgt_pos,c.tgt_quat,c.hand_tgt,steps=25,settle=0)
                    if all(x[0] for x in validation):d='成功'
            finally:c.on_control_step=None
        self.count+=1
        s=observe(c,False)
        if not d:
            if not s['stable']:d='失稳'
            elif s['dropped']:d='掉落'
            elif s['tipped']:d='倾倒'
            elif c.action_count>=32 or self.count>=55:d='达到上限'
        if replaying:return
        e=dict(round=self.index,block=block,at=stamp(),action=a,**s,check=validation,z_mm=round(float(c.state['bottle_pos'][2])*1000,2))
        if d:
            c.recorder.finish()
            name=c.recorder.latest
            if not name:raise RuntimeError(c.recorder.error or 'clip missing')
            dest=DIRECTORY/f'{self.index:02d}.mp4'
            (DIRECTORY/name).replace(dest)
            e.update(result=d,video=dest.name,frames=self.frames)
            self.prev=f'第 {self.index} 轮 · {d}'
        write(self.path,e)
        if d:
            self.solves+=int(d=='成功')
            if self.index==limit:self.done=True
            else:
                self.index+=1
                self.setup()
    def view(self,c,pictures):
        info=observe(c,pictures)
        info['bench']={'index':self.index,'block':block,'max':limit,'done':self.done,'prev':self.prev,'wins':self.solves}
        return info
    def run(self,c,a):
        if not self.done:self.play(a)
        return self.view(c,True)
if __name__=='__main__':
    os.chdir(ROOT)
    os.umask(0o077)
    http=HTTPServer(server.ADDR,Handler)
    c=http.controller=G1AbstractRobotController()
    c.recorder=ThirdViewRecorder()
    trial=Trial(c)
    server.observe=trial.view
    server.perform=trial.run
    print('READY',server.URL,block,flush=True)
    try:http.serve_forever()
    except KeyboardInterrupt:pass
    finally:c.recorder.finish();c.close();http.server_close()
