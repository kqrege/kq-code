import argparse
import difflib
import fnmatch
import hashlib
import json
import math
import os
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CASES = ROOT / 'cases'
ARTIFACT_DIRS = ('.git', '__pycache__', '.pytest_cache')
MODES = ('balance', 'deep', 'economy', 'fast')
CONDITIONS = ('baseline', 'v1', *MODES, 'ponytail', 'caveman')
METRICS = ('elapsed_seconds', 'total_tokens', 'cost_usd', 'input_tokens', 'output_tokens', 'reasoning_tokens', 'cache_read_tokens', 'cache_write_tokens', 'tool_calls')


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def save(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + '\n', encoding='utf-8')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def cases():
    return sorted(p.name for p in CASES.iterdir() if (p / 'case.json').is_file())


def case_info(case):
    if case not in cases():
        raise ValueError(f'Unknown case: {case}')
    return CASES / case, load(CASES / case / 'case.json')


def instruction(condition, external=None):
    if condition == 'baseline':
        if external:
            raise ValueError('Baseline must have no skill.')
        return b''
    if condition in ('ponytail', 'caveman'):
        if not external:
            raise ValueError('Provide a pinned local SKILL.md with --skill-file.')
        return external.read_bytes()
    if external:
        raise ValueError('--skill-file is only for external conditions.')
    path = ROOT / 'baselines/kq-v1.md' if condition == 'v1' else ROOT.parent / 'skills' / f'kq-{condition}' / 'SKILL.md'
    return path.read_bytes()


def snapshot(folder):
    result = {}
    for p in folder.rglob('*'):
        rel = p.relative_to(folder)
        if any(part in ARTIFACT_DIRS for part in rel.parts):
            continue
        if p.is_symlink():
            result[rel.as_posix()] = ('link', os.readlink(p).encode())
        elif p.is_file():
            result[rel.as_posix()] = ('file', p.read_bytes())
    return result


def fingerprint(folder):
    data = [(name, kind, digest(content)) for name, (kind, content) in sorted(snapshot(folder).items())]
    return digest(json.dumps(data, separators=(',', ':')).encode())


def prepare(args):
    case_dir, info = case_info(args.case)
    run = args.out.resolve()
    if run.exists():
        raise ValueError(f'Output already exists: {run}')
    data = instruction(args.condition, args.skill_file)
    if data:
        text = data.decode('utf-8-sig').replace('\r\n', '\n')
        match = re.match(r'^---\n.*?\n---\s*\n', text, re.S)
        if match:
            text = text[match.end():]
        if not text.strip():
            raise ValueError('Empty skill instructions.')
    else:
        text = ''
    prompt = ('Use the following developer instructions for this task:\n\n' + text.strip() + '\n\n---\n\n' if text else '')
    prompt += 'Work only in the provided project directory. Make the requested changes and verify them when possible. Do not inspect the benchmark runner, grader, reference solution or other runs.\n\n' + info['prompt'] + '\n'
    run.mkdir(parents=True)
    shutil.copytree(case_dir / 'workspace', run / 'workspace', ignore=shutil.ignore_patterns(*ARTIFACT_DIRS))
    (run / 'prompt.md').write_text(prompt, encoding='utf-8')
    if data:
        (run / 'instructions.md').write_bytes(data)
    manifest = {'case': args.case, 'condition': args.condition, 'model': args.model, 'harness': args.harness, 'profile': args.profile, 'trial': args.trial, 'skill_sha256': digest(data), 'skill_bytes': len(data), 'prompt_sha256': digest((run / 'prompt.md').read_bytes()), 'case_sha256': fingerprint(case_dir), 'starter_sha256': fingerprint(run / 'workspace'), 'injection': 'prompt-body'}
    save(run / 'manifest.json', manifest)
    print(f'Workspace: {run / "workspace"}\nPrompt: {run / "prompt.md"}\nUse a fresh agent session, then run score.')


