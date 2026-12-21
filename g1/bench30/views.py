"""Two simulation-only calibrated cameras fixed to the robot's workspace, independent of objects."""
import io,math
import mujoco
import numpy as np
from PIL import Image

def basis(c):
    f,r=c._robot_axes_xy()
    return f,r,c.tgt_pos[0]

def render(c,view):
    f,r,o=basis(c)
    center=o+f*.32
    center[2]=.87
    z=np.array([0.,0.,1.])
    axis,vertical=(-z,f) if view=="top" else (f,z)
    gl=c.env._ensure_renderer(640,400)
    gl.disable_depth_rendering()
    cam=mujoco.MjvCamera()
    cam.lookat[:]=center
    cam.distance=1.
    cam.orthographic=1
    gl.update_scene(c.env.data,camera=cam)
    for eye in gl.scene.camera:
        eye.orthographic=1
        eye.forward[:]=axis
        eye.up[:]=vertical
        eye.pos[:]=center-axis
        eye.frustum_center=0
        eye.frustum_top=.25
        eye.frustum_bottom=-.25
        eye.frustum_width=0
        eye.frustum_near=.1 if view=="top" else .77
        eye.frustum_far=3.
    gl.scene.flags[mujoco.mjtRndFlag.mjRND_SHADOW]=0
    gl.scene.flags[mujoco.mjtRndFlag.mjRND_REFLECTION]=0
    gl.scene.flags[mujoco.mjtRndFlag.mjRND_SKYBOX]=0
    gl.scene.flags[mujoco.mjtRndFlag.mjRND_FOG]=0
    im=Image.fromarray(gl.render())
    buf=io.BytesIO()
    im.save(buf,format='JPEG',quality=91)
    return buf.getvalue()
