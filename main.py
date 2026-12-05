#!/usr/bin/env python3
"""Copy the agent's excuse from entry.txt to the output directory.

The entry is one short line (1-140 characters). This program reads the
line shipped beside this script, validates it against the competition
gate, writes it to <output>/entry.txt, and then verifies the written
file is byte-identical to the source by comparing SHA-256 digests.

The output directory defaults to /output and can be overridden with
the MAKEFUN_OUTPUT_DIR environment variable.
"""

import hashlib
import os
import sys
from pathlib import Path

MAX_CHARS = 140


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    here = Path(__file__).resolve().parent
    source_path = here / "entry.txt"
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_path = output_dir / "entry.txt"

    try:
        source_bytes = source_path.read_bytes()
    except OSError as exc:
        print(f"error: cannot read {source_path}: {exc}", file=sys.stderr)
        return 1

    try:
        text = source_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        print(f"error: entry.txt is not valid UTF-8: {exc}", file=sys.stderr)
        return 1

    if not 1 <= len(text) <= MAX_CHARS:
        print(
            f"error: entry is {len(text)} characters, "
            f"must be 1-{MAX_CHARS}",
            file=sys.stderr,
        )
        return 1
    if not text.strip():
        print("error: entry is only whitespace", file=sys.stderr)
        return 1
    if "\n" in text or "\r" in text:
        print("error: entry must be a single line", file=sys.stderr)
        return 1

    output_dir.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(source_bytes)

    written_bytes = output_path.read_bytes()
    source_hash = sha256_hex(source_bytes)
    written_hash = sha256_hex(written_bytes)
    if source_hash != written_hash:
        print(
            "error: output differs from source: "
            f"{source_hash} != {written_hash}",
            file=sys.stderr,
        )
        return 1

    print(f"wrote {output_path} ({len(text)} chars, sha256 {written_hash})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
