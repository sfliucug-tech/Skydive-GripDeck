"""The motion adapter takes only signed vectors and claw state, never object poses."""

import hashlib
import math
from dataclasses import dataclass

import gymnasium as gym
import gymnasium_robotics  # noqa: F401  register Fetch v4
import metaworld
import numpy as np


@dataclass(frozen=True)
class Spec:
    title: str
    title_zh: str
    family: str
    marker: bool = False


CATALOG = {
    "reach-v3": Spec("Move the gripper to the goal", "夹爪中心到达目标", "Reach", True),
    "FetchReach-v4": Spec("Move the gripper to the goal", "夹爪中心到达目标", "Reach", True),
    "button-press-v3": Spec("Press the front button", "按下正面按钮", "Press"),
    "button-press-topdown-v3": Spec("Press the top button", "按下顶部按钮", "Press"),
    "coffee-button-v3": Spec("Press the coffee machine button", "按下咖啡机按钮", "Press"),
    "drawer-close-v3": Spec("Close the drawer", "关上抽屉", "Articulation"),
    "drawer-open-v3": Spec("Open the drawer", "拉开抽屉", "Articulation"),
    "window-open-v3": Spec("Slide the window open", "滑动打开窗户", "Articulation"),
    "door-open-v3": Spec("Open the hinged door", "打开铰链门", "Articulation"),
    "push-v3": Spec("Push the puck to the goal", "将圆块推至目标", "Push", True),
    "FetchPush-v4": Spec("Push the block to the goal", "将方块推至目标", "Push", True),
    "FetchSlide-v4": Spec("Slide the puck to the goal", "将圆块滑至目标", "Slide", True),
    "pick-place-v3": Spec("Move the object to the goal", "将物体搬至目标", "Transport", True),
    "FetchPickAndPlace-v4": Spec("Move the block to the goal", "将方块搬至目标", "Transport", True),
}
MODES = ("step", "point")
DIRECTIONS = {
    "left": (-1, 0, 0),
    "right": (1, 0, 0),
    "back": (0, -1, 0),
    "forward": (0, 1, 0),
    "up": (0, 0, 1),
    "down": (0, 0, -1),
}
STEPS = (5, 10, 20, 40, 80, 120)


def action_vector(action, mode):
    """Validate screen commands, expressed in metres in the camera-aligned frame."""
    name = action.get("op")
    if name in DIRECTIONS:
        mm = action.get("mm")
        if type(mm) is not int or mm not in STEPS:
            raise ValueError("Invalid displacement")
        return np.array(DIRECTIONS[name]) * mm / 1000
    if name in ("open", "close", "hold"):
        return np.zeros(3)
    if mode == "point" and name in ("xy", "xz"):
        v = np.array(action["mm"], dtype=float)
        if v.shape != (2,) or not np.isfinite(v).all() or np.linalg.norm(v) > 121:
            raise ValueError("Endpoint out of range")
        return np.array([v[0], v[1] if name == "xy" else 0, v[1] if name == "xz" else 0]) / 1000
    raise ValueError("Unknown control")


class World:
    def __init__(self, task, seed):
        self.spec = CATALOG[task]
        self.task = task
        self.seed = seed
        self.fetch = task.startswith("Fetch")
        if self.fetch:
            self.env = gym.make(task)
            self.limit = self.env.spec.max_episode_steps
        else:
            cls = metaworld.ALL_V3_ENVIRONMENTS_GOAL_OBSERVABLE[task + "-goal-observable"]
            self.env = cls(seed=seed)
            self.limit = self.env.max_path_length
        self.base = self.env.unwrapped
        self.model, self.data = self.base.model, self.base.data
        self.obs, _ = self.env.reset(seed=seed)
        self.robot = "Fetch" if self.fetch else "Sawyer"
        self.locked = self.fetch and self.base.block_gripper
        self.closing = self.locked
        self.steps = 0
        self.peak = False
        self.end = False
        self.run = 0
        self.last = False
        self.dt = float(self.base.dt)
        self.required = math.ceil(0.10 / self.dt)
        self.ticks = []
        if self.fetch:
            self.base._render_callback()

    def tcp(self):
        return (self.data.site("robot0:grip").xpos if self.fetch else self.base.tcp_center).copy()

    def visual_goal(self):
        # The task's desired goal is available to both UIs. Never use achieved_goal.
        if self.spec.marker:
            return (self.obs["desired_goal"] if self.fetch else self.obs[-3:]).copy()

    def fingerprint(self):
        h = hashlib.sha256()
        for part in [
            self.data.qpos,
            self.data.qvel,
            self.data.mocap_pos,
            self.data.mocap_quat,
            self.data.ctrl,
            self.obs["desired_goal"] if self.fetch else self.obs[-3:],
        ]:
            h.update(np.asarray(part, dtype="<f8").round(8).tobytes())
        return h.hexdigest()

    def _tick(self, xyz):
        claw = 1.0 if self.closing else -1.0
        u = np.array([*xyz, -claw if self.fetch else claw], np.float32)
        self.obs, _, terminated, truncated, info = self.env.step(u)
        self.steps += 1
        self.last = bool(info["is_success" if self.fetch else "success"])
        self.run = self.run + 1 if self.last else 0
        self.peak |= self.last
        self.end = bool(terminated or truncated or self.steps >= self.limit)
        self.ticks.append([*map(float, u), int(self.last)])

    @property
    def stable(self):
        return self.run >= self.required

    def move(self, action, mode, frame=None):
        if self.end:
            raise ValueError("Native horizon exhausted")
        delta = action_vector(action, mode)
        before = self.tcp()
        op = action["op"]
        if op in ("open", "close"):
            if self.locked:
                raise ValueError("Gripper is fixed")
            self.closing = op == "close"
        n = max(1, math.ceil(np.max(np.abs(delta)) / (0.05 if self.fetch else 0.01) - 1e-8))
        if op in ("close", "open", "hold"):
            n = 3 if self.fetch else 18
        settle = (0 if op in ("hold", "open", "close") else 1) if self.fetch else 6
        self.ticks = []
        for i in range(n + settle):
            if self.end:
                break
            if self.fetch:
                # Fetch delta is relative to current gripper. No pose is read other than TCP.
                v = (
                    np.clip((before + delta - self.tcp()) / 0.05, -1, 1)
                    if op not in ("hold", "open", "close")
                    else np.zeros(3)
                )
            else:
                v = np.clip(delta / (0.01 * n), -1, 1) if i < n else np.zeros(3)
            self._tick(v)
            if frame:
                frame(self)
        # A successful endpoint gets a no-translation verification tail inside the native horizon.
        if self.last and not self.stable and not self.end:
            for _ in range(self.required - self.run):
                self._tick(np.zeros(3))
                if frame:
                    frame(self)
                if not self.last or self.end:
                    break
        return {
            "command": action,
            "target_mm": (delta * 1000).round(2).tolist(),
            "actual_mm": ((self.tcp() - before) * 1000).round(2).tolist(),
            "native": self.ticks,
            "digest": self.fingerprint(),
            "stable": self.stable,
            "peak": self.peak,
            "last": self.last,
            "step": self.steps,
        }

    def close(self):
        self.env.close()
