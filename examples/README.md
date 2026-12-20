# Replay an experiment

These 28 paired simulation traces and one branch contain control events only. No simulator weights or desktop images are required. Install the project from the repository root first.

```bash
python -m gripdeck --verify examples/pairs/*.jsonl examples/branch/*.jsonl
python -m gripdeck.report examples/pairs
python -m gripdeck --fork examples/pairs/11-FetchPush-v4-point-8e4bf4.jsonl --at 7 --mode step --open
```

The last command recreates the block-push state at native step 24 of 50. The continuation is yours. The recorded Step continuation in `branch/` took nine more browser commands and reached sustained success at step 43. The original Point path touched the success region by the horizon and lacked a sustained run. This post hoc branch is excluded from the primary results. Different continuations change the decision as well as the mode, so a successful recovery is not a causal estimate.

In a source-only checkout the HTML report is trace-only. Matching MP4s placed beside traces add synchronized viewing. Each trace has reset, move, and end records. The SHA-256 state digest is computed after rounding selected floating-point fields to eight decimal places. Exact comparison is sensitive to platform and library versions.
