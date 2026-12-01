#!/usr/bin/env python3
"""Count Markdown task-list checkboxes in a file or standard input."""

import json
import re
import sys

TASK_RE = re.compile(r"^ {0,3}[-+*][ \t]+\[([ xX])\](?=[ \t]|$)")
FENCE_OPEN_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
FENCE_CLOSE_RE = re.compile(r"^ {0,3}(`+|~+)[ \t]*$")


def count(lines):
    done = 0
    open_count = 0
    fence_char = None
    fence_len = 0
    for raw in lines:
        line = raw.rstrip("\r\n")
        if fence_char is not None:
            m = FENCE_CLOSE_RE.match(line)
            if (
                m
                and m.group(1)[0] == fence_char
                and len(m.group(1)) >= fence_len
            ):
                fence_char = None
                fence_len = 0
            continue
        m = FENCE_OPEN_RE.match(line)
        if m:
            fence_char = m.group(1)[0]
            fence_len = len(m.group(1))
            continue
        m = TASK_RE.match(line)
        if m:
            if m.group(1) in ("x", "X"):
                done += 1
            else:
                open_count += 1
    return done, open_count


def read_input(path):
    if path is None or path == "-":
        return sys.stdin.buffer.read().decode("utf-8")
    with open(path, "rb") as f:
        return f.read().decode("utf-8")


def main(argv):
    args = list(argv[1:])
    as_json = False
    path = None
    only_paths = False
    for arg in args:
        if not only_paths and arg == "--":
            only_paths = True
        elif not only_paths and arg == "--json":
            as_json = True
        elif path is None:
            path = arg
        else:
            sys.stderr.write("checklist.py: too many arguments\n")
            return 2

    try:
        text = read_input(path)
    except (OSError, UnicodeDecodeError) as exc:
        sys.stderr.write("checklist.py: cannot read %s: %s\n" % (path, exc))
        return 1

    done, open_count = count(text.splitlines(True))
    total = done + open_count
    if as_json:
        sys.stdout.write(
            json.dumps({"total": total, "done": done, "open": open_count}) + "\n"
        )
    else:
        sys.stdout.write("total=%d done=%d open=%d\n" % (total, done, open_count))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
