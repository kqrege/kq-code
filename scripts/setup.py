import argparse
import os
import re
import shutil
import sys
import tempfile
from contextlib import ExitStack
from pathlib import Path
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
MODES = ('balance', 'deep', 'economy', 'fast')
HOSTS = ('opencode', 'codex', 'claude-code')
START = b'<!-- kq-code:begin -->'
END = b'<!-- kq-code:end -->'
BLOCK = re.compile(rb'(?:\r\n\r\n|\n\n)' + re.escape(START) + rb'\r?\n.*?' + re.escape(END) + rb'\r?\n', re.S)


def locations(agent, config_dir=None, skills_dir=None):
    home = Path.home()
    if agent == 'opencode':
        config = Path(os.environ.get('XDG_CONFIG_HOME') or home / '.config') / 'opencode'
        default_skills = config / 'skills'
    elif agent == 'codex':
        config = Path(os.environ.get('CODEX_HOME') or home / '.codex')
        default_skills = home / '.agents' / 'skills'
    else:
        config = Path(os.environ.get('CLAUDE_CONFIG_DIR') or home / '.claude')
        default_skills = config / 'skills'
    config = Path(config_dir).expanduser() if config_dir else config.expanduser()
    skills = Path(skills_dir).expanduser() if skills_dir else (config / 'skills' if config_dir and agent != 'codex' else default_skills.expanduser())
    rules = [config / ('CLAUDE.md' if agent == 'claude-code' else 'AGENTS.md')]
    if agent == 'codex':
        rules.append(config / 'AGENTS.override.md')
    return config, skills, rules


def read_rule(path):
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise ValueError(f'Not a regular instruction file: {path}. Edit it manually.')
    data = path.read_bytes() if path.exists() else b''
    if data.count(START) != data.count(END) or data.count(START) > 1:
        raise ValueError(f'Malformed KQ markers in {path}; repair manually.')
    matches = list(BLOCK.finditer(data))
    if len(matches) != data.count(START):
        raise ValueError(f'Modified KQ block in {path}; repair manually.')
    return data, BLOCK.sub(b'', data)


def activation(edition, skill, clean):
    name = f'kq-{edition}'
    path = skill / 'SKILL.md'
    body = (f'## KQ Code: {name}\n'
            f'For coding tasks, load `{name}` using the native skill mechanism before implementation. '
            f'If that mechanism is unavailable but file access is permitted, read `{path.as_posix()}` directly. '
            'If the user explicitly selects another installed KQ edition, load only that edition instead. '
            'Respect current user instructions, repository requirements and tool permissions. '
            'Do not stack KQ editions or load KQ for unrelated tasks. If loading fails, report it rather than claiming activation.\n')
    first_newline = re.search(rb'\r?\n', clean)
    newline = first_newline.group() if first_newline else b'\n'
    block = b'\n\n' + START + b'\n' + body.encode('utf-8') + END + b'\n'
    return block.replace(b'\n', newline)


def snapshot(folder):
    if not folder.is_dir() or folder.is_symlink():
        raise ValueError(f'Not a regular skill directory: {folder}')
    contents = {}
    for path in folder.rglob('*'):
        if path.is_symlink() or (not path.is_file() and not path.is_dir()):
            raise ValueError(f'Unexpected file or link: {path}. Manage manually.')
        if path.is_file():
            contents[path.relative_to(folder)] = path.read_bytes()
    return contents


def backup(path, config):
    dest = config / 'kq-code-backups' / uuid4().hex / path.name
    dest.parent.mkdir(parents=True, exist_ok=False)
    if path.is_dir():
        shutil.copytree(path, dest)
    else:
        shutil.copy2(path, dest)
    print(f'Backup: {dest}')
    return dest


