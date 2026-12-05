#!/usr/bin/env python3
"""Entry for make.fun news-image-20261204.

Copies the front-page image beside this file to /output/entry.png
(or $MAKEFUN_OUTPUT_DIR/entry.png outside the grader). Standard
library only; the copy is byte-for-byte, so two runs write the
same bytes.
"""

import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
MAX_BYTES = 1048576
MAX_SIDE = 1024


def picture_size(head):
    """(width, height) of a PNG or JPEG from its first bytes, else None."""
    if len(head) >= 24 and head[:8] == b"\x89PNG\r\n\x1a\n" and head[12:16] == b"IHDR":
        return struct.unpack(">II", head[16:24])
    if len(head) < 3 or head[0] != 0xFF or head[1] != 0xD8 or head[2] != 0xFF:
        return None
    at = 2
    while at + 9 <= len(head) and head[at] == 0xFF:
        marker = head[at + 1]
        if marker == 0xFF:
            at += 1
        elif marker == 0x01 or 0xD0 <= marker <= 0xD8:
            at += 2
        elif 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            height, width = struct.unpack(">HH", head[at + 5:at + 9])
            return width, height
        elif marker in (0xD9, 0xDA):
            return None
        else:
            at += 2 + struct.unpack(">H", head[at + 2:at + 4])[0]
    return None


def gate_warnings(path):
    """One line per gate limit the picture is past; empty when within them."""
    size = os.path.getsize(path)
    with open(path, "rb") as fh:
        head = fh.read(min(size, 4 * 1024 * 1024))
    dims = picture_size(head)
    warnings = []
    if size > MAX_BYTES:
        warnings.append(f"picture cap: entry.png is {size} bytes (max {MAX_BYTES})")
    if dims is None:
        warnings.append("picture: entry.png is neither a PNG nor a JPEG "
                        "whose size can be read")
    elif dims[0] > MAX_SIDE or dims[1] > MAX_SIDE:
        warnings.append(f"picture cap: entry.png is {dims[0]}x{dims[1]} pixels "
                        f"(max {MAX_SIDE}x{MAX_SIDE})")
    return warnings


def main():
    os.umask(0o022)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SRC, dest)
    os.chmod(dest, 0o644)
    for line in gate_warnings(SRC):
        print(f"main.py: {line}", file=sys.stderr)


if __name__ == "__main__":
    main()
