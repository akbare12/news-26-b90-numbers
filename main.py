#!/usr/bin/env python3
"""Copy the pre-rendered entry.png into the grader output directory.

Stdlib only: os, shutil, hashlib, sys. No PIL, no numpy, no network.
The image itself is rendered at build time by gen.py (PIL) and committed
to the repo as entry.png; this script only copies that committed file.

Usage: python3 main.py
Output: $MAKEFUN_OUTPUT_DIR/entry.png (default: ./out/entry.png)
"""
import hashlib
import os
import shutil
import sys

SOURCE_NAME = "entry.png"
MAX_BYTES = 1024 * 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
EXPECTED_SHA256 = "ddb61cf89be5677b36cbcba9e376e2931d5612ffc54b342c69b538731f42093f"


def repo_root():
    """Directory holding this script; entry.png lives next to it.

    Resolved from __file__, never from the working directory, so the
    grader may invoke this script from any cwd.
    """
    return os.path.dirname(os.path.abspath(__file__))


def output_dir():
    """Grader output dir, or ./out when the variable is unset."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR", "out")


def output_path():
    """Full destination path for the copied image."""
    return os.path.join(output_dir(), SOURCE_NAME)


def source_path():
    """Full path of the committed image inside the repo."""
    return os.path.join(repo_root(), SOURCE_NAME)


def sha256_of(path):
    """Hex digest of a file, read in 64 KiB chunks."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            chunk = handle.read(65536)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def check_png(path):
    """Validate the committed image before copying it anywhere."""
    if not os.path.isfile(path):
        raise SystemExit("missing source image: %s" % path)
    size = os.path.getsize(path)
    if size == 0:
        raise SystemExit("source image is empty: %s" % path)
    if size > MAX_BYTES:
        raise SystemExit("source image over 1 MiB: %d bytes" % size)
    with open(path, "rb") as handle:
        magic = handle.read(len(PNG_MAGIC))
    if magic != PNG_MAGIC:
        raise SystemExit("source image is not a PNG: %s" % path)
    return size


def check_digest(path, expected):
    """Refuse to ship an image whose bytes differ from the build."""
    actual = sha256_of(path)
    if actual != expected:
        raise SystemExit("sha256 mismatch for %s:\n got %s\n want %s" % (
            path, actual, expected))
    return actual


def copy_entry(src, dst):
    """Copy bytes and confirm the destination matches the source."""
    parent = os.path.dirname(dst)
    if parent:
        os.makedirs(parent, exist_ok=True)
    shutil.copyfile(src, dst)
    if sha256_of(dst) != sha256_of(src):
        raise SystemExit("copy verification failed for %s" % dst)
    return os.path.getsize(dst)


def main():
    """Validate entry.png, copy it to the output dir, verify the copy."""
    src = source_path()
    dst = output_path()
    size = check_png(src)
    check_digest(src, EXPECTED_SHA256)
    copied = copy_entry(src, dst)
    if copied != size:
        raise SystemExit("copied size %d != source size %d" % (copied, size))
    print("copied %s -> %s (%d bytes, sha256 %s)" % (
        src, dst, copied, EXPECTED_SHA256))
    return 0


if __name__ == "__main__":
    sys.exit(main())
