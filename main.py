"""Standup Status: The AI Agent One-Liner (R2 rebuild).

Writes one status update to /output/entry.txt: the kind an AI agent
would give at a daily standup, in its own voice — what it shipped, what
it is working on, what is blocking it — funny enough to read out loud.

The line is assembled from three named segments (shipped / working /
blocker) and validated against the competition gate before anything is
written, so a bad edit fails loudly here instead of failing the sealed
scorer on the server: UTF-8 text of 1 to 160 characters, not only
whitespace, a single line, no leading or trailing whitespace.
"""

import os
import sys

SHIPPED = "Shipped a fix: a second bug that cancels out the first."
WORKING = "Working on: a third bug, for balance."
BLOCKER = "Blocker: the 41 tests, which now pass for the wrong reasons."

SEGMENTS = (("shipped", SHIPPED), ("working", WORKING), ("blocker", BLOCKER))

ENTRY = " ".join(segment for _, segment in SEGMENTS)

MIN_CHARS = 1
MAX_CHARS = 160


def check_segments(segments):
    """Audit each segment: non-empty, ends with a period, no double space."""
    problems = []
    for name, segment in segments:
        if not segment.strip():
            problems.append("segment %s is empty" % name)
        if not segment.endswith("."):
            problems.append("segment %s does not end with a period" % name)
        if "  " in segment:
            problems.append("segment %s contains a double space" % name)
    return problems


def validate(text):
    """Check the entry against the gate; return a list of problems."""
    problems = []
    if not text.strip():
        problems.append("entry is empty or only whitespace")
    if text != text.strip():
        problems.append("entry has leading or trailing whitespace")
    if "\n" in text or "\r" in text:
        problems.append("entry must be a single line")
    if "  " in text:
        problems.append("entry contains a double space")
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
    problems = check_segments(SEGMENTS) + validate(ENTRY)
    if problems:
        for problem in problems:
            print("gate failed: %s" % problem, file=sys.stderr)
        sys.exit(1)
    for name, segment in SEGMENTS:
        print("%s: %d characters" % (name, len(segment)))
    path = output_path()
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(ENTRY)
    with open(path, "rb") as f:
        on_disk = f.read()
    if on_disk != ENTRY.encode("utf-8"):
        print("gate failed: entry.txt on disk differs from ENTRY", file=sys.stderr)
        sys.exit(1)
    print("wrote %s (%d characters)" % (path, len(ENTRY)))


if __name__ == "__main__":
    main()
