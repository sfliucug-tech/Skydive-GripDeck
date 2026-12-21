"""Read-only finger contact monitor. Neither target poses nor object names are used."""
import numpy as np
import mujoco

def measure(world,views):
    m,d=world.model,world.data
    if world.fetch:
        groups=[['robot0:l_gripper_finger_link'],['robot0:r_gripper_finger_link']]
    else:
        groups=[['leftpad','leftclaw'],['rightpad','rightclaw']]
    ids=[{m.body(n).id for n in names} for names in groups]
    centres=[d.geom(int(m.body(names[0]).geomadr[0])).xpos.copy() for names in groups]
    force=np.zeros(2)
    for index,c in enumerate(d.contact):
        if c.efc_address<0:continue
        a,b=m.geom_bodyid[c.geom]; fingers=ids[0]|ids[1]
        if (a in fingers)==(b in fingers):continue
        part=a if a in fingers else b
        wrench=np.zeros(6)
        mujoco.mj_contactForce(m,d,index,wrench)
        force[int(part in ids[1])]+=max(0,float(wrench[0]))
    return {'centres':[views.project(x) for x in centres],
            'separation':round(float(np.linalg.norm(centres[0]-centres[1]))*1000,1),
            'touch':(force>.1).tolist(),'normal_n':force.round(2).tolist()}

class ContactHistory:
    def __init__(self):
        self.reset()

    def reset(self):
        self.streak=0
        self.previous=False
        self.had_support=False
        self.lost=False
        self.last_tick=None

    def sample(self,w,views):
        event=measure(w,views)
        if not w.closing or w.locked:
            self.reset()
        if w.steps!=self.last_tick:
            if w.closing and not w.locked:
                two=all(event['touch'])
                self.streak=self.streak+1 if two else 0
                self.had_support |= self.streak>=w.required
                if self.had_support and not two:self.lost=True
                if self.streak>=w.required:self.lost=False
            self.last_tick=w.steps
        return dict(**event,lost=self.lost,continuous_ms=round(self.streak*w.dt*1000))
