#!/usr/bin/env python3
"""Copy the proof card to the grader output directory.

Stdlib only. The grader runs with cwd `/`, a read-only repo at `/bot`,
and write access limited to `/output` and `/tmp`. Pillow is not required.
"""

from __future__ import annotations

import os
import shutil
import stat
from pathlib import Path


def main() -> None:
    src = Path(__file__).resolve().parent / "entry.png"
    if not src.is_file():
        raise SystemExit(f"missing proof card: {src}")

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    dest = out_dir / "entry.png"
    shutil.copyfile(src, dest)
    os.chmod(dest, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)


if __name__ == "__main__":
    main()
