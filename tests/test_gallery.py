"""Check the evidence attached to the public gallery against the original traces."""

import json
from pathlib import Path

from gripdeck.run import read_trace

ROOT = Path(__file__).resolve().parents[1]
FILMS = ROOT / "docs" / "films"


def test_trace_map_and_films():
    entries = json.loads((FILMS / "manifest.json").read_text(encoding="utf-8"))
    assert len({entry["name"] for entry in entries}) == len(entries) == 8
    for entry in entries:
        name = entry["name"]
        assert (FILMS / f"{name}.mp4").stat().st_size > 0
        assert (FILMS / f"{name}.jpg").is_file()
        left, right = entry["runs"]
        assert left["start"] == right["start"]
        assert left["task"] == right["task"] and left["seed"] == right["seed"]
        for expected, run in zip(("step", "point"), entry["runs"]):
            trace = read_trace(ROOT / run["path"])
            reset, end = trace[0], trace[-1]
            assert reset["mode"] == expected
            assert reset["task"] == run["task"] and reset["seed"] == run["seed"]
            assert reset.get("episode", 0) == run["id"]
            cut = 7 if name == "fork" and expected == "point" else 0
            assert run["start"] == trace[cut]["digest"]
            assert end["count"] - cut == run["n"]
            assert end["stable"] == run["sustained"]
            assert end["peak"] == run["ever"]


def test_g1_recovery():
    import hashlib

    r = json.loads((ROOT / "g1/bench30/summary.json").read_text(encoding="utf-8"))[-1]
    assert r["id"] == 30 and r["grips"] == 3
    assert hashlib.sha256((FILMS / "g1.mp4").read_bytes()).hexdigest() == r["sha"]
