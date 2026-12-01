import json
import re
import sys

TASK = re.compile(r'^ {0,3}[-+*][ \t]+\[([ xX])\](?=[ \t]|$)')
FENCE = re.compile(r'^ {0,3}(`{3,}|~{3,})')


def count(text):
    done = open_ = 0
    fence = None
    for line in text.split('\n'):
        line = line.rstrip('\r')
        if fence is not None:
            ch, n = fence
            m = re.match(r'^ {0,3}(%s{%d,})[ \t]*$' % (re.escape(ch), n), line)
            if m:
                fence = None
            continue
        m = FENCE.match(line)
        if m:
            run = m.group(1)
            fence = (run[0], len(run))
            continue
        t = TASK.match(line)
        if t:
            if t.group(1) == ' ':
                open_ += 1
            else:
                done += 1
    return done, open_


def main(argv):
    path = None
    as_json = False
    for arg in argv:
        if arg == '--json':
            as_json = True
        elif path is None:
            path = arg
        else:
            sys.stderr.write('usage: checklist.py [PATH|-] [--json]\n')
            return 2
    try:
        if path is None or path == '-':
            data = sys.stdin.buffer.read()
        else:
            with open(path, 'rb') as f:
                data = f.read()
        text = data.decode('utf-8')
    except (OSError, UnicodeDecodeError) as exc:
        sys.stderr.write('checklist.py: %s\n' % exc)
        return 1
    done, open_ = count(text)
    total = done + open_
    if as_json:
        sys.stdout.write(json.dumps({'total': total, 'done': done, 'open': open_}) + '\n')
    else:
        sys.stdout.write('total=%d done=%d open=%d\n' % (total, done, open_))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
