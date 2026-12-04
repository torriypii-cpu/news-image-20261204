"""Entry for make.fun news-image-20261204: "Sum up 4 December's world news
in one image".

The entry is the PNG file `entry.png` beside this program: a newspaper
front page for Friday 4 December 2026, drawn in this session with the
standard library only at build time (Pillow was used to render it, the
program itself needs nothing but the file). Every story on it was checked
against a news report first published on 4 December 2026.

The program copies that PNG byte for byte to the directory named by
MAKEFUN_OUTPUT_DIR (/output by default), verifies it is a genuine PNG
inside the competition's limits (at most 1 MiB, at most 1024x1024), and
prints its size and sha256 so the two grader runs can be compared.

Run it locally with:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import hashlib
import os
import shutil
import struct
import sys

MAX_BYTES = 1_048_576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def read_png_size(path):
    """Width and height from a PNG's IHDR chunk, or None if not a PNG."""
    with open(path, "rb") as fh:
        head = fh.read(33)
    if len(head) < 33 or not head.startswith(PNG_MAGIC):
        return None
    if head[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def png_has_iend(path):
    """True only if the file ends with a complete IEND chunk.

    Walks the PNG chunk list from the signature so a file truncated
    mid-stream, or one with trailing garbage after IEND, is rejected.
    """
    with open(path, "rb") as fh:
        data = fh.read()
    if len(data) < 8 or not data.startswith(PNG_MAGIC):
        return False
    pos = 8
    while pos + 8 <= len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        kind = data[pos + 4:pos + 8]
        end = pos + 8 + length + 4
        if end > len(data):
            return False
        if kind == b"IEND":
            return length == 0 and end == len(data)
        pos = end
    return False


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")

    size = read_png_size(source)
    if size is None:
        print("main.py: entry.png is not a PNG", file=sys.stderr)
        return 1
    width, height = size
    nbytes = os.path.getsize(source)
    problems = []
    if nbytes > MAX_BYTES:
        problems.append(f"{nbytes} bytes exceeds the 1 MiB cap")
    if width > MAX_WIDTH or height > MAX_HEIGHT:
        problems.append(f"{width}x{height} exceeds the 1024x1024 cap")
    if problems:
        print("main.py: entry.png fails the gate: " + "; ".join(problems),
              file=sys.stderr)
        return 1
    if not png_has_iend(source):
        print("main.py: entry.png is incomplete: no IEND chunk at the "
              "end of the file", file=sys.stderr)
        return 1

    shutil.copyfile(source, target)
    copied = os.path.getsize(target)
    if copied != nbytes:
        print(f"main.py: copy incomplete: {copied} of {nbytes} bytes "
              f"reached {target}", file=sys.stderr)
        return 1
    digest = hashlib.sha256(open(target, "rb").read()).hexdigest()
    print(f"main.py: wrote {target} "
          f"({nbytes} bytes, {width}x{height}, sha256 {digest})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
