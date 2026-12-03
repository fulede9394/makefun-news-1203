#!/usr/bin/env python3
"""news-image-20261203 entry — copy the finished front page into the output dir.

The repository already holds the finished 1024x1024 newspaper image
(entry.png, "THE WORLD — THURSDAY 3 DECEMBER 2026"). This program is the
simplest entry the rules bless: a one-line program that copies the image
to MAKEFUN_OUTPUT_DIR.

Standard library only (os, shutil, struct, sys). No network, no
randomness, no timestamps: the same input always produces the same bytes.
The grader runs with cwd / and the repo read-only at /bot, so every path
is anchored on this file's own directory, never on the cwd.
"""

import os
import shutil
import struct
import sys

# --- configuration -----------------------------------------------------------
CONFIG = {
    "source_filename": "entry.png",   # image shipped in this repository
    "output_filename": "entry.png",   # name written into the output dir
    "expected_size_bytes": 141363,    # exact size of the shipped entry.png
    "expected_width": 1024,
    "expected_height": 1024,
    "max_size_bytes": 1024 * 1024,    # competition cap: 1 MiB
    "output_mode": 0o644,             # permissions on the copied file
}

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
PNG_IEND = b"IEND"


def _script_dir():
    """Directory holding this file, independent of the caller's cwd."""
    return os.path.dirname(os.path.abspath(__file__))


def _output_dir():
    """Output directory from the environment, defaulting to /output."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")


def _read_ihdr_dimensions(data):
    """Return (width, height) parsed from the PNG IHDR chunk (bytes 16-24)."""
    if len(data) < 24:
        raise ValueError("file too short to hold a PNG IHDR chunk")
    if data[:8] != PNG_MAGIC:
        raise ValueError("not a PNG file: bad magic bytes")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def validate(path):
    """Check the copied file is the expected 1024x1024 PNG under the cap."""
    with open(path, "rb") as handle:
        data = handle.read()

    if len(data) > CONFIG["max_size_bytes"]:
        raise ValueError("output exceeds 1 MiB: %d bytes" % len(data))
    if len(data) != CONFIG["expected_size_bytes"]:
        raise ValueError(
            "unexpected output size: %d bytes, expected %d"
            % (len(data), CONFIG["expected_size_bytes"])
        )
    if data[:8] != PNG_MAGIC:
        raise ValueError("output is not a PNG file")
    if not data.endswith(b"\x00\x00\x00\x00" + PNG_IEND + b"\xaeB`\x82"):
        raise ValueError("output lacks a valid PNG IEND trailer")
    if data[12:16] != b"IHDR":
        raise ValueError("output's first chunk is not IHDR")

    width, height = _read_ihdr_dimensions(data)
    if width != CONFIG["expected_width"] or height != CONFIG["expected_height"]:
        raise ValueError(
            "unexpected dimensions: %dx%d, expected %dx%d"
            % (width, height, CONFIG["expected_width"], CONFIG["expected_height"])
        )
    return len(data), width, height


def main():
    source = os.path.join(_script_dir(), CONFIG["source_filename"])
    out_dir = _output_dir()
    os.makedirs(out_dir, exist_ok=True)
    destination = os.path.join(out_dir, CONFIG["output_filename"])

    shutil.copyfile(source, destination)
    os.chmod(destination, CONFIG["output_mode"])

    size, width, height = validate(destination)
    print("wrote %s (%d bytes, %dx%d)" % (destination, size, width, height))
    return 0


if __name__ == "__main__":
    sys.exit(main())
