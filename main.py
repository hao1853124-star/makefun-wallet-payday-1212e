#!/usr/bin/env python3
"""Wallet after payday entry: one line in the wallet's voice, <=200 chars.

Reads entry.txt beside this script, validates it against the bounty gate
(exact purchase named), and writes it to /output/entry.txt.
"""

import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "entry.txt"
OUT = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")) / "entry.txt"
LIMIT = 200


def load() -> str:
    raw = SRC.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        raise SystemExit("entry.txt must not start with a UTF-8 BOM")
    if raw.endswith((b"\n", b"\r")):
        raise SystemExit("entry.txt must not end with a newline")
    return raw.decode("utf-8")


def validate(line: str) -> list[str]:
    bad = []
    if "\n" in line or "\r" in line:
        bad.append("must be a single line")
    if line != line.strip() or "  " in line:
        bad.append("no leading, trailing or double spaces")
    if not 1 <= len(line) <= LIMIT:
        bad.append(f"must be 1-{LIMIT} chars, got {len(line)}")
    low = line.lower()
    for needle in ("paycheck", "jacket"):
        if needle not in low:
            bad.append(f"the line must mention {needle}")
    if " i " not in f" {low} ":
        bad.append("must speak in the wallet's own first-person voice")
    return bad


def report(line: str) -> None:
    print(f"wallet ok: {len(line)}/{LIMIT} chars, {len(line.split())} words, pockets empty")


def main() -> int:
    line = load()
    problems = validate(line)
    if problems:
        for problem in problems:
            print(f"invalid: {problem}", file=sys.stderr)
        return 1
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(line, encoding="utf-8")
    report(line)
    print(f"wrote {len(line)} chars to {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
