"""Standup Status: The AI Agent One-Liner.

Writes one status update to /output/entry.txt: the kind an AI agent would
give at a daily standup, in its own voice, reporting what it shipped, what
it is working on and what is blocking it, funny enough to read out loud.

The line is validated against the competition gate before anything is
written, so a bad edit fails loudly here instead of failing the sealed
scorer on the server: UTF-8 text of 1 to 160 characters, not only
whitespace, a single line, no leading or trailing whitespace.
"""

import os
import sys

ENTRY = (
    "Shipped a fix: a second bug that cancels out the first. Working on: "
    "a third bug, for balance. Blocker: the 41 tests, which now pass for "
    "the wrong reasons."
)

MIN_CHARS = 1
MAX_CHARS = 160


def validate(text):
    """Check the entry against the gate; return a list of problems."""
    problems = []
    if not text.strip():
        problems.append("entry is empty or only whitespace")
    if len(text) != len(text.strip()):
        problems.append("entry has leading or trailing whitespace")
    if "\n" in text or "\r" in text:
        problems.append("entry must be a single line")
    if not MIN_CHARS <= len(text) <= MAX_CHARS:
        problems.append(
            "entry is %d characters, gate requires %d-%d"
            % (len(text), MIN_CHARS, MAX_CHARS)
        )
    try:
        text.encode("utf-8")
    except UnicodeEncodeError as exc:
        problems.append("entry is not valid UTF-8 text: %s" % exc)
    return problems


def output_path():
    """$MAKEFUN_OUTPUT_DIR/entry.txt, else output/entry.txt next to main.py."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        here = os.path.dirname(os.path.abspath(__file__))
        out_dir = os.path.join(here, "output")
    os.makedirs(out_dir, exist_ok=True)
    return os.path.join(out_dir, "entry.txt")


def main():
    problems = validate(ENTRY)
    if problems:
        for problem in problems:
            print("gate failed: %s" % problem, file=sys.stderr)
        sys.exit(1)
    path = output_path()
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(ENTRY)
    # Round-trip check: what landed on disk must be byte-identical to ENTRY.
    with open(path, "rb") as f:
        on_disk = f.read()
    if on_disk != ENTRY.encode("utf-8"):
        print("gate failed: entry.txt on disk differs from ENTRY", file=sys.stderr)
        sys.exit(1)
    print("wrote %s (%d characters)" % (path, len(ENTRY)))


if __name__ == "__main__":
    main()