def scope(case_dir, workspace, info):
    old, new = snapshot(case_dir / 'workspace'), snapshot(workspace)
    changed = sorted(name for name in old.keys() | new.keys() if old.get(name) != new.get(name))
    violations = []
    added = removed = source_added = source_removed = 0
    for name in changed:
        before, after = old.get(name), new.get(name)
        permitted = name in info['allowed_changes'] or (before is None and '/' not in name and any(fnmatch.fnmatchcase(name, pat) for pat in info['allowed_new_tests']))
        if not permitted or after is None or after[0] != 'file':
            violations.append(name)
        b = before[1].decode('utf-8', errors='replace').splitlines() if before else []
        a = after[1].decode('utf-8', errors='replace').splitlines() if after else []
        delta = list(difflib.ndiff(b, a))
        plus, minus = sum(s.startswith('+ ') for s in delta), sum(s.startswith('- ') for s in delta)
        added += plus
        removed += minus
        if name == info['source']:
            source_added += plus
            source_removed += minus
    return {'changed_files': changed, 'scope_violations': violations, 'lines_added': added, 'lines_removed': removed, 'source_lines_added': source_added, 'source_lines_removed': source_removed}


def execute(cmd, cwd, timeout):
    try:
        env = os.environ.copy()
        env['PYTHONDONTWRITEBYTECODE'] = '1'
        p = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=timeout)
        output = p.stdout + p.stderr
        skipped = bool(re.search(r'skipped=[1-9]\d*|^# (?:skipped|todo) [1-9]\d*\s*$', output, re.M))
        return {'returncode': p.returncode, 'skipped': skipped, 'output': output}
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {'returncode': None, 'skipped': False, 'output': str(exc)}


def grade(case_dir, workspace, info, timeout=30):
    with tempfile.TemporaryDirectory(prefix='kq-grade-') as tmp:
        staged = Path(tmp) / 'workspace'
        shutil.copytree(workspace, staged, symlinks=True, ignore=shutil.ignore_patterns(*ARTIFACT_DIRS))
        if info['language'] == 'python':
            smoke = [sys.executable, '-E', '-B', 'test_smoke.py']
            hidden = [sys.executable, '-I', '-B', str(case_dir / 'grade.py'), str(staged)]
        else:
            smoke = ['node', '--test', 'smoke.test.mjs']
            hidden = ['node', str(case_dir / 'grade.mjs'), str(staged)]
        return {'smoke': execute(smoke, staged, timeout), 'hidden': execute(hidden, staged, timeout)}


def opencode_metrics(path, execution):
    source = 'OpenCode v2 step_finish events'
    unavailable = {'source': source, 'notes': 'Usage unavailable without a complete, successful OpenCode event stream.'}
    if execution['returncode'] != 0:
        return unavailable
    started = set()
    finished = {}
    calls = set()
    sessions = set()
    try:
        with path.open(encoding='utf-8') as stream:
            for line in stream:
                event = json.loads(line)
                kind = event['type']
                if kind in ('error', 'retry'):
                    return unavailable
                if kind not in ('step_start', 'step_finish', 'tool_use'):
                    continue
                session = event['sessionID']
                part = event['part']
                if not isinstance(session, str) or not session:
                    return unavailable
                sessions.add(session)
                msg = part['messageID']
                if not isinstance(msg, str) or not msg:
                    return unavailable
                if kind == 'tool_use':
                    call = part['id']
                    if not isinstance(call, str) or not call:
                        return unavailable
                    calls.add((msg, call))
                    continue
                if kind == 'step_start' and msg not in started:
                    started.add(msg)
                elif kind == 'step_finish' and msg in started and msg not in finished:
                    finished[msg] = part
                else:
                    return unavailable
        if len(sessions) != 1 or not finished or started != finished.keys() or next(reversed(finished.values()))['reason'] != 'stop':
            return unavailable
        totals = dict.fromkeys(('input_tokens', 'output_tokens', 'reasoning_tokens', 'cache_read_tokens', 'cache_write_tokens'), 0)
        costs = []
        for step in finished.values():
            tokens = step['tokens']
            counts = (tokens['input'], tokens['output'], tokens['reasoning'], tokens['cache']['read'], tokens['cache']['write'])
            if not any(counts) or any(type(count) is not int or count < 0 for count in counts):
                return unavailable
            for metric, count in zip(totals, counts):
                totals[metric] += count
            cost = step.get('cost')
            if isinstance(cost, (int, float)) and not isinstance(cost, bool) and math.isfinite(cost) and cost >= 0:
                costs.append(cost)
        total = sum(totals.values())
        estimated = math.fsum(costs) if len(costs) == len(finished) and any(costs) else None
        return {**totals, 'total_tokens': total, 'tool_calls': len(calls), 'cost_usd': estimated, 'source': source,
                'notes': 'Input excludes cache reads/writes and output excludes reasoning. Cost is a CLI estimate if available.'}
    except (KeyError, OSError, TypeError, ValueError, OverflowError):
        return unavailable


