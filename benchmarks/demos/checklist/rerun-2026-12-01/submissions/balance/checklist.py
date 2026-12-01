import json
import re
import sys

FENCE = re.compile(r"^( {0,3})(`{3,}|~{3,})(.*)$")
TASK = re.compile(r"^ {0,3}[-+*][ \t]+\[([ xX])\](?:[ \t]|$)")


def count(text):
    done = open_ = 0
    fence = None
    for line in text.split("\n"):
        if line.endswith("\r"):
            line = line[:-1]
        if fence is not None:
            char, n = fence
            m = FENCE.match(line)
            if m and m.group(2)[0] == char and len(m.group(2)) >= n and m.group(3).strip(" \t") == "":
                fence = None
            continue
        m = FENCE.match(line)
        if m and (m.group(2)[0] == "`" or m.group(2)[0] == "~"):
            fence = (m.group(2)[0], len(m.group(2)))
            continue
        t = TASK.match(line)
        if t:
            if t.group(1) == " ":
                open_ += 1
            else:
                done += 1
    return {"total": done + open_, "done": done, "open": open_}


def main(argv):
    path = None
    as_json = False
    for arg in argv:
        if arg == "--json":
            as_json = True
        elif path is None:
            path = arg
        else:
            print("usage: checklist.py [PATH|-] [--json]", file=sys.stderr)
            return 2
    try:
        if path is None or path == "-":
            data = sys.stdin.buffer.read()
        else:
            with open(path, "rb") as f:
                data = f.read()
        text = data.decode("utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        print(f"checklist: {exc}", file=sys.stderr)
        return 1
    res = count(text)
    if as_json:
        print(json.dumps(res))
    else:
        print(f"total={res['total']} done={res['done']} open={res['open']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
