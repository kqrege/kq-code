import contextlib
import importlib.util
import io
import json
import py_compile
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import bench


class RunnerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.case = '01-local-fix'
        self.case_dir, self.info = bench.case_info(self.case)

    def prepare(self, condition, name=None, trial=1, skill_file=None):
        out = self.root / (name or condition)
        args = SimpleNamespace(case=self.case, condition=condition, model='test/model', harness='opencode', profile='test-profile', trial=trial, out=out, skill_file=skill_file)
        with contextlib.redirect_stdout(io.StringIO()):
            bench.prepare(args)
        return out

    def fix(self, run):
        shutil.copytree(self.case_dir / 'reference', run / 'workspace', dirs_exist_ok=True)

    def score(self, run, metrics=None):
        path = None
        if metrics is not None:
            path = run / 'metrics.json'
            bench.save(path, metrics)
        with contextlib.redirect_stdout(io.StringIO()):
            code = bench.score(SimpleNamespace(run=run, metrics=path, timeout=30))
        return code, bench.load(run / 'result.json')

    def report(self):
        output = self.root / 'report.md'
        with contextlib.redirect_stdout(io.StringIO()):
            bench.report(SimpleNamespace(runs=self.root, out=output))
        return output.read_text(encoding='utf-8')

    def test_prepare_preserves_baseline_and_skill_hash(self):
        baseline, deep = self.prepare('baseline'), self.prepare('deep')
        self.assertNotIn('Operating policy', (baseline / 'prompt.md').read_text())
        self.assertIn('Operating policy: Deep', (deep / 'prompt.md').read_text())
        self.assertEqual(bench.load(deep / 'manifest.json')['skill_sha256'], bench.digest((deep / 'instructions.md').read_bytes()))
        self.assertEqual(bench.fingerprint(baseline / 'workspace'), bench.fingerprint(deep / 'workspace'))
        with self.assertRaises(ValueError):
            self.prepare('baseline')

    def test_external_skill_requires_file(self):
        with self.assertRaises(ValueError):
            self.prepare('ponytail')
        path = self.root / 'external.md'
        path.write_text('---\nname: external\ndescription: test\n---\n\nExternal body.', encoding='utf-8')
        run = self.prepare('ponytail', skill_file=path)
        prompt = (run / 'prompt.md').read_text()
        self.assertIn('External body.', prompt)
        self.assertNotIn('name: external', prompt)

    def test_score_fails_then_passes_and_preserves_nulls(self):
        run = self.prepare('fast')
        rc, initial = self.score(run)
        self.assertEqual((rc, initial['status']), (1, 'fail'))
        self.fix(run)
        rc, final = self.score(run, {'total_tokens': 100, 'cost_usd': None})
        self.assertEqual((rc, final['status']), (0, 'pass'))
        self.assertEqual(final['metrics']['total_tokens'], 100)
        self.assertIsNone(final['metrics']['cost_usd'])
        self.assertIsNone(final['metrics']['elapsed_seconds'])
        self.assertEqual(final['changed_files'], ['inventory.py'])
        self.assertGreater(final['source_lines_added'], 0)
        self.assertTrue((run / 'hidden.log').exists())

    def test_scope_and_prompt_integrity(self):
        run = self.prepare('balance')
        self.fix(run)
        (run / 'workspace/test_smoke.py').write_text('pass\n', encoding='utf-8')
        rc, result = self.score(run)
        self.assertEqual((rc, result['status']), (1, 'fail'))
        self.assertIn('test_smoke.py', result['scope_violations'])
        self.assertEqual(result['checks'], {})
        (run / 'prompt.md').write_text('tampered', encoding='utf-8')
        with self.assertRaises(ValueError):
            self.score(run)

    def test_metrics_and_paired_report(self):
        base, econ = self.prepare('baseline'), self.prepare('economy')
        for run, tokens, cost, seconds in ((base, 1000, 0.02, 10), (econ, 500, 0.01, 12)):
            self.fix(run)
            _, result = self.score(run, {'total_tokens': tokens, 'cost_usd': cost, 'elapsed_seconds': seconds})
            self.assertEqual(result['metrics']['origin'], 'supplied-json')
            self.assertEqual(result['metrics']['sha256'], bench.digest((run / 'metrics.json').read_bytes()))
        failed = self.prepare('economy', 'econ2', trial=2)
        self.score(failed, {'total_tokens': 10})
        out = self.report()
        self.assertIn('| economy | 1/2 | 0 | 500 (1)', out)
        self.assertIn('| economy | 1 | 1 | 0 | 0 | 0.500 (1) | 0.500 (1) | 1.200 (1) |', out)
        result_path = base / 'result.json'
        result = bench.load(result_path)
        result['metrics']['origin'] = 'opencode-v2'
        bench.save(result_path, result)
        out = self.report()
        self.assertIn('Usage provenance: opencode-v2, supplied-json.', out)
        self.assertIn('| economy | 1 | 1 | 0 | 0 | — | — | 1.200 (1) |', out)
        with self.assertRaises(ValueError):
            self.score(base, {'total_tokens': -1})
        with self.assertRaises(ValueError):
            self.score(base, {'cost_usd': True})

    def test_duplicate_report_rejected(self):
        run = self.prepare('baseline')
        self.fix(run)
        self.score(run)
        shutil.copytree(run, self.root / 'duplicate')
        with self.assertRaises(ValueError):
            self.report()

    def test_opencode_command_and_elapsed_mock(self):
        run = self.prepare('balance')
        args = SimpleNamespace(run=run, agent='build', timeout=60, executable=None)
        with patch.object(bench.shutil, 'which', return_value='/fake/opencode'), patch.object(bench.subprocess, 'run', return_value=SimpleNamespace(returncode=0)) as invoke, contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(bench.run_opencode(args), 0)
        self.assertEqual(invoke.call_args.args[0], ['/fake/opencode', 'run', '--standalone', '--format', 'json', '--model', 'test/model', '--agent', 'build'])
        kwargs = invoke.call_args.kwargs
        self.assertEqual(kwargs['input'], (run / 'prompt.md').read_bytes())
        workspace = (run / 'workspace').resolve()
        self.assertEqual(kwargs['cwd'], workspace)
        self.assertEqual(kwargs['env']['OPENCODE_DISABLE_CLAUDE_CODE'], '1')
        self.assertEqual(kwargs['env']['OPENCODE_CONFIG_PROJECT_DISABLE'], '1')
        self.assertEqual(kwargs['env']['PWD'], str(workspace))
        self.assertEqual(kwargs['env']['PYTHONDONTWRITEBYTECODE'], '1')
        self.fix(run)
        rc, result = self.score(run)
        self.assertEqual(rc, 0)
        self.assertGreaterEqual(result['metrics']['elapsed_seconds'], 0)
        self.assertEqual(result['agent_exit'], 0)


    def test_opencode_metrics_require_complete_session(self):
        path = self.root / 'agent.jsonl'
        execution = {'returncode': 0, 'elapsed_seconds': 2}
        tokens = {'input': 50, 'output': 7, 'reasoning': 3, 'cache': {'read': 20, 'write': 10}}
        events = [
            ('step_start', {'messageID': 'msg1'}),
            ('tool_use', {'id': 'tool1', 'messageID': 'msg1'}),
            ('tool_use', {'id': 'tool1', 'messageID': 'msg1'}),
            ('step_finish', {'messageID': 'msg1', 'reason': 'tool-calls', 'tokens': tokens, 'cost': .01}),
            ('step_start', {'messageID': 'msg2'}),
            ('tool_use', {'id': 'tool1', 'messageID': 'msg2'}),
            ('step_finish', {'messageID': 'msg2', 'reason': 'stop', 'tokens': tokens, 'cost': .02}),
        ]
        def write(rows):
            path.write_text(''.join(json.dumps({'type': kind, 'sessionID': 'ses1', 'part': part}) + '\n' for kind, part in rows), encoding='utf-8')
        write(events)
        metrics = bench.metric_values(None, execution, path)
        self.assertEqual(metrics['total_tokens'], 180)
        self.assertEqual(metrics['input_tokens'], 100)
        self.assertEqual(metrics['output_tokens'], 14)
        self.assertEqual(metrics['reasoning_tokens'], 6)
        self.assertEqual(metrics['cache_read_tokens'], 40)
        self.assertEqual(metrics['cache_write_tokens'], 20)
        self.assertEqual(metrics['tool_calls'], 2)
        self.assertEqual(metrics['origin'], 'opencode-v2')
        self.assertAlmostEqual(metrics['cost_usd'], .03)
        for rejected in (events[:-1], events + [('error', {})], [('retry', {}), *events]):
            write(rejected)
            metrics = bench.metric_values(None, execution, path)
            self.assertEqual(metrics['elapsed_seconds'], 2)
            self.assertIsNone(metrics['total_tokens'])
            self.assertIsNone(metrics['cost_usd'])


    def test_interrupted_opencode_run_cannot_pass_or_restart(self):
        run = self.prepare('baseline')
        self.fix(run)
        (run / 'agent.jsonl').touch()
        rc, result = self.score(run)
        self.assertEqual(rc, 1)
        self.assertEqual(result['status'], 'incomplete')
        with self.assertRaisesRegex(ValueError, 'already started or scored'):
            bench.run_opencode(SimpleNamespace(run=run))

    def test_opencode_cannot_start_after_manual_score(self):
        run = self.prepare('baseline')
        self.fix(run)
        rc, result = self.score(run)
        self.assertEqual(rc, 0)
        self.assertEqual(result['status'], 'pass')
        with self.assertRaisesRegex(ValueError, 'already started or scored'):
            bench.run_opencode(SimpleNamespace(run=run))


    def test_grading_ignores_forged_bytecode(self):
        run = self.prepare('baseline')
        workspace = run / 'workspace'
        source = self.info['source']
        cache = Path(importlib.util.cache_from_source(str(workspace / source)))
        cache.parent.mkdir()
        py_compile.compile(str(self.case_dir / 'reference' / source), cfile=str(cache), doraise=True,
                           invalidation_mode=py_compile.PycInvalidationMode.UNCHECKED_HASH)
        original = bench.execute([sys.executable, '-I', '-B', str(self.case_dir / 'grade.py'), str(workspace)], workspace, 30)
        self.assertEqual(original['returncode'], 0)
        rc, result = self.score(run)
        self.assertEqual(rc, 1)
        self.assertEqual(result['status'], 'fail')
        self.assertEqual(result['changed_files'], [])


if __name__ == '__main__':
    unittest.main()
