import json
import re
import sys

BULLET = re.compile(r" {0,3}[-+*][ \t]+\[([ xX])\](?=[ \t]|$)")
FENCE = re.compile(r"( {0,3})(`{3,}|~{3,})([^`~]*)")


def count(text):
    done = open_ = 0
    fence = None
    for line in text.splitlines():
        if fence:
            m = FENCE.match(line)
            if m and m.group(2)[0] == fence[0] and len(m.group(2)) >= fence[1] and not m.group(3).strip(" \t"):
                fence = None
            continue
        m = FENCE.match(line)
        if m:
            fence = (m.group(2)[0], len(m.group(2)))
            continue
        m = BULLET.match(line)
        if m:
            if m.group(1) == " ":
                open_ += 1
            else:
                done += 1
    return {"total": done + open_, "done": done, "open": open_}


def main(argv):
    as_json = "--json" in argv[1:]
    paths = [a for a in argv[1:] if a != "--json"]
    if len(paths) > 1:
        print("usage: checklist.py [PATH|-] [--json]", file=sys.stderr)
        return 2
    path = paths[0] if paths else None
    try:
        if path is None or path == "-":
            data = sys.stdin.buffer.read()
        else:
            with open(path, "rb") as f:
                data = f.read()
        text = data.decode("utf-8-sig")
    except (OSError, UnicodeDecodeError) as e:
        print(f"checklist: {e}", file=sys.stderr)
        return 1
    r = count(text)
    if as_json:
        print(json.dumps(r))
    else:
        print(f"total={r['total']} done={r['done']} open={r['open']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
