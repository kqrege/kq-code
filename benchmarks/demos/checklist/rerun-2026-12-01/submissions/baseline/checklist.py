#!/usr/bin/env python3
"""Count Markdown task-list checkboxes in a file or standard input."""

import json
import re
import sys

OPEN_FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
TASK_RE = re.compile(r"^ {0,3}[-+*][ \t]+\[([ xX])\](?=[ \t]|$)")


def count_tasks(text):
    done = 0
    open_count = 0
    fence_char = None
    fence_len = 0
    for line in text.split("\n"):
        if line.endswith("\r"):
            line = line[:-1]
        if fence_char is not None:
            m = re.match(
                r"^ {0,3}(" + re.escape(fence_char) + r"{%d,})[ \t]*$" % fence_len,
                line,
            )
            if m:
                fence_char = None
                fence_len = 0
            continue
        m = OPEN_FENCE_RE.match(line)
        if m:
            fence_char = m.group(1)[0]
            fence_len = len(m.group(1))
            continue
        m = TASK_RE.match(line)
        if m:
            if m.group(1) == " ":
                open_count += 1
            else:
                done += 1
    return done, open_count


def main(argv):
    json_mode = False
    path = None
    for arg in argv:
        if arg == "--json":
            json_mode = True
        elif path is None:
            path = arg
        else:
            sys.stderr.write("usage: checklist.py [PATH|-] [--json]\n")
            return 2

    try:
        if path is None or path == "-":
            data = sys.stdin.buffer.read()
        else:
            with open(path, "rb") as fh:
                data = fh.read()
    except OSError as exc:
        sys.stderr.write("checklist.py: %s\n" % exc)
        return 1

    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as exc:
        sys.stderr.write("checklist.py: invalid UTF-8 input: %s\n" % exc)
        return 1

    done, open_count = count_tasks(text)
    total = done + open_count
    if json_mode:
        sys.stdout.write(
            json.dumps({"total": total, "done": done, "open": open_count}) + "\n"
        )
    else:
        sys.stdout.write(
            "total=%d done=%d open=%d\n" % (total, done, open_count)
        )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
