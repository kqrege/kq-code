import argparse
import json
import re
import sys

TASK = re.compile(r" {0,3}[-+*][ \t]+\[([ xX])\](?:[ \t]|$)")
FENCE = re.compile(r" {0,3}(`{3,}|~{3,})(.*)")


def count(text):
    total = done = 0
    fence = None
    for line in text.split("\n"):
        line = line.rstrip("\r")
        if fence:
            m = FENCE.match(line)
            if (m and m.group(1)[0] == fence[0]
                    and len(m.group(1)) >= len(fence)
                    and not m.group(2).strip(" \t")):
                fence = None
            continue
        m = FENCE.match(line)
        if m:
            fence = m.group(1)
            continue
        m = TASK.match(line)
        if m:
            total += 1
            if m.group(1) in "xX":
                done += 1
    return {"total": total, "done": done, "open": total - done}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path", nargs="?", default="-")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    if args.path == "-":
        try:
            text = sys.stdin.buffer.read().decode("utf-8", "replace")
        except OSError as e:
            print(f"checklist: cannot read standard input: {e}", file=sys.stderr)
            return 1
    else:
        try:
            with open(args.path, "rb") as f:
                text = f.read().decode("utf-8", "replace")
        except OSError as e:
            print(f"checklist: cannot read {args.path}: {e}", file=sys.stderr)
            return 1
    c = count(text)
    if args.json:
        print(json.dumps(c))
    else:
        print(f"total={c['total']} done={c['done']} open={c['open']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
