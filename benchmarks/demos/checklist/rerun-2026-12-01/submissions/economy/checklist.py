import argparse
import json
import re
import sys

TASK = re.compile(r'^ {0,3}[-+*][ \t]+\[([ xX])\](?:[ \t]|$)')
FENCE = re.compile(r'^( {0,3})(`{3,}|~{3,})(.*)$')


def count(text):
    done = open_ = 0
    fence = None
    for line in text.split('\n'):
        m = FENCE.match(line)
        if fence is None:
            if m:
                fence = (m.group(2)[0], len(m.group(2)))
                continue
            t = TASK.match(line)
            if t:
                if t.group(1) == ' ':
                    open_ += 1
                else:
                    done += 1
        else:
            if m and m.group(2)[0] == fence[0] and len(m.group(2)) >= fence[1] \
                    and m.group(3).strip(' \t') == '':
                fence = None
    return done, open_


def main(argv=None):
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument('path', nargs='?', default='-')
    parser.add_argument('--json', action='store_true')
    args, unknown = parser.parse_known_args(argv)
    if unknown:
        parser.error('unrecognized arguments: ' + ' '.join(unknown))
    try:
        if args.path in (None, '-'):
            data = sys.stdin.buffer.read()
        else:
            with open(args.path, 'rb') as f:
                data = f.read()
        text = data.decode('utf-8')
    except (OSError, UnicodeDecodeError) as e:
        print(f'checklist: {e}', file=sys.stderr)
        return 1
    done, open_ = count(text)
    if args.json:
        print(json.dumps({'total': done + open_, 'done': done, 'open': open_}))
    else:
        print(f'total={done + open_} done={done} open={open_}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
