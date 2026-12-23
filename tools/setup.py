#!/usr/bin/env python3
"""Split a ROM into assembly and check that it rebuilds byte-identical."""
import argparse
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("rom", help="us, eu, jp or prototype ROM, any byte order")
    ap.add_argument("--regen", action="store_true", help="also regenerate config/<version>/splat.yaml")
    a = ap.parse_args()
    cmd = [sys.executable, HERE / "make_config.py", a.rom] + ([] if a.regen else ["--rom-only"])
    v = subprocess.run(cmd, check=True, capture_output=True, text=True).stdout.strip()
    print("version:", v, flush=True)
    log = HERE.parent / "build" / v / "splat.log"
    with log.open("w") as f:
        r = subprocess.run([sys.executable, "-m", "splat", "split", "config/%s/splat.yaml" % v],
                           cwd=HERE.parent, stdout=f, stderr=subprocess.STDOUT)
    if r.returncode:
        sys.exit("splat failed, see %s" % log)
    sys.exit(subprocess.run([sys.executable, HERE / "build.py", v]).returncode)