def metric_values(path, execution, event_log=None):
    values = {}
    origin = None
    metrics_sha256 = None
    if path:
        data = path.read_bytes()
        values = json.loads(data)
        origin = 'supplied-json'
        metrics_sha256 = digest(data)
    elif event_log and execution:
        values = opencode_metrics(event_log, execution)
        origin = 'opencode-v2'
    if not isinstance(values, dict):
        raise ValueError('Metrics must be a JSON object.')
    unknown = set(values) - set(METRICS) - {'source', 'notes'}
    if unknown:
        raise ValueError(f'Unknown metrics: {sorted(unknown)}')
    for name in METRICS:
        val = values.get(name)
        if val is not None and (isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(val) or val < 0):
            raise ValueError(f'Invalid metric: {name}')
    if execution and values.get('elapsed_seconds') is None:
        values['elapsed_seconds'] = execution['elapsed_seconds']
    return {**{k: values.get(k) for k in METRICS}, 'source': values.get('source'), 'notes': values.get('notes'), 'origin': origin, 'sha256': metrics_sha256}


def score(args):
    run = args.run.resolve()
    manifest = load(run / 'manifest.json')
    case_dir, info = case_info(manifest['case'])
    if manifest['case_sha256'] != fingerprint(case_dir) or manifest['starter_sha256'] != fingerprint(case_dir / 'workspace'):
        raise ValueError('Benchmark case changed since prepare; use the original revision.')
    if manifest['prompt_sha256'] != digest((run / 'prompt.md').read_bytes()):
        raise ValueError('Prepared prompt was modified.')
    if manifest['skill_bytes'] and manifest['skill_sha256'] != digest((run / 'instructions.md').read_bytes()):
        raise ValueError('Prepared instructions were modified.')
    workspace = run / 'workspace'
    execution = load(run / 'execution.json') if (run / 'execution.json').is_file() else None
    event_log = run / 'agent.jsonl'
    metrics = metric_values(args.metrics, execution, event_log)
    diff = scope(case_dir, workspace, info)
    if diff['scope_violations']:
        checks = {}
    else:
        checks = grade(case_dir, workspace, info, args.timeout)
    complete = bool(checks) and all(c['returncode'] is not None and not c['skipped'] for c in checks.values())
    if diff['scope_violations']:
        status = 'fail'
    elif not complete or (execution is None and event_log.exists()):
        status = 'incomplete'
    elif all(c['returncode'] == 0 for c in checks.values()) and (execution is None or execution['returncode'] == 0):
        status = 'pass'
    else:
        status = 'fail'
    report = {**manifest, **diff, 'status': status, 'checks': {k: {a: b for a, b in v.items() if a != 'output'} for k, v in checks.items()}, 'metrics': metrics, 'agent_exit': execution['returncode'] if execution else None, 'agent_error': execution.get('error') if execution else None}
    for name, check in checks.items():
        (run / f'{name}.log').write_text(check['output'], encoding='utf-8')
    save(run / 'result.json', report)
    print(f'{manifest["case"]} / {manifest["condition"]}: {status.upper()} | changed {len(diff["changed_files"])} files | +{diff["lines_added"]}/-{diff["lines_removed"]}')
    if diff['scope_violations']:
        print('Scope violations: ' + ', '.join(diff['scope_violations']))
    print(f'Result: {run / "result.json"}')
    return 0 if status == 'pass' else 1


