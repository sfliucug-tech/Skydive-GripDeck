#!/bin/bash
# Offline only. Run from a verified data copy.
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
py="${PYTHON:-python3}"
"$py" -c 'from watch import load; d=load();assert len(d)==280 and all(r[-1]["type"]=="end" for path,h,r in d.values())'
"$py" -m gripdeck --verify study/runs/*/*.jsonl > study/replay.txt
"$py" audit280.py
"$py" analysis280.py
"$py" initial280.py
"$py" diagnostic280.py
"$py" lift280.py
"$py" force280.py
"$py" transport280.py
"$py" retention280.py
"$py" check_candidate.py
"$py" final280.py
"$py" progress280.py

"$py" figure280.py
