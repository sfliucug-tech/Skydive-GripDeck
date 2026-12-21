# Replay notes

[Open the gallery](https://sfliucug-tech.github.io/Skydive-GripDeck/) · [中文演示](https://sfliucug-tech.github.io/Skydive-GripDeck/?lang=zh) · [Source trace map](manifest.json)

These are synchronized **simulation replays** of recorded Skydive actions. The commands under the videos are reconstructed from the logs. No inference audio, private desktop content or simulated mouse cursor is included. The films illustrate individual behaviors. The full distribution is in the [study](../study.md).

| Film | Step | Point | What to look for |
|---|---:|---:|---|
| [The transfer](https://sfliucug-tech.github.io/Skydive-GripDeck/#transfer) | 158 | 144 | A lifted object falls before release. |
| [Around the hinge](https://sfliucug-tech.github.io/Skydive-GripDeck/#hinge) | 175 | 189 | Changing direction around a moving handle. |
| [Beating the clock](https://sfliucug-tech.github.io/Skydive-GripDeck/#push) | 170 | 184 | A late success with no time left to confirm. |
| [Press and hold](https://sfliucug-tech.github.io/Skydive-GripDeck/#button) | 127 | 113 | A transient press versus a sustained one. |
| [Two ways to lift](https://sfliucug-tech.github.io/Skydive-GripDeck/#lift) | 138 | 124 | Success in both runs, with a geometric contact discrepancy. |
| [Pull the drawer](https://sfliucug-tech.github.io/Skydive-GripDeck/#drawer) | 116 | 130 | The same outcome in 11 or six commands. |
| [A fleeting success](https://sfliucug-tech.github.io/Skydive-GripDeck/#slide) | 206 | 220 | The only held-out Step success on this task. The additional 40 ms test is reported separately. |
| [A second chance](https://sfliucug-tech.github.io/Skydive-GripDeck/#fork) | Branch | Original | Pilot FetchPush seed 75. Both sides start at native step 24. Counts cover only subsequent commands. |
| [G1 recovery](https://sfliucug-tech.github.io/Skydive-GripDeck/#g1) | — | — | Original [G1 episode 30](../../g1/bench30/rounds/30.jsonl). Multi-view simulation, independent 0.50 s criterion. |

The first eight films are built with [render_reels.py](../../tools/render_reels.py). It reconstructs both runs, checks the initial state digests and verifies all recorded actions and post-command digests. Native timestamps are mapped to a common slow playback scale within a film. A finished side holds its last frame. The ninth clip is the archived G1 recording. The [release package](https://github.com/sfliucug-tech/Skydive-GripDeck/releases/tag/v0.2.0) contains the original videos.

To rebuild the paired clips from a checkout with the package installed, run `python tools/render_reels.py` in the repository root. The script needs working OpenGL, Pillow, FFmpeg from imageio-ffmpeg and either macOS system fonts or DejaVu fonts. To serve the gallery locally, run `python -m http.server 8080 --bind 127.0.0.1 --directory docs` and open http://127.0.0.1:8080/.
