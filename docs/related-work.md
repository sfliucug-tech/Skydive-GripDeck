# Origins and attribution

## Skydive-Humanoid

**Shengqian Chen. [Skydive-Humanoid](https://github.com/ShengqianChen/Skydive-Humanoid), 2026.** We used [revision d44abb3](https://github.com/ShengqianChen/Skydive-Humanoid/tree/d44abb3de723d0de91893a589eece384d15d820a). The original project combines a Unitree G1, Anchor 1 and a browser task. Our G1 controller, video recording and original regression tests are derived from that code. The G1 comparison, finer increments, feedback panels and later head-camera variant are described in [the G1 notes](../g1/README.md).

```bibtex
@software{chen2026skydivehumanoid,
  author = {Chen, Shengqian},
  title = {Skydive-Humanoid},
  year = {2026},
  version = {d44abb3de723d0de91893a589eece384d15d820a},
  url = {https://github.com/ShengqianChen/Skydive-Humanoid}
}
```

## Dependencies and related research

- [Archon Robotics, Anchor](https://github.com/ArchonRobotics/anchor) provides the G1 motion policy. Read the [upstream notices](https://github.com/ShengqianChen/Skydive-Humanoid/blob/main/NOTICE.md) before using weights.
- [Meta-World](https://github.com/Farama-Foundation/Metaworld) and [Gymnasium-Robotics](https://github.com/Farama-Foundation/Gymnasium-Robotics) supply the main study's environments. Their repositories include citations for the original benchmarks.
- [MuJoCo](https://github.com/google-deepmind/mujoco) provides the physics solver and rendering engine.
- [VIA](https://arxiv.org/abs/2607.11119) studies visual interfaces for robotic manipulation. Skydive-GripDeck studies paired interface changes and reconstructing earlier decisions.
- [OpenAI, Skydive](https://openai.com/index/meet-skydive/) served as a desktop operator. The dependency is external, and the code can also be operated manually.
