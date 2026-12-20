"""Camera geometry does not depend on the object, goal or policy."""

import base64
import io

import mujoco as mj
import numpy as np
from PIL import Image

W, H = 640, 448


class Views:
    def __init__(self, w):
        self.w = w
        self.span = 0.92
        self.origin = np.array([0.0, 0.675, 0.21])
        if w.fetch:
            self.span = 0.8
            self.origin = np.array([1.32, 0.75, 0.545])
            if w.task == "FetchSlide-v4":
                self.origin = np.array([1.21, 0.75, 0.53])
                self.span = 1.24
        w.model.vis.global_.offwidth = max(W, w.model.vis.global_.offwidth)
        w.model.vis.global_.offheight = max(H, w.model.vis.global_.offheight)
        self.r = mj.Renderer(w.model, width=W, height=H)

    def project(self, p):
        x, y, z = (p - self.origin) * W / self.span
        return [round(float(i), 2) for i in [W / 2 + x, H / 2 - y, H / 2 - z]]

    def draw(self, plane):
        cam = mj.MjvCamera()
        cam.lookat[:] = self.origin
        cam.distance = self.span * 1.28
        cam.azimuth = 62 if self.w.fetch else 16
        cam.elevation = -30
        self.r.update_scene(self.w.data, camera=cam)
        scene = self.r.scene
        scene.flags[mj.mjtRndFlag.mjRND_REFLECTION] = 0
        scene.flags[mj.mjtRndFlag.mjRND_SHADOW] = 0
        if plane != "iso":
            forward = np.array([0.0, 0.0, -1.0]) if plane == "xy" else np.array([0.0, 1.0, 0.0])
            for eye in scene.camera:
                eye.orthographic = 1
                eye.forward[:] = forward
                eye.up[:] = [0.0, 1.0, 0.0] if plane == "xy" else [0.0, 0.0, 1.0]
                eye.pos[:] = self.origin - forward * 1.25
                eye.frustum_width = 0.0
                eye.frustum_center = 0.0
                eye.frustum_top = self.span * H / W / 2
                eye.frustum_bottom = -eye.frustum_top
                eye.frustum_near = 1.02 if plane == "xy" else 0.9
                eye.frustum_far = 3.25
        return self.r.render()

    def snapshot(self):
        images = {}
        for tag in ("xy", "xz", "iso"):
            buf = io.BytesIO()
            Image.fromarray(self.draw(tag)).save(buf, "JPEG", quality=89)
            images[tag] = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
        goal = self.w.visual_goal()
        return dict(
            images=images,
            mm_px=self.span * 1000 / W,
            cursor=self.project(self.w.tcp()),
            goal=self.project(goal) if goal is not None else None,
        )

    def close(self):
        self.r.close()