def write_rule(path, old, new, config, *, rollback=None):
    if old == new:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    saved = backup(path, config) if path.exists() else None
    file = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
    temp = Path(file.name)
    try:
        with file:
            file.write(new)
        if saved is not None:
            shutil.copymode(saved, temp)
        temp.replace(path)
        if rollback is not None:
            if saved is None:
                rollback.callback(path.unlink, missing_ok=True)
            else:
                rollback.callback(saved.replace, path)
    finally:
        temp.unlink(missing_ok=True)
    print(f'Updated: {path}')


def run(args):
    config, skills, rules = locations(args.agent, args.config_dir, args.skills_dir)
    src = ROOT / 'skills' / f'kq-{args.edition}'
    dst = skills / src.name
    data = {path: read_rule(path) for path in rules} if args.action != 'install' or args.always_on else {}
    active = rules[-1] if len(rules) == 2 and data.get(rules[-1], (b'',))[0].strip() else rules[0]
    if args.action == 'status':
        for mode in MODES:
            path = skills / f'kq-{mode}' / 'SKILL.md'
            print(f'{mode}: {"present" if path.is_file() else "not found"} ({path})')
        for path, (old, clean) in data.items():
            match = BLOCK.search(old)
            block = re.search(rb'## KQ Code: (kq-[a-z]+)', match.group()) if match else None
            print(f'{path}: {block.group(1).decode() if block else "no managed activation"}' + (' (selected global rules file)' if path == active else ' (inactive override/base)'))
        print('Filesystem check only. Verify activation in a fresh agent session.')
        return
    if args.action == 'disable':
        for path, (old, clean) in data.items():
            if old != clean:
                if args.dry_run:
                    print(f'Would remove managed activation: {path}')
                else:
                    write_rule(path, old, clean, config)
        print('Skills remain installed. No unrelated instructions removed.')
        return
    if dst.is_symlink():
        raise ValueError(f'{dst} is a symlink; update with the installer that created it.')
    exists = dst.exists()
    same = exists and snapshot(src) == snapshot(dst)
    if exists and not same and not args.replace:
        raise ValueError(f'{dst} differs. Review it, then use --replace to back up and replace it.')
    print(f'{"Already installed" if same else "Install"}: {dst}')
    if args.always_on:
        print(f'Default coding activation: {active}')
    if args.dry_run:
        print('Dry run: no files changed.')
        return
    with ExitStack() as resources, ExitStack() as rollback:
        if not same:
            skills.mkdir(parents=True, exist_ok=True)
            staging = Path(resources.enter_context(tempfile.TemporaryDirectory(prefix='.kq-stage-', dir=skills)))
            staged = staging / src.name
            shutil.copytree(src, staged)
            if exists:
                backup(dst, config)
                previous = staging / 'previous'
                dst.rename(previous)
                rollback.callback(previous.rename, dst)
            staged.rename(dst)
            rollback.callback(dst.rename, staged)
        if args.always_on:
            for path, (old, clean) in data.items():
                new = clean + activation(args.edition, dst.absolute(), clean) if path == active else clean
                write_rule(path, old, new, config, rollback=rollback)
        rollback.pop_all()
    print('Restart the agent and verify a skill-load event. Global discovery is not proof of activation.')


def main():
    parser = argparse.ArgumentParser(description='Install KQ Code for one local coding agent. No network or provider changes.')
    parser.add_argument('action', choices=('install', 'status', 'disable'))
    parser.add_argument('--agent', choices=HOSTS, required=True)
    parser.add_argument('--edition', choices=MODES, default='balance')
    parser.add_argument('--always-on', action='store_true', help='Opt in to a persistent default for coding tasks.')
    parser.add_argument('--replace', action='store_true', help='Back up and replace a changed copy of the selected edition.')
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--config-dir', type=Path, help='Override the global rules directory for custom profiles.')
    parser.add_argument('--skills-dir', type=Path, help='Override the global skill discovery directory.')
    args = parser.parse_args()
    try:
        run(args)
    except (OSError, ValueError) as exc:
        print(f'KQ setup: {exc}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
