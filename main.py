#!/usr/bin/env python3
"""n27 entrypoint (copy pattern): place the committed entry.png in the output dir.

Standard library only: no rendering, no PIL, no fonts, no network. The
grader runs this as user `nobody` from a read-only checkout, so the only
write that matters is into MAKEFUN_OUTPUT_DIR (falling back to /output).
A best-effort copy into the current directory is attempted for local runs
and silently skipped when the directory is not writable.
"""
import os
import shutil
import sys


def _own_dir():
    return os.path.dirname(os.path.abspath(__file__))


def main():
    picture = os.path.join(_own_dir(), "entry.png")
    target_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(target_dir, exist_ok=True)
    shutil.copyfile(picture, os.path.join(target_dir, "entry.png"))
    try:
        local_copy = os.path.abspath("entry.png")
        if local_copy != os.path.abspath(picture):
            shutil.copyfile(picture, local_copy)
    except Exception:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