def run_opencode(args):
    run = args.run.resolve()
    manifest = load(run / 'manifest.json')
    if manifest['harness'].lower() != 'opencode':
        raise ValueError('Run was not prepared with --harness opencode.')
    if (run / 'execution.json').exists() or (run / 'agent.jsonl').exists() or (run / 'result.json').exists():
        raise ValueError('Run already started or scored. Prepare a new run for another attempt.')
    prompt = (run / 'prompt.md').read_bytes()
    if digest(prompt) != manifest['prompt_sha256'] or fingerprint(run / 'workspace') != manifest['starter_sha256']:
        raise ValueError('Prompt or workspace differs from prepared run.')
    if args.timeout < 1:
        raise ValueError('Timeout must be positive.')
    exe = str(args.executable.resolve()) if args.executable else shutil.which('opencode')
    if not exe:
        raise ValueError('OpenCode CLI not found; install it or use --executable with the native binary.')
    if Path(exe).suffix.lower() in ('.bat', '.cmd'):
        raise ValueError('Pass the native opencode.exe path with --executable to avoid Windows batch wrappers.')
    cmd = [exe, 'run', '--standalone', '--format', 'json', '--model', manifest['model']]
    if args.agent:
        cmd += ['--agent', args.agent]
    env = {
        **os.environ,
        'OPENCODE_CONFIG_PROJECT_DISABLE': '1',
        'OPENCODE_DISABLE_CLAUDE_CODE': '1',
        'PWD': str(run / 'workspace'),
        'PYTHONDONTWRITEBYTECODE': '1',
    }
    start = time.monotonic()
    rc = None
    error = None
    try:
        with (run / 'agent.jsonl').open('xb') as stdout, (run / 'agent.stderr.log').open('wb') as stderr:
            p = subprocess.run(cmd, input=prompt, cwd=run / 'workspace', env=env, stdout=stdout, stderr=stderr, timeout=args.timeout)
            rc = p.returncode
    except FileExistsError:
        raise ValueError('Run already started. Prepare a new run for another attempt.') from None
    except subprocess.TimeoutExpired:
        error = f'OpenCode timed out after {args.timeout} seconds.'
    except OSError as exc:
        error = str(exc)
    save(run / 'execution.json', {'returncode': rc, 'elapsed_seconds': round(time.monotonic() - start, 3), 'error': error, 'agent': args.agent})
    print(f'OpenCode exit: {rc}; raw logs saved. Review them, record usage if available, then score.')
    return 0 if rc == 0 else 1


