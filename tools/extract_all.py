#!/usr/bin/env python3
"""Run every extractor on a ROM."""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STEPS = [["extract_files.py"], ["extract_sprites.py"], ["extract_models.py", "--contact"],
         ["extract_backgrounds.py"], ["extract_misc.py"], ["extract_motions.py"], ["extract_text.py"], ["extract_audio.py"]]

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: extract_all.py ROM")
    failed = [s[0] for s in STEPS
              if subprocess.run([sys.executable, HERE / s[0], sys.argv[1], *s[1:]]).returncode]
    sys.exit("failed: " + ", ".join(failed) if failed else 0)
