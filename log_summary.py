#!/usr/bin/env python3
"""Summarise a log file: counts per log level and the most frequent error messages.

Expected line format (typical for many apps):
    2026-12-29 10:15:02 ERROR Connection refused to db-1:5432
The script is forgiving: lines that do not match are counted as "OTHER".
"""
import argparse
import re
import sys
from collections import Counter

LEVELS = ("DEBUG", "INFO", "WARN", "WARNING", "ERROR", "FATAL", "CRITICAL")
LINE_RE = re.compile(r"\b(" + "|".join(LEVELS) + r")\b\s*[:\-]?\s*(.*)")
DIGITS_RE = re.compile(r"\d+")


def normalise(message: str) -> str:
    """Replace numbers so 'timeout after 30s' and 'timeout after 45s' group together."""
    return DIGITS_RE.sub("<n>", message.strip())[:120]


def summarise(path: str, top: int):
    levels = Counter()
    errors = Counter()
    with open(path, encoding="utf-8", errors="replace") as handle:
        for line in handle:
            match = LINE_RE.search(line)
            if not match:
                levels["OTHER"] += 1
                continue
            level, message = match.group(1), match.group(2)
            levels[level] += 1
            if level in ("ERROR", "FATAL", "CRITICAL"):
                errors[normalise(message)] += 1
    return levels, errors.most_common(top)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("logfile", help="path to the log file")
    parser.add_argument("--top", type=int, default=5, help="how many error messages to show")
    args = parser.parse_args()

    try:
        levels, top_errors = summarise(args.logfile, args.top)
    except OSError as exc:
        print(f"cannot read {args.logfile}: {exc}", file=sys.stderr)
        return 2

    print("Lines per level")
    for level, count in levels.most_common():
        print(f"  {level:<9} {count}")
    print(f"\nTop {args.top} error messages")
    if not top_errors:
        print("  none")
    for message, count in top_errors:
        print(f"  {count:>5}  {message}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
