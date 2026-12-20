"""Manifest, paired trials, append-only traces and deterministic prefix replay."""

from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path
from uuid import uuid4

import imageio_ffmpeg
import numpy as np

from .optics import H, Views, W
from .world import CATALOG, MODES, World

PILOT = (
    "reach-v3",
    "FetchReach-v4",
    "button-press-v3",
    "drawer-close-v3",
    "FetchPush-v4",
    "pick-place-v3",
)


def paired(tasks=PILOT, seed=71):
    """Alternate which condition is seen first. Separate repeats by one pass."""
    return [
        {"task": task, "seed": seed + i, "mode": MODES[(i + leg) % 2]}
        for leg in range(2)
        for i, task in enumerate(tasks)
    ]


def read_trace(path):
    return [json.loads(x) for x in Path(path).read_text(encoding="utf-8").splitlines()]


def replay(path, at=None):
    rows = read_trace(path)
    h = rows[0]
    steps = [r for r in rows if r["type"] == "move"]
    n = len(steps) if at is None else at
    if h["mode"] not in MODES or len(steps) > 500:
        raise ValueError("Malformed episode")
    if not 0 <= n <= len(steps):
        raise ValueError("Prefix must be between 0 and the number of recorded moves.")
    w = World(h["task"], h["seed"])
    try:
        if h.get("parent"):
            parent = h["parent"]
            if len(parent["prefix"]) != parent["cut"] or not 0 <= parent["cut"] <= 500:
                raise ValueError("Invalid fork prefix")
            for command in parent["prefix"]:
                w.move(command, parent["mode"])
        if w.fingerprint() != h["digest"]:
            raise ValueError("Reset mismatch")
        for i, row in enumerate(steps[:n], 1):
            actual = w.move(row["command"], h["mode"])
            if any(actual[k] != row[k] for k in ("native", "digest", "step", "stable", "peak")):
                raise ValueError(f"Replay diverged at command {i}")
        if at is None:
            result = rows[-1]
            if result["type"] != "end" or any(
                result[k] != v
                for k, v in dict(
                    peak=w.peak,
                    stable=w.stable,
                    last=w.last,
                    count=n,
                    steps=w.steps,
                    task=w.task,
                    seed=w.seed,
                    mode=h["mode"],
                ).items()
            ):
                raise ValueError("Missing or inconsistent end record")
        return w, h, n
    except Exception:
        w.close()
        raise


def stamp():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


