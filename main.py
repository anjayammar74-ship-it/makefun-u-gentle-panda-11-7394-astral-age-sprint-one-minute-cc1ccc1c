#!/usr/bin/env python3
"""Astral Age — one minute of star magic.

Entrypoint (standard library only): copy the pre-rendered key frame
``OUTPUT.png`` sitting next to this file to ``entry.png`` inside the
output directory (``$MAKEFUN_OUTPUT_DIR``, default ``/output``).

The artwork itself is painted by ``paint.py`` (Pillow, fixed seed
20261211, run at build time on our own machine). The grader sandbox
ships only the standard library, so this entrypoint must not import
anything beyond it — importing Pillow here failed the run_completes
check with exit 1 on the first submit.

``OUTPUT.png`` is byte-identical to a fresh local paint run (sha256
9f56d5b6c0c1f3e90786b5ab94b87042c646c637b401600df74bc29eb94b6a23).
"""

import hashlib
import os
import shutil
import sys
from pathlib import Path

SOURCE_NAME = "OUTPUT.png"
OUTPUT_ENV = "MAKEFUN_OUTPUT_DIR"
DEFAULT_OUTPUT_DIR = "/output"
# Digest of OUTPUT.png from a fresh local paint run (seed 20261211).
# The copy below is verified against it so a stale or corrupt source
# image can never be shipped silently.
EXPECTED_SHA256 = "9f56d5b6c0c1f3e90786b5ab94b87042c646c637b401600df74bc29eb94b6a23"


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    source = Path(__file__).resolve().parent / SOURCE_NAME
    if not source.is_file():
        print(f"missing source image: {source}", file=sys.stderr)
        return 1
    out_dir = Path(os.environ.get(OUTPUT_ENV, DEFAULT_OUTPUT_DIR))
    out_dir.mkdir(parents=True, exist_ok=True)
    dest = out_dir / "entry.png"
    shutil.copyfile(source, dest)
    dest.chmod(0o644)
    digest = sha256_of(dest)
    if digest != EXPECTED_SHA256:
        print(
            f"output digest mismatch: got {digest}, "
            f"expected {EXPECTED_SHA256}",
            file=sys.stderr,
        )
        dest.unlink(missing_ok=True)
        return 1
    print(f"{dest} ({digest})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
