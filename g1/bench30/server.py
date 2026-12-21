# Adapted for GripDeck from Shengqian Chen’s Skydive-Humanoid (Apache-2.0).
# Local changes: simulation-only operation and experiment instrumentation. See g1/README.md.
"""Local SIM only. All model/render operations run serially on the main thread."""
import base64, datetime, json, mimetypes, os, re, shutil, sys, webbrowser
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlsplit
from robot_controller import G1AbstractRobotController, ARM_MM, ROLL_DEG
from third_view import ThirdViewRecorder, DIRECTORY
import views

ROOT=Path(__file__).resolve().parent
ADDR=('127.0.0.1',18768)
URL='http://%s:%d'%ADDR
VERSION='G1-SIM-V2'
ASSETS={'/':'index.html','/v2.js':'v2.js','/v2.css':'v2.css'}
def stamp():
    return datetime.datetime.now().astimezone().isoformat(timespec='milliseconds')

def observe(c, pictures):
    state=c.get_status_dict()
    t=state['task']
    stable=t['robot_stable']
    lifted=stable and t['can_lifted'] and not t['tipped'] and not t['can_dropped']
    f,r,o=views.basis(c)
    hands={}
    for key,prefix in [('left','l'),('right','r')]:
        xyz=c.env.data.xpos
        palm,index,thumb=(xyz[getattr(c,'_'+prefix+'_'+x+'_id')] for x in ('palm','idx','thb'))
        # A hand-only reference marker. No object localization or target selection.
        d=.4*palm+.3*index+.3*thumb-o
        wrist=c.state[key+'_wrist_pos']-o
        hands[key]={'contacts':sorted(c._can_contacts(key)), 'preset':state[key+'_gripper'],
            'wrap':key in t['wrapped'],
            'wrist_mm':[round(float(x)*1000) for x in (wrist@r,wrist@f,wrist[2])],
            'point':[round(float(x),2) for x in (320+800*(d@r),200-800*(d@f-.32),200-800*(d[2]+o[2]-.87))]}
    info=dict(version=VERSION,backend='sim',scene=c.scene_name,count=c.action_count,
        mm=c.arm_mm,deg=c.roll_deg,mm_options=ARM_MM,deg_options=ROLL_DEG,warning=c.last_action_warning,
        last=c.last_action_label,move=c.last_move,hands=hands,recording=c.recorder.status(),
        stable=stable,lifted=lifted,tipped=t['tipped'],dropped=t['can_dropped'],placed=t['success'],
        time=round(c.state['time_s'],2),recent=[x['label'] for x in c.history[-5:]])
    if pictures:
        raw={'head':c.render_jpeg('head',640,400,93),'depth':c.render_depth_jpeg(640,400,86),
             'top':views.render(c,'top'),'front':views.render(c,'front')}
        info['images']={k:'data:image/jpeg;base64,'+base64.b64encode(v).decode() for k,v in raw.items()}
    return info

def perform(c,action):
    rec=c.recorder
    if action=='video_start':rec.start()
    elif action=='video_stop':rec.finish()
    elif action in ('reset','scene_drawer','scene_plate'):
        rec.finish(keep_active=True)
        c.execute_action(action)
    else:
        c.on_control_step=rec.sample
        try:c.execute_action(action)
        finally:c.on_control_step=None
    info=observe(c,False)
    # Save the evaluation signal only in the experiment log. It is never sent to the panel.
    event={'at':stamp(),'action':action,**info,'evaluation_z_cm':c._eval_task()['can_height_cm']}
    with (DIRECTORY/'events.jsonl').open('a',encoding='utf-8') as fp:
        print(json.dumps(event,ensure_ascii=False),file=fp)
    return observe(c,True)

class Handler(BaseHTTPRequestHandler):
    def reply(self,payload,kind='application/json',code=200):
        raw=payload if isinstance(payload,bytes) else json.dumps(payload,ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header('Content-Type',kind)
        self.send_header('Content-Length',str(len(raw)))
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Security-Policy',"default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(raw)
    def do_GET(self):
        path=urlsplit(self.path).path
        if path in ASSETS:
            file=ROOT/'static'/ASSETS[path]
            return self.reply(file.read_bytes(),mimetypes.guess_type(file.name)[0]+'; charset=utf-8')
        if path in ('/api/status','/api/state'):
            return self.reply(observe(self.server.controller,path.endswith('state')))
        if re.fullmatch(r'/recordings/G1-(drawer|plate)-[0-9]{8}-[0-9]{6}-[a-f0-9]{6}\.mp4',path):
            fn=DIRECTORY/Path(path).name
            if fn.is_file() and not fn.is_symlink():
                self.send_response(200)
                self.send_header('Content-Type','video/mp4')
                self.send_header('Content-Disposition','attachment; filename='+fn.name)
                self.send_header('Content-Length',str(fn.stat().st_size))
                self.end_headers()
                with fn.open('rb') as fp:shutil.copyfileobj(fp,self.wfile)
                return
        self.send_error(404)
    def do_POST(self):
        if self.path!='/api/action' or self.headers.get('Origin')!=URL or self.headers.get_content_type()!='application/json':
            return self.send_error(403)
        try:
            size=int(self.headers.get('Content-Length','0'))
            if not 0<size<=256:raise ValueError('Invalid size')
            obj=json.loads(self.rfile.read(size))
            action=obj.get('action') if isinstance(obj,dict) else None
            if not isinstance(action,str):raise ValueError('Invalid action')
            self.reply(perform(self.server.controller,action))
        except ValueError as e:self.reply({'error':str(e)},code=400)

if __name__=='__main__':
    os.umask(0o077)
    os.chdir(ROOT)
    DIRECTORY.mkdir(exist_ok=True)
    with HTTPServer(ADDR,Handler) as http:
        c=http.controller=G1AbstractRobotController()
        c.recorder=ThirdViewRecorder()
        try:
            observe(c,True)
            print('SIM V2 ready',URL,flush=True)
            if '--open' in sys.argv:webbrowser.open(URL)
            http.serve_forever()
        except KeyboardInterrupt:pass
        finally:
            c.recorder.finish()
            c.close()
