"""Render labeled, side-by-side videos directly from checked GripDeck traces.

Run in the repository root with GripDeck installed. No operator or network needed.
"""

import json
import math
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from gripdeck.optics import Views
from gripdeck.run import read_trace, replay

OUT = Path("docs/films")
FF = imageio_ffmpeg.get_ffmpeg_exe()
FPS = 24
BLUE, TEAL = "#a5baff", "#6ce5ca"
INK, MUTED, GOLD = "#0b1522", "#adc0d1", "#ffc171"

# Key, Step, Point, short title, caption
REELS = [
    ("transfer", 158, 144, "The transfer", "Both grippers lift the object. Only one delivers it."),
    ("hinge", 175, 189, "Around the hinge", "The handle follows an arc as the door swings open."),
    (
        "push",
        170,
        184,
        "Beating the clock",
        "Point reaches the target too late to verify persistence.",
    ),
    (
        "button",
        127,
        113,
        "Press and hold",
        "One hand touches the target. The other sustains the press.",
    ),
    (
        "lift",
        138,
        124,
        "Two ways to lift",
        "Both reach the goal. The contact diagnostics tell a different story.",
    ),
    (
        "drawer",
        116,
        130,
        "Pull the drawer",
        "Compare the number of commands needed to open the same drawer.",
    ),
    (
        "slide",
        206,
        220,
        "A fleeting success",
        "Step passes. In a separate continuation, the puck exits 40 ms later.",
    ),
    ("fork", 0, 0, "A second chance", "Same state after command 7. Only the continuation changes."),
]


@lru_cache(None)
def font(size, weight):
    fonts = Path("/System/Library/Fonts")
    if (fonts / "HelveticaNeue.ttc").exists():
        if weight == "mono":
            return ImageFont.truetype(str(fonts / "Menlo.ttc"), size)
        return ImageFont.truetype(
            str(fonts / "HelveticaNeue.ttc"), size, index=1 if weight == "bold" else 0
        )
    return ImageFont.truetype(
        {"mono": "DejaVuSansMono.ttf", "bold": "DejaVuSans-Bold.ttf"}.get(weight, "DejaVuSans.ttf"),
        size,
    )


def text(d, x, y, s, n=20, c="white", weight="regular", anchor="lm"):
    d.text((x, y), s, font=font(n, weight), fill=c, anchor=anchor)


def command(c):
    name = c["op"]
    if name in ("xy", "xz"):
        return name.upper() + "  " + ", ".join(f"{x:+d}" for x in c["mm"]) + " mm"
    return name.upper() + (f"  {c['mm']} mm" if "mm" in c else "")


def getfile(i, step):
    if i:
        return Path("study") / json.loads(Path(f"study/checked/{i:03d}.json").read_text())["log"]
    return next(
        Path("examples/branch" if step else "examples/pairs").glob(
            "*.jsonl" if step else "11-FetchPush*.jsonl"
        )
    )


def simulate(i, step):
    path = getfile(i, step)
    rows = read_trace(path)
    cut = 7 if i == 0 and not step else 0
    w, h, _ = replay(path, cut)
    v = Views(w)
    start = w.fingerprint()
    moves = [e for e in rows if e["type"] == "move"][cut:]
    frames = [(0, w.steps, "START", v.draw("iso").copy())]
    try:
        for ix, e in enumerate(moves, 1):

            def capture(sim):
                frames.append((ix, sim.steps, command(e["command"]), v.draw("iso").copy()))

            out = w.move(e["command"], h["mode"], capture)
            assert out["digest"] == e["digest"] and out["native"] == e["native"]
        assert w.stable == rows[-1]["stable"] and w.peak == rows[-1]["peak"]
        return dict(
            frames=frames,
            dt=w.dt,
            task=h["task"],
            seed=h["seed"],
            start=start,
            n=len(moves),
            path=str(path),
            sustained=w.stable,
            ever=w.peak,
            id=i,
        )
    finally:
        v.close()
        w.close()


