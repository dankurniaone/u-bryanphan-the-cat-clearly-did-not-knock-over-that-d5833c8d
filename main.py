#!/usr/bin/env python3
"""Copy the bundled entry image to every output location the grader may read.

The picture itself is committed as entry.png next to this file. This script
only moves bytes around, using nothing outside the standard library, so it
runs the same in a bare sandbox as it does on a laptop.
"""

import os
import shutil
from pathlib import Path


def candidate_dirs():
    """Yield output directories in priority order, without duplicates."""
    seen = set()
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    for raw in (env_dir, "/output", "output"):
        if not raw:
            continue
        path = Path(raw)
        key = str(path)
        if key in seen:
            continue
        seen.add(key)
        yield path


def main():
    source = Path(__file__).resolve().parent / "entry.png"
    if not source.is_file():
        raise SystemExit(f"bundled image missing: {source}")

    # Fail loudly here rather than handing the gate a truncated file:
    # the bounty wants a whole PNG of at most 1 MiB.
    with source.open("rb") as handle:
        signature = handle.read(8)
    if signature != b"\x89PNG\r\n\x1a\n":
        raise SystemExit(f"bundled image is not a PNG: {source}")
    if source.stat().st_size > 1_048_576:
        raise SystemExit(f"bundled image exceeds 1 MiB: {source}")

    written = []
    for directory in candidate_dirs():
        try:
            directory.mkdir(parents=True, exist_ok=True)
            target = directory / "entry.png"
            if target.resolve() == source:
                written.append(target)
                continue
            shutil.copyfile(source, target)
            written.append(target)
        except OSError:
            # A read-only or absent location should not sink the run when
            # another candidate directory works.
            continue

    if not written:
        raise SystemExit("could not write entry.png to any output directory")
    for target in written:
        print(f"wrote {target} ({target.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