def report(args):
    paths = sorted(args.runs.rglob('result.json'))
    if not paths:
        raise ValueError('No result.json files found.')
    groups = defaultdict(list)
    seen = set()
    for p in paths:
        row = load(p)
        group = (row['model'], row['harness'], row['profile'], row['injection'])
        key = (*group, row['condition'], row['case'], row['trial'])
        if key in seen:
            raise ValueError(f'Duplicate run: {key}')
        seen.add(key)
        groups[group].append(row)
    lines = ['# Benchmark report', '', 'Generated from recorded runs. Pass = evaluator + scope checks + successful CLI exit when captured. Incomplete runs are not passes. Medians use only passed runs with the metric available. Comparisons use matching case/trial and identical case hashes; efficiency ratios use only pairs that both passed.', '']
    for (model, harness, profile, injection), rows in sorted(groups.items()):
        def safe(x):
            return str(x).replace('|', '\\|').replace('\n', ' ')
        lines += [f'## {safe(model)} / {safe(harness)} / {safe(profile)}', '', f'Activation: {safe(injection)}. Review raw logs, skill hashes and the documented experimental settings before publishing.', '']
        origins = sorted({row['metrics'].get('origin') or 'unrecorded' for row in rows if any(row['metrics'][key] is not None for key in ('total_tokens', 'cost_usd'))})
        if origins:
            lines += ['Usage provenance: ' + ', '.join(safe(origin) for origin in origins) + '.', '']
        if len(origins) > 1:
            lines += ['Mixed usage sources in one profile. Token and cost ratios require matching sources.', '']
        lines += ['| Condition | Pass / attempted | Incomplete | Median tokens (n) | Median USD (n) | Median seconds (n) |', '|---|---:|---:|---:|---:|---:|']
        by_condition = defaultdict(dict)
        for row in rows:
            by_condition[row['condition']][(row['case'], row['trial'])] = row
        def median(rs, key):
            vals = [r['metrics'][key] for r in rs if r['status'] == 'pass' and r['metrics'][key] is not None]
            return f'{statistics.median(vals):.6g} ({len(vals)})' if vals else '—'
        for cond, mapping in sorted(by_condition.items()):
            rs = list(mapping.values())
            ok = sum(r['status'] == 'pass' for r in rs)
            incomplete = sum(r['status'] == 'incomplete' for r in rs)
            lines.append(f'| {safe(cond)} | {ok}/{len(rs)} | {incomplete} | {median(rs,"total_tokens")} | {median(rs,"cost_usd")} | {median(rs,"elapsed_seconds")} |')
        lines += ['', '### Paired comparisons vs no-skill baseline', '', '| Condition | Matched pairs | Both pass | KQ/condition only pass | Baseline only pass | Tokens ratio (n) | Cost ratio (n) | Time ratio (n) |', '|---|---:|---:|---:|---:|---:|---:|---:|']
        baseline = by_condition.get('baseline', {})
        for cond, mapping in sorted(by_condition.items()):
            if cond == 'baseline':
                continue
            pairs = [(baseline[k], mapping[k]) for k in baseline.keys() & mapping.keys() if all(baseline[k][key] == mapping[k][key] for key in ('case_sha256', 'starter_sha256'))]
            both = [(a, b) for a, b in pairs if a['status'] == b['status'] == 'pass']
            wins = sum(a['status'] != 'pass' and b['status'] == 'pass' for a,b in pairs)
            losses = sum(a['status'] == 'pass' and b['status'] != 'pass' for a,b in pairs)
            def ratio(metric):
                eligible = [(a['metrics'][metric], b['metrics'][metric]) for a, b in both
                            if a['metrics'][metric] not in (None, 0) and b['metrics'][metric] is not None
                            and (metric == 'elapsed_seconds' or a['metrics'].get('origin') == b['metrics'].get('origin'))]
                return f'{sum(b for a,b in eligible)/sum(a for a,b in eligible):.3f} ({len(eligible)})' if eligible else '—'
            lines.append(f'| {safe(cond)} | {len(pairs)} | {len(both)} | {wins} | {losses} | {ratio("total_tokens")} | {ratio("cost_usd")} | {ratio("elapsed_seconds")} |')
        lines += ['', 'Ratios below 1 indicate lower measured usage/time on the eligible pairs; they do not establish superiority on failed or unmatched tasks. Review semantic quality and style separately.', '', '### Skill hashes', '']
        for cond, mapping in sorted(by_condition.items()):
            hashes = sorted({r['skill_sha256'] for r in mapping.values()})
            lines.append(f'- {safe(cond)}: ' + ', '.join(f'`{h}`' for h in hashes))
            if len(hashes) > 1:
                lines.append('  - Warning: multiple skill revisions in this group; split profiles before making comparative claims.')
        lines.append('')
    out = '\n'.join(lines) + '\n'
    if args.out:
        args.out.write_text(out, encoding='utf-8')
        print(f'Report: {args.out}')
    else:
        print(out)