def panel(d, canvas, x, side, run, t):
    color = BLUE if side == 0 else TEAL
    frames = run["frames"]
    idx = min(len(frames) - 1, int(t / run["dt"]))
    count, tick, cmd, pixels = frames[idx]
    done = idx == len(frames) - 1
    name = ["STEP", "POINT"][side]
    d.rounded_rectangle((x, 136, x + 640, 757), 18, fill="#152638")
    text(d, x + 20, 172, name, 27, color, "bold")
    text(
        d,
        x + 160,
        172,
        f"#{run['id']:03d}" if run["id"] else ("BRANCH" if side == 0 else "PARENT"),
        18,
        MUTED,
        "mono",
    )
    tag = "IN MOTION" if count else "READY"
    tone = "#dbe4ed"
    if done:
        tag = "SUSTAINED" if run["sustained"] else "TRANSIENT" if run["ever"] else "MISSED"
        tone = TEAL if run["sustained"] else GOLD
    text(d, x + 618, 172, tag, 19, tone, "bold", "rm")
    canvas.paste(Image.fromarray(pixels), (x, 206))
    text(d, x + 20, 684, f"{count:02d} / {run['n']:02d}", 19, color, "mono")
    text(d, x + 157, 684, cmd if not done else f"{run['n']} commands", 21, "white", "bold")
    text(d, x + 620, 684, f"STEP {tick:03d}", 16, MUTED, "mono", "rm")
    for j in range(run["n"]):
        offset = 600 / run["n"]
        d.rounded_rectangle(
            (x + 20 + offset * j, 719, x + 20 + offset * (j + 1) - 4, 727),
            3,
            fill=color if j < count else "#395069",
        )


def make(spec):
    name, a, b, title, caption = spec
    runs = [simulate(a, True), simulate(b, False)]
    assert runs[0]["start"] == runs[1]["start"]
    seconds = max((len(r["frames"]) - 1) * r["dt"] for r in runs)
    length = max(5.5, seconds * 2.8)
    out = OUT / f"{name}.mp4"
    writer = imageio_ffmpeg.write_frames(
        str(out),
        (1360, 832),
        fps=FPS,
        codec="libx264",
        quality=8,
        output_params=["-threads", "3", "-movflags", "+faststart", "-preset", "veryfast"],
    )
    writer.send(None)
    try:
        base = Image.new("RGB", (1360, 832), INK)
        d = ImageDraw.Draw(base)
        text(
            d,
            28,
            38,
            "GRIPDECK   /   " + ("DECISION FORK" if not a else "MATCHED PAIR"),
            19,
            TEAL,
            "mono",
        )
        text(d, 28, 91, title, 42, "white", "bold")
        text(
            d,
            1330,
            40,
            runs[0]["task"] + "   /   SEED " + str(runs[0]["seed"]),
            19,
            MUTED,
            "mono",
            "rm",
        )
        text(d, 1330, 91, "SKYDIVE    +    MUJOCO", 18, "#e4ebf1", "mono", "rm")
        text(d, 28, 793, caption, 22, "#f0f6ff", "medium")
        text(d, 1330, 793, "SLOWED SIMULATION REPLAY", 16, MUTED, "mono", "rm")
        for frame in range(math.ceil((length + 2.1) * FPS)):
            t = max(frame / FPS - 0.55, 0) * seconds / length
            canvas = base.copy()
            d = ImageDraw.Draw(canvas)
            for k, run in enumerate(runs):
                panel(d, canvas, 27 + k * 665, k, run, t)
            writer.send(np.asarray(canvas).tobytes())
    finally:
        writer.close()
    for ext, options in [
        (
            "jpg",
            [
                "-ss",
                str(round(0.52 * length, 2)),
                "-i",
                str(out),
                "-frames:v",
                "1",
                "-vf",
                "scale=900:-2",
                "-q:v",
                "3",
            ],
        )
    ]:
        subprocess.run(
            [FF, "-y", "-loglevel", "error", *options, str(OUT / f"{name}.{ext}")], check=True
        )
    if name in ("transfer", "hinge", "button", "fork"):
        size = 840 if name == "transfer" else 510
        filt = f"fps=9,scale={size}:-2:flags=lanczos,split[a][b];[a]palettegen=max_colors=150[p];[b][p]paletteuse=dither=bayer:bayer_scale=4"
        subprocess.run(
            [FF, "-y", "-loglevel", "error", "-i", str(out), "-vf", filt, str(OUT / f"{name}.gif")],
            check=True,
        )
    return {
        "name": name,
        "title": title,
        "caption": caption,
        "seconds": round(length + 2.1, 1),
        "runs": [{k: v for k, v in r.items() if k not in ("frames", "dt")} for r in runs],
    }


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    selection = [s for s in REELS if len(sys.argv) == 1 or s[0] in sys.argv[1:]]
    meta = []
    for spec in selection:
        print(spec[0], flush=True)
        meta.append(make(spec))
    if len(meta) == len(REELS):
        (OUT / "manifest.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf8")
