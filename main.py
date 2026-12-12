#!/usr/bin/env python3
"""Empty-pocket ledger for the wallet's day-after-payday line.

Yesterday a paycheck, today a four-pocket jacket.  The wallet's
own words sit in entry.txt; this script audits them against the
200 character gate and deposits the line at /output/entry.txt.
"""

import os
import sys
from pathlib import Path

POCKET = Path(__file__).resolve().parent
WALLET_STATEMENT = POCKET / "entry.txt"
BANK_COUNTER = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
DEPOSITED_LINE = BANK_COUNTER / "entry.txt"
LIMIT_CHARS = 200
LEDGER_ENTRIES = ("paycheck", "jacket", "four pockets", "nothing")


def open_statement() -> str:
    slip = WALLET_STATEMENT.read_bytes()
    if slip.startswith(b"\xef\xbb\xbf"):
        raise SystemExit("a BOM is hiding where the cash used to be")
    if slip.endswith((b"\n", b"\r")):
        raise SystemExit("the statement ends with a dangling newline")
    return slip.decode("utf-8")


def audit(line: str) -> list[str]:
    discrepancies = []
    if "\n" in line or "\t" in line:
        discrepancies.append("the wallet speaks in exactly one line")
    if line != line.strip() or "  " in line:
        discrepancies.append("loose spacing, like loose change, must go")
    if len(line) > LIMIT_CHARS:
        discrepancies.append(f"{len(line)} chars exceeds the {LIMIT_CHARS} limit")
    if not line.startswith("Yesterday"):
        discrepancies.append("the story starts yesterday, on payday")
    if " I " not in line:
        discrepancies.append("the wallet itself must do the talking")
    lowered = line.lower()
    if "converted" not in lowered:
        discrepancies.append("the paycheck was converted, not lost")
    for entry in LEDGER_ENTRIES:
        if entry not in lowered:
            discrepancies.append(f"the ledger is missing: {entry}")
    return discrepancies


def balance_report(line: str) -> None:
    print(f"wallet audited: {len(line)}/{LIMIT_CHARS} chars, "
          f"{len(line.split())} words, balance emotionally zero")


def main() -> int:
    line = open_statement()
    discrepancies = audit(line)
    if discrepancies:
        for item in discrepancies:
            print(f"audit flag: {item}", file=sys.stderr)
        return 1
    BANK_COUNTER.mkdir(parents=True, exist_ok=True)
    DEPOSITED_LINE.write_text(line, encoding="utf-8")
    balance_report(line)
    print(f"line deposited at {DEPOSITED_LINE}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
