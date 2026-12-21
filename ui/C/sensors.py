"""Passive tool-only sensors. No object IDs, poses, control or scoring changes."""
import numpy as np

def measure(world,views):
    model,data=world.model,world.data
    ids=[model.body(body).id for body in (
            ('robot0:l_gripper_finger_link','robot0:r_gripper_finger_link') if world.fetch
            else ('leftpad','rightpad'))]
    sides=[{ids[0]},{ids[1]}]
    if not world.fetch:
        sides[0].add(model.body('leftclaw').id)
        sides[1].add(model.body('rightclaw').id)
    centres=[data.geom(int(model.body(i).geomadr[0])).xpos.copy() for i in ids]
    contact=[False,False]
    for collision in data.contact:
        if collision.dist>0:continue
        a,b=model.geom_bodyid[collision.geom]
        for j,part in enumerate(sides):
            if (a in part and b not in sides[0]|sides[1]) or (b in part and a not in sides[0]|sides[1]):
                contact[j]=True
    return {'centres':[views.project(x) for x in centres],
            'separation':round(float(np.linalg.norm(centres[0]-centres[1]))*1000,1),
            'touch':contact}
