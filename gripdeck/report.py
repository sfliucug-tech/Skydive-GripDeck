"""Generate an offline, two-column intervention viewer from paired traces."""

import argparse
import csv
import json
from pathlib import Path

from .run import read_trace
from .world import CATALOG


def collect(root):
    pairs = {}
    rows = []
    for f in sorted(root.rglob("*.jsonl")):
        trace = read_trace(f)
        if not trace or trace[0].get("type") != "reset" or trace[-1].get("type") != "end":
            continue
        h = trace[0]
        if h.get("parent"):
            continue
        end = trace[-1]
        key = (h["task"], h["seed"])
        pair = pairs.setdefault(key, dict(task=key[0], title=CATALOG[key[0]].title_zh, seed=key[1]))
        if h["mode"] in pair:
            raise ValueError(f"Duplicate {key}/{h['mode']}. Supply one study folder.")
        log = f.relative_to(root)
        clip = f.with_suffix(".mp4")
        moves = [
            dict(
                command=s["command"],
                step=s["step"],
                actual=s["actual_mm"],
                peak=s["peak"],
                stable=s["stable"],
                flags=[x[-1] for x in s["native"]],
            )
            for s in trace[1:-1]
            if s["type"] == "move"
        ]
        result = {
            k: end[k]
            for k in (
                "task",
                "mode",
                "seed",
                "actor",
                "peak",
                "last",
                "stable",
                "count",
                "steps",
                "reason",
            )
        }
        rows.append(result)
        pair[h["mode"]] = dict(
            **result,
            digest=h["digest"],
            log=str(log),
            clip=str(clip.relative_to(root)) if clip.exists() and end.get("clip") else None,
            moves=moves,
        )
    if not pairs:
        raise ValueError("No complete episodes found")
    for pair in pairs.values():
        if "step" in pair and "point" in pair and pair["step"]["digest"] != pair["point"]["digest"]:
            raise ValueError("The initial states differ. Cannot pair these episodes.")
    return list(pairs.values()), rows


def generate(root):
    pairs, rows = collect(root)
    with (root / "episodes.csv").open("w", encoding="utf-8-sig", newline="") as out:
        wr = csv.DictWriter(out, fieldnames=list(rows[0]))
        wr.writeheader()
        wr.writerows(rows)
    template = Path(__file__).with_name("web").joinpath("report.html").read_text(encoding="utf8")
    text = json.dumps(pairs, ensure_ascii=False).replace("<", "\\u003c")
    (root / "index.html").write_text(template.replace("/*DATA*/", text), encoding="utf8")
    print(
        f"{len(rows)} episodes · {sum(x['peak'] for x in rows)} ever · {sum(x['stable'] for x in rows)} sustained"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    generate(parser.parse_args().directory)
