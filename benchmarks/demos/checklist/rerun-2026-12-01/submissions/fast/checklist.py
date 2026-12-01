import json
import re
import sys

TASK = re.compile(r"^ {0,3}[-+*][ \t]+\[([ xX])\](?:[ \t]|$)")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")


def count(text):
    done = total = 0
    fence = None
    for line in text.split("\n"):
        if line.endswith("\r"):
            line = line[:-1]
        if fence is not None:
            m = FENCE.match(line)
            if m:
                run, rest = m.group(1), m.group(2)
                if run[0] == fence[0] and len(run) >= len(fence) and rest.strip(" \t") == "":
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
    return total, done


def main(argv):
    path = None
    as_json = False
    for arg in argv:
        if arg == "--json":
            as_json = True
        elif path is None:
            path = arg
        else:
            print(f"checklist: unexpected argument: {arg}", file=sys.stderr)
            return 2
    try:
        if path is None or path == "-":
            text = sys.stdin.buffer.read().decode("utf-8")
        else:
            with open(path, "rb") as f:
                text = f.read().decode("utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        print(f"checklist: {exc}", file=sys.stderr)
        return 1
    total, done = count(text)
    if as_json:
        print(json.dumps({"total": total, "done": done, "open": total - done}))
    else:
        print(f"total={total} done={done} open={total - done}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