class Session:
    def __init__(self, folder, plan, actor="human", budget=18, experiment=False, branch=None):
        self.folder = Path(folder)
        self.folder.mkdir(parents=True, exist_ok=True)
        self.actor = actor
        self.budget = budget
        self.experiment = experiment
        self.branch = branch
        self.plan = plan
        self.index = 0
        self.results = []
        self.writer = None
        self.w = self.views = None
        self.rev = uuid4().hex
        self.done = False
        self.open()

    def log(self, kind, **fields):
        with self.path.open("a", encoding="utf-8") as f:
            print(json.dumps({"type": kind, "at": stamp(), **fields}, ensure_ascii=False), file=f)

    def open(self):
        cfg = self.plan[self.index]
        self.mode = cfg["mode"]
        parent = None
        if self.branch:
            source, cut = self.branch
            self.w, h, n = replay(source, cut)
            if self.w.end or self.w.stable:
                self.w.close()
                raise ValueError("Select a prefix before the episode ended.")
            parent = {
                "id": h["id"],
                "cut": n,
                "mode": h["mode"],
                "prefix": [r["command"] for r in read_trace(source) if r["type"] == "move"][:n],
            }
            self.branch = None
        else:
            self.w = World(cfg["task"], cfg["seed"])
        self.views = Views(self.w)
        self.ident = f"{self.index + 1:02d}-{self.w.task}-{self.mode}-{uuid4().hex[:6]}"
        self.path = self.folder / (self.ident + ".jsonl")
        self.history = []
        self.video_error = None
        self.video = self.path.with_suffix(".mp4")
        self.log(
            "reset",
            id=self.ident,
            **cfg,
            actor=self.actor,
            budget=self.budget,
            digest=self.w.fingerprint(),
            parent=parent,
            packages={
                n: version(n)
                for n in ("gymnasium", "metaworld", "gymnasium-robotics", "mujoco", "numpy")
            },
        )
        self.rev = uuid4().hex
        self.started = time.monotonic()

    def render_frame(self, w):
        if self.video_error:
            return
        if self.writer is None:
            try:
                self.writer = imageio_ffmpeg.write_frames(
                    str(self.video),
                    (W, H),
                    fps=20,
                    codec="libx264",
                    quality=7,
                    output_params=["-threads", "2", "-movflags", "+faststart"],
                )
                self.writer.send(None)
            except Exception as e:
                self.video_error = str(e)
                self.writer = None
                return
        if (w.steps % (1 if w.fetch else 3)) == 0 or w.steps == 1 or w.stable or w.end:
            try:
                self.writer.send(np.ascontiguousarray(self.views.draw("iso")))
            except Exception as e:
                self.video_error = str(e)

    def finish(self, reason):
        if self.writer is not None:
            self.writer.close()
            self.writer = None
        w = self.w
        if w is None:
            return
        item = dict(
            id=self.ident,
            reason=reason,
            task=w.task,
            mode=self.mode,
            seed=w.seed,
            actor=self.actor,
            count=len(self.history),
            steps=w.steps,
            peak=w.peak,
            stable=w.stable,
            last=w.last,
            elapsed=round(time.monotonic() - self.started, 2),
            clip=self.video.name if self.video.exists() and not self.video_error else None,
        )
        self.log("end", **item, video_error=self.video_error)
        self.results.append(item)
        print(json.dumps(item), flush=True)
        (self.folder / "results.json").write_text(
            json.dumps(self.results, indent=2), encoding="utf-8"
        )
        self.freeze = self.state()
        self.views.close()
        w.close()
        self.w = self.views = None
        self.rev = uuid4().hex
        self.done = True

    def new(self, task, mode, seed):
        if (
            self.experiment
            or task not in CATALOG
            or mode not in MODES
            or type(seed) is not int
            or not 0 <= seed < 2**31
        ):
            raise ValueError("Invalid or locked task")
        self.finish("changed")
        self.plan = [dict(task=task, mode=mode, seed=seed)]
        self.index = 0
        self.done = False
        self.open()

    def act(self, msg):
        if not isinstance(msg, dict) or msg.get("revision") != self.rev:
            raise ValueError("Outdated panel. Refresh before moving.")
        a = msg.get("action")
        if not isinstance(a, dict) or not isinstance(a.get("op"), str):
            raise ValueError("Invalid control")
        if a["op"] == "new":
            self.new(a["task"], a["mode"], a["seed"])
        elif self.done:
            raise ValueError("Episode complete")
        else:
            reason = None
            if a["op"] == "end":
                reason = "ended"
            else:
                if a["op"] in ("open", "close") and self.w.locked:
                    raise ValueError("Fixed fingers")
                event = self.w.move(a, self.mode, self.render_frame)
                self.log("move", **event)
                self.history.append(event)
                self.rev = uuid4().hex
                if self.w.stable:
                    reason = "stable"
                elif self.w.end:
                    reason = "horizon"
                elif len(self.history) >= self.budget:
                    reason = "budget"
            if reason:
                self.finish(reason)
                if self.index + 1 < len(self.plan):
                    self.index += 1
                    self.done = False
                    self.open()
        return self.state()

    def state(self):
        w = self.w
        if self.done:
            return dict(self.freeze, done=True, revision=self.rev)
        last = self.history[-1] if self.history else {}
        prev = self.results[-1] if self.results else None
        return dict(
            backend="sim",
            revision=self.rev,
            robot=w.robot,
            task=w.task,
            seed=w.seed,
            catalog={k: vars(v) for k, v in CATALOG.items()},
            mode=self.mode,
            done=False,
            peak=w.peak,
            stable=w.stable,
            limit=w.limit,
            ticks=w.steps,
            claw="fixed" if w.locked else "closed" if w.closing else "open",
            budget=self.budget,
            count=len(self.history),
            locked=self.experiment,
            number=self.index + 1,
            total=len(self.plan),
            wins=sum(x["stable"] for x in self.results),
            previous=prev and {"stable": prev["stable"], "peak": prev["peak"]},
            recent=[e["command"] for e in self.history[-5:]],
            request=last.get("target_mm"),
            actual=last.get("actual_mm"),
            **self.views.snapshot(),
        )
