import argparse
import json
import re
import sys

BULLET = re.compile(r"^ {0,3}[-+*][ \t]+\[( |[xX])\](?:[ \t]|$)")
FENCE = re.compile(r"^( {0,3})(`{3,}|~{3,})")


def count(lines):
    done = pending = 0
    fence = None
    for line in lines:
        m = FENCE.match(line)
        if fence is None:
            if m:
                fence = m.group(2)
                continue
            b = BULLET.match(line)
            if b:
                if b.group(1) == " ":
                    pending += 1
                else:
                    done += 1
        elif (
            m
            and m.group(2)[0] == fence[0]
            and len(m.group(2)) >= len(fence)
            and not line[m.end():].strip(" \t")
        ):
            fence = None
    return done, pending


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("path", nargs="?", default="-")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        if args.path == "-":
            text = sys.stdin.buffer.read().decode("utf-8")
        else:
            with open(args.path, "r", encoding="utf-8") as f:
                text = f.read()
    except (OSError, UnicodeDecodeError) as e:
        print(f"checklist: {args.path}: {e}", file=sys.stderr)
        return 1
    done, pending = count(text.splitlines())
    total = done + pending
    if args.json:
        print(json.dumps({"total": total, "done": done, "open": pending}))
    else:
        print(f"total={total} done={done} open={pending}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
