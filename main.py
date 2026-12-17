"""Flour-Dusted and Proud: write the entry image to the output directory.

The completed picture sits beside this script as entry.png: a tiny,
flour-dusted kitchen robot proudly balancing a hilariously lopsided
sourdough loaf that leans far beyond what its little arms can steady.

This program is standard-library only and uses no network. It verifies
the shipped PNG header (signature, IHDR dimensions, and size cap) with
struct, clears only the contents of the output directory, and copies
the image to entry.png inside it. The output directory itself is never
removed, because the grader mounts it.
"""

import os
import shutil
import struct
import sys

EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1024 * 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def verify_png(path):
    """Check that path holds a whole 1024x1024 PNG within the size cap."""
    size = os.path.getsize(path)
    if size == 0 or size > MAX_BYTES:
        raise ValueError(f"entry image is {size} bytes, outside the allowed range")
    with open(path, "rb") as handle:
        header = handle.read(33)
    if len(header) < 33 or not header.startswith(PNG_SIGNATURE):
        raise ValueError("entry image does not start with a PNG signature")
    ihdr_length, ihdr_type = struct.unpack(">I4s", header[8:16])
    if ihdr_type != b"IHDR" or ihdr_length != 13:
        raise ValueError("entry image is missing its IHDR chunk")
    width, height = struct.unpack(">II", header[16:24])
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise ValueError(f"entry image is {width}x{height}, expected 1024x1024")
    return size


def resolve_output_dir():
    """Pick the output directory from the environment, defaulting to /output."""
    for name in ("OUTPUT_DIR", "MAKEFUN_OUTPUT_DIR"):
        value = os.environ.get(name)
        if value:
            return value
    return "/output"


def clear_contents(directory):
    """Remove everything inside directory, but never the directory itself."""
    for name in os.listdir(directory):
        child = os.path.join(directory, name)
        if os.path.isdir(child) and not os.path.islink(child):
            shutil.rmtree(child)
        else:
            os.remove(child)


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(script_dir, "entry.png")
    size = verify_png(source)

    output_dir = resolve_output_dir()
    try:
        os.makedirs(output_dir, exist_ok=True)
    except OSError:
        if os.environ.get("OUTPUT_DIR") or os.environ.get("MAKEFUN_OUTPUT_DIR"):
            raise
        output_dir = "output"
        os.makedirs(output_dir, exist_ok=True)

    clear_contents(output_dir)
    destination = os.path.join(output_dir, "entry.png")
    shutil.copyfile(source, destination)
    written = verify_png(destination)
    if written != size:
        raise ValueError("copied entry image changed size during the copy")
    print(f"Wrote {destination} ({written} bytes, 1024x1024 PNG)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
