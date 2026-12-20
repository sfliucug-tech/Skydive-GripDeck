import json

import numpy as np
import pytest

from gripdeck.run import Session, paired, replay
from gripdeck.world import CATALOG, World, action_vector


@pytest.mark.parametrize("task", CATALOG)
def test_seed_and_first_transition(task):
    def run():
        w = World(task, 12)
        try:
            start = w.fingerprint()
            result = w.move({"op": "up", "mm": 20}, "step")
            assert all(-1 <= u <= 1 for tick in result["native"] for u in tick[:4])
            assert result["step"] == len(result["native"])
            return start, result
        finally:
            w.close()

    assert run() == run()


def test_counterbalance():
    plan = paired()
    assert len(plan) == 12
    for first, second in zip(plan[:6], plan[6:]):
        assert first["task"] == second["task"] and first["seed"] == second["seed"]
        assert {first["mode"], second["mode"]} == {"point", "step"}
    assert sum(row["mode"] == "point" for row in plan[:6]) == 3


@pytest.mark.parametrize(
    "a",
    [{"op": "xy", "mm": [30, 20]}, {"op": "up", "mm": -3}, {"op": "load"}, {"op": "grasp_object"}],
)
def test_no_unlisted_actions(a):
    with pytest.raises(ValueError):
        action_vector(a, "step")


def test_projected_control():
    assert np.allclose(action_vector({"op": "xz", "mm": [80, -40]}, "point"), [0.08, 0, -0.04])
    with pytest.raises(ValueError):
        action_vector({"op": "xy", "mm": [np.nan, 100]}, "point")
    with pytest.raises(ValueError):
        action_vector({"op": "xy", "mm": [110, 110]}, "point")


def test_session_replay_and_fork(tmp_path):
    fixture = dict(task="FetchReach-v4", seed=12, mode="point")
    s = Session(tmp_path / "source", [fixture], budget=2, experiment=True)
    original = s.state()
    assert set(original["images"]) == {"xy", "xz", "iso"}
    assert not {"object_pos", "qpos", "achieved_goal", "reward"} & original.keys()

    def act(s, op, **kw):
        return s.act(dict(revision=s.rev, action=dict(op=op, **kw)))

    with pytest.raises(ValueError):
        act(s, "new", **fixture)
    act(s, "xy", mm=[10, 2])
    expected = s.w.fingerprint()
    with pytest.raises(ValueError):
        s.act(dict(revision=original["revision"], action=dict(op="hold")))
    act(s, "hold")
    assert s.done and s.video.exists()
    w, _, n = replay(s.path)
    assert n == 2
    w.close()
    fork = Session(tmp_path / "branch", [dict(fixture, mode="step")], branch=(s.path, 1))
    assert fork.w.fingerprint() == expected
    act(fork, "down", mm=5)
    fork.finish("test")
    w, h, n = replay(fork.path)
    assert h["parent"]["cut"] == 1 and n == 1
    w.close()
    records = [json.loads(x) for x in s.path.read_text().splitlines()]
    records[1]["native"][0][0] += 0.1
    corrupt = tmp_path / "corrupt.jsonl"
    corrupt.write_text("\n".join(json.dumps(x) for x in records))
    with pytest.raises(ValueError, match="diverged"):
        replay(corrupt)
