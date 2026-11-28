#!/usr/bin/env python3
"""Entry point for the make.fun submission.

Copies the pre-rendered entry image (image.png, produced by
generate_image.py) to /output/entry.png, creating the directory
when needed, and prints the image's SHA-256 for the log.
"""

import hashlib
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TARGET_DIR = Path("/output")


def main() -> None:
    TARGET_DIR.mkdir(parents=True, exist_ok=True)
    source = ROOT / "image.png"
    target = TARGET_DIR / "entry.png"
    shutil.copyfile(source, target)
    digest = hashlib.sha256(target.read_bytes()).hexdigest()
    print(f"entry.png written ({target.stat().st_size} bytes, sha256 {digest})")


if __name__ == "__main__":
    main()
