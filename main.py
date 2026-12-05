#!/usr/bin/env python3
"""
Bounty: One Egg, One Legendary Breakfast
Slug: u-mfnakmal-one-egg-one-legendary-breakfast-92906f22

Reads 'entry.png' from the script directory, copies it to the output directory,
validates its properties (PNG magic, max size 1MB, 1024x1024 dimensions), and
prints the success summary with its SHA-256 hash.
"""

import hashlib
import os
import struct
import sys

# PNG Magic Header
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_SIZE = 1048576  # 1 MB


def fail(message: str) -> None:
    """Print error message to stderr and exit with code 1."""
    print(f"Error: {message}", file=sys.stderr)
    sys.exit(1)


def main() -> None:
    # 1. Locate entry.png next to main.py
    script_dir = os.path.dirname(os.path.abspath(__file__))
    src_path = os.path.join(script_dir, "entry.png")

    if not os.path.isfile(src_path):
        fail(f"Source file not found: {src_path}")

    # 2. Determine output path
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    dst_path = os.path.join(output_dir, "entry.png")

    # Copy byte-for-byte
    try:
        with open(src_path, "rb") as f_src:
            data = f_src.read()
        with open(dst_path, "wb") as f_dst:
            f_dst.write(data)
    except OSError as e:
        fail(f"Failed to copy file: {e}")

    # 3. Verify the output file
    file_size = len(data)

    # Check file size
    if file_size > MAX_SIZE:
        fail(f"File size exceeds 1MB limit: {file_size} bytes")

    # Check PNG magic bytes (first 8 bytes)
    if not data.startswith(PNG_MAGIC):
        fail("Invalid PNG magic bytes")

    # Check IHDR chunk for dimensions (width and height at offsets 16..24)
    # A standard PNG has IHDR starting at byte 8 (4 bytes length, 4 bytes 'IHDR'),
    # making width start at byte 16 and height at byte 20.
    if file_size < 24 or data[12:16] != b"IHDR":
        fail("Missing or invalid IHDR chunk")

    width, height = struct.unpack(">II", data[16:24])
    if width != 1024 or height != 1024:
        fail(f"Invalid dimensions: {width}x{height} (expected 1024x1024)")

    # 4. Compute SHA-256 and print success
    sha256_hash = hashlib.sha256(data).hexdigest()
    print(f"OK entry.png {file_size} bytes sha256={sha256_hash}")


if __name__ == "__main__":
    main()
