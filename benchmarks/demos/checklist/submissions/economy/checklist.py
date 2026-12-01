import argparse
import json
import re
import sys

TASK = re.compile(r"^ {0,3}[-+*][ \t]+\[( |x|X)\](?:[ \t]|$)")
OPEN = re.compile(r"^ {0,3}(`{3,}|~{3,})[^`~]*$")


def count(text):
    total = done = 0
    fence = None
    for line in text.splitlines():
        if fence:
            m = re.match(r"^ {0,3}(" + re.escape(fence[0]) + r"{" + str(len(fence)) + r",})[ \t]*$", line)
            if m:
                fence = None
            continue
        m = OPEN.match(line)
        if m:
            fence = m.group(1)
            continue
        t = TASK.match(line)
        if t:
            total += 1
            if t.group(1) != " ":
                done += 1
    return total, done, total - done


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path", nargs="?", default="-")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    try:
        if args.path == "-":
            data = sys.stdin.buffer.read()
        else:
            with open(args.path, "rb") as f:
                data = f.read()
        text = data.decode("utf-8")
    except (OSError, UnicodeDecodeError) as e:
        print(f"checklist: {e}", file=sys.stderr)
        return 1
    total, done, open_ = count(text)
    if args.json:
        print(json.dumps({"total": total, "done": done, "open": open_}))
    else:
        print(f"total={total} done={done} open={open_}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