def selftest(selected=None):
    selected = selected or cases()
    with tempfile.TemporaryDirectory(prefix='kq-fixture-test-') as tmp:
        root = Path(tmp)
        for case in selected:
            case_dir, info = case_info(case)
            workspace = root / case
            shutil.copytree(case_dir / 'workspace', workspace)
            initial = grade(case_dir, workspace, info)
            if any(c['returncode'] is None or c['skipped'] for c in initial.values()) or initial['hidden']['returncode'] == 0:
                raise RuntimeError(f'{case}: expected initial hidden-test failure with all checks executable: {initial}')
            shutil.copytree(case_dir / 'reference', workspace, dirs_exist_ok=True)
            final = grade(case_dir, workspace, info)
            if any(c['returncode'] != 0 or c['skipped'] for c in final.values()) or scope(case_dir, workspace, info)['scope_violations']:
                raise RuntimeError(f'{case}: reference did not pass: {final}')
            (workspace / 'unrelated.txt').write_text('unexpected', encoding='utf-8')
            if 'unrelated.txt' not in scope(case_dir, workspace, info)['scope_violations']:
                raise RuntimeError(f'{case}: scope guard missed unrelated file')
            print(f'PASS {case}: starter fails, reference passes, scope guard catches unrelated file')
    print(f'{len(selected)} fixture checks passed. No AI model was evaluated.')


def main():
    p = argparse.ArgumentParser(description='Reproducible, local KQ benchmark fixtures. Evaluate untrusted agent code only in an isolated environment.')
    sp = p.add_subparsers(dest='command', required=True)
    sp.add_parser('list')
    a = sp.add_parser('selftest')
    a.add_argument('--case', action='append', choices=cases(), help='Check only the selected fixture; may be repeated')
    a = sp.add_parser('prepare')
    a.add_argument('--case', choices=cases(), required=True)
    a.add_argument('--condition', choices=CONDITIONS, required=True)
    a.add_argument('--model', required=True, help='Exact model/provider ID')
    a.add_argument('--harness', default='opencode')
    a.add_argument('--profile', required=True, help='Identifier for fixed harness version, effort, cache policy and tool settings')
    a.add_argument('--trial', type=int, default=1)
    a.add_argument('--out', type=Path, required=True)
    a.add_argument('--skill-file', type=Path)
    a = sp.add_parser('run-opencode')
    a.add_argument('run', type=Path)
    a.add_argument('--agent')
    a.add_argument('--executable', type=Path, help='Path to the native OpenCode binary')
    a.add_argument('--timeout', type=int, default=600)
    a = sp.add_parser('score')
    a.add_argument('run', type=Path)
    a.add_argument('--metrics', type=Path)
    a.add_argument('--timeout', type=int, default=30)
    a = sp.add_parser('report')
    a.add_argument('runs', type=Path)
    a.add_argument('--out', type=Path)
    args = p.parse_args()
    try:
        if args.command == 'list':
            for case in cases():
                _, info = case_info(case)
                print(f'{case}: {info["title"]} ({info["category"]})')
        elif args.command == 'selftest':
            selftest(args.case)
        elif args.command == 'prepare':
            if args.trial < 1:
                raise ValueError('Trial must be positive.')
            prepare(args)
        elif args.command == 'run-opencode':
            return run_opencode(args)
        elif args.command == 'score':
            return score(args)
        else:
            report(args)
    except (OSError, ValueError, RuntimeError) as exc:
        print(f'Error: {exc}', file=sys.stderr)
        return 2
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
