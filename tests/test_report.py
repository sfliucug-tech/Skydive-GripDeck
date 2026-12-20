import json
from pathlib import Path

import pytest

from gripdeck.report import collect, generate


def test_recorded_pairs(tmp_path):
    root = Path(__file__).parents[1] / "examples"
    pairs, rows = collect(root)
    assert len(pairs) == 14 and len(rows) == 28
    for pair in pairs:
        assert pair["step"]["digest"] == pair["point"]["digest"]
    sources = list(root.glob("pairs/*-FetchPush-v4-*.jsonl"))
    for file in sources:
        (tmp_path / file.name).write_bytes(file.read_bytes())
    generate(tmp_path)
    assert "/*DATA*/" not in (tmp_path / "index.html").read_text()
    bad = tmp_path / sources[0].name
    records = bad.read_text().splitlines()
    first = json.loads(records[0])
    first["digest"] = "invalid"
    records[0] = json.dumps(first)
    bad.write_text("\n".join(records))
    with pytest.raises(ValueError, match="initial states differ"):
        collect(tmp_path)
