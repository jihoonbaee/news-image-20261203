#!/usr/bin/env python3
"""Copy entry.png to the Make.fun output location.

Standard library only, deterministic, no network.
"""

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(outdir, exist_ok=True)
    dst = os.path.join(outdir, "entry.png")
    if not os.path.isfile(SRC):
        sys.stderr.write("missing source: %s\n" % SRC)
        return 1
    shutil.copyfile(SRC, dst)
    return 0


if __name__ == "__main__":
    sys.exit(main())
