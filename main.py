#!/usr/bin/env python3
"""Cutest Cat Photo Contest entry -- "Milo in a Sunbeam".

The picture is a programmatically generated illustration of a cute
orange tabby kitten (not a photograph of a real cat). It is bundled in
this repo as entry.png (1024 x 1024 PNG).

This script uses only the Python standard library: it copies the
bundled entry.png to /output/entry.png and verifies its sha256 before
printing a confirmation to stdout.

Run:  python3 main.py
Output: /output/entry.png  (1024 x 1024 PNG, deterministic)
"""

import hashlib
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC_PATH = os.path.join(HERE, "entry.png")
OUT_PATH = "/output/entry.png"
EXPECTED_SHA256 = (
    "55b937089974541e56ab507b6bf538578b8389e356bbf44504e368eea386a604"
)


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    if not os.path.isfile(SRC_PATH):
        raise SystemExit(f"Missing bundled image: {SRC_PATH}")
    if sha256_of(SRC_PATH) != EXPECTED_SHA256:
        raise SystemExit("Bundled entry.png failed sha256 verification")

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    shutil.copyfile(SRC_PATH, OUT_PATH)

    # The copy must be byte-identical: same size as well as same hash.
    if os.path.getsize(OUT_PATH) != os.path.getsize(SRC_PATH):
        raise SystemExit(
            f"Output verification failed: {OUT_PATH} size mismatch"
        )
    actual = sha256_of(OUT_PATH)
    if actual != EXPECTED_SHA256:
        raise SystemExit(
            f"Output verification failed: {OUT_PATH} sha256 {actual}"
        )
    print(f"Wrote {OUT_PATH} (1024x1024, PNG, sha256 {actual})")


if __name__ == "__main__":
    main()
