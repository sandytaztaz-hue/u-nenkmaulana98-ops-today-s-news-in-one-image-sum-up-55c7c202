#!/usr/bin/env python3
"""Sum Dec 7 entrypoint: place the pre-rendered front page at /output/entry.png.

The finished newspaper image ships in this repo as entry.png (rendered once
by the authored generator, now kept in git history). This entrypoint needs
nothing but the Python standard library: it copies that image byte-for-byte
to /output/entry.png, so it runs in any minimal sandbox with no fonts, no
PIL, and no network.
"""

import os
import shutil
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    dest_dir = "/output"
    dest = os.path.join(dest_dir, "entry.png")

    if not os.path.isfile(source):
        print("error: entry.png not found next to main.py: %s" % source, file=sys.stderr)
        return 1

    try:
        os.makedirs(dest_dir, exist_ok=True)
    except OSError as exc:
        print("error: cannot create output directory %s: %s" % (dest_dir, exc), file=sys.stderr)
        return 1

    try:
        shutil.copyfile(source, dest)
    except OSError as exc:
        print("error: failed to copy %s to %s: %s" % (source, dest, exc), file=sys.stderr)
        return 1

    size = os.path.getsize(dest)
    print("wrote %s (%d bytes) from %s" % (dest, size, source))
    return 0


if __name__ == "__main__":
    sys.exit(main())
