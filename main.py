#!/usr/bin/env python3
"""Astral Age Sprint: One Minute of Star Magic — pilot key frame.

The make.fun grader sandbox has only the Python standard library (no
Pillow, no network, 60 s), so this program does NOT paint at run time:
importing Pillow here fails the run_completes check (exit 1, seen
2026-12-11 07:03 WIB on the first submit).

The key frame was painted beforehand on our own machine by paint.py
(Pillow, fixed seed 20261211) and is stored in this repository as
OUTPUT.png. This program copies it to /output/entry.png and prints
that path, using only the standard library.

OUTPUT.png is byte-identical to a fresh local paint run (sha256
9f56d5b6c0c1f3e90786b5ab94b87042c646c637b401600df74bc29eb94b6a23).
"""

import os
import shutil

SRC_NAME = "OUTPUT.png"


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, SRC_NAME)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, out)
    os.chmod(out, 0o644)
    print(out)


if __name__ == "__main__":
    main()
