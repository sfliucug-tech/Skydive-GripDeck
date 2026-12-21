"""Link the simulation kit from a separate, pinned upstream clone. Never copy weights."""
import argparse
import subprocess
from pathlib import Path

PIN = "d44abb3de723d0de91893a589eece384d15d820a"
KIT = "g1_real2sim_anchor1_skydive_kit"
ROOT = Path(__file__).resolve().parent


def link(source: Path):
    source = source.resolve(strict=True)
    revision = subprocess.check_output(
        ["git", "-C", str(source), "rev-parse", "HEAD"], text=True
    ).strip()
    if revision != PIN:
        raise SystemExit(f"Expected Skydive-Humanoid at {PIN}")
    kit = source / KIT
    files = ("policy/encoder.onnx", "policy/decoder.onnx", "policy/LICENSE",
             "src/anchor1_policy.py", "assets/scene_drawer.xml")
    if not all((kit / file).is_file() for file in files):
        raise SystemExit("Missing policy, sources or scene. Check the upstream checkout.")
    for target in ("head-rgb","bench30"):
        dest = ROOT / target / KIT
        if dest.is_symlink() and dest.resolve() == kit:
            continue
        if dest.exists() or dest.is_symlink():
            raise SystemExit(f"Will not overwrite {dest}")
        dest.symlink_to(kit, target_is_directory=True)
        print(f"Linked {target}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    link(parser.parse_args().source)
