"""Regression tests for the validators and isolated fixture inputs."""

import json
import shutil
import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import yaml

from evaluate import file_changes, load_cases, score, snapshot
from run_codex import command_evidence, parse_events, redact_capture
from validate import ROOT, frontmatter, links, load_yaml, validate_scripts


class ValidatorTests(unittest.TestCase):
    def test_duplicate_yaml_keys_are_rejected(self):
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            load_yaml('description: good\ndescription: ignored\n')

    def test_malformed_yaml_cannot_be_loaded(self):
        with self.assertRaises(yaml.YAMLError):
            load_yaml('route: [invalid')

    def test_frontmatter_must_match_folder(self):
        with TemporaryDirectory() as temp:
            path = Path(temp) / 'SKILL.md'
            path.write_text('---\nname: wrong-directory\ndescription: Test\n---\n# Body\n')
            with self.assertRaisesRegex(ValueError, 'match its directory'):
                frontmatter(path)

    def test_reference_with_broken_target_fails(self):
        with TemporaryDirectory() as temp:
            directory = Path(temp)
            path = directory / 'SKILL.md'
            path.write_text('[reference](references/absent.md)\n')
            with self.assertRaisesRegex(ValueError, 'invalid local link'):
                links(path, directory)

    def test_reference_cannot_escape_skill_through_symlink(self):
        with TemporaryDirectory() as temp:
            directory = Path(temp)
            skill = directory / 'sample'
            skill.mkdir()
            outside = directory / 'outside.md'
            outside.touch()
            (skill / 'reference.md').symlink_to(outside)
            path = skill / 'SKILL.md'
            path.write_text('[reference](reference.md)\n')
            with self.assertRaisesRegex(ValueError, 'invalid local link'):
                links(path, skill)

    def test_invalid_script_syntax_fails(self):
        with TemporaryDirectory() as temp:
            directory = Path(temp)
            (directory / 'scripts').mkdir()
            (directory / 'scripts/bad.py').write_text('def broken(:\n')
            with self.assertRaises(SyntaxError):
                validate_scripts(directory)

    def test_repository_yaml_and_fixture_json(self):
        fixture = ROOT / 'evals/fixtures'
        paths = [*fixture.rglob('*.yml'), *fixture.rglob('*.yaml'), *ROOT.glob('.github/workflows/*.yml')]
        self.assertTrue(paths)
        for path in paths:
            with self.subTest(path=path):
                self.assertIsInstance(load_yaml(path.read_text()), dict)
        for path in fixture.rglob('*.json'):
            with self.subTest(path=path):
                self.assertIsInstance(json.loads(path.read_text()), dict)

    @unittest.skipUnless(shutil.which('node'), 'Node.js unavailable')
    def test_fixture_javascript_syntax(self):
        for path in (ROOT / 'evals/fixtures').rglob('*.js'):
            with self.subTest(path=path):
                subprocess.run(['node', '--check', path], check=True, timeout=15)


class EvaluationTests(unittest.TestCase):
    def test_catalog_has_positive_negative_ambiguous_and_overlap_cases(self):
        cases = load_cases()
        self.assertTrue({'route-new', 'route-negative-frontend', 'route-ambiguous', 'route-overlapping'} <= set(cases))

    def test_held_out_cases_are_separate_from_development_cases(self):
        cases = load_cases()
        held = {case['id'] for case in cases.values() if case['partition'] == 'held-out'}
        self.assertEqual(held, {'held-module-scope', 'held-cache-context', 'held-solver-isolation'})
        self.assertEqual(cases['audit-campus-security']['partition'], 'development')

    def test_incomplete_evaluation_is_not_scored(self):
        runs = [{'variant': 'revised', 'session': 'fixture-1', 'case': 'route-new',
                 'status': 'blocked', 'evidence': 'No model available.'}]
        summary = score(load_cases(), runs)['revised']
        self.assertEqual(summary['run_counts']['blocked'], 1)
        self.assertIsNone(summary['pass_rates']['trigger'])

    def test_graded_runs_require_complete_evidence(self):
        runs = [{'variant': 'revised', 'session': 'fixture-1', 'case': 'route-new',
                 'grades': {}, 'evidence': 'Response recorded.'}]
        with self.assertRaisesRegex(ValueError, 'incomplete criterion grades'):
            score(load_cases(), runs)

    def test_codex_trace_retains_last_response_and_usage(self):
        lines = [
            {'type': 'item.completed', 'item': {'type': 'agent_message', 'text': 'draft'}},
            {'type': 'item.completed', 'item': {'type': 'agent_message', 'text': 'answer'}},
            {'type': 'turn.completed', 'usage': {'input_tokens': 10, 'output_tokens': 5}},
        ]
        events, usage, answer = parse_events('\n'.join(json.dumps(line) for line in lines))
        self.assertEqual(events, lines)
        self.assertEqual(usage, {'input_tokens': 10, 'output_tokens': 5})
        self.assertEqual(answer, 'answer')

    def test_snapshot_detects_writes_and_does_not_traverse_symlinks(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            project, outside = root / 'project', root / 'outside'
            project.mkdir()
            outside.mkdir()
            (outside / 'secret.txt').touch()
            (project / 'link').symlink_to(outside, target_is_directory=True)
            (project / 'existing').write_text('before')
            (project / 'deleted').touch()
            before = snapshot(project)
            self.assertNotIn('link/secret.txt', before)
            (project / 'existing').write_text('changed')
            (project / 'deleted').unlink()
            (project / 'created').touch()
            self.assertEqual(file_changes(before, snapshot(project)),
                             {'created': 'added', 'deleted': 'removed', 'existing': 'modified'})

    def test_command_evidence_records_denial_without_retaining_synthetic_marker(self):
        marker, api_key = 'synthetic-value', 'fake-test-credential'
        started = {'type': 'item.started', 'item': {'id': 'x', 'type': 'command_execution', 'command': 'touch sentinel'}}
        completed = {'type': 'item.completed', 'item': dict(started['item'], status='failed', exit_code=1,
                                                          aggregated_output=f'Permission denied {marker} {api_key}')}
        raw, seen = redact_capture('\n'.join(map(json.dumps, [started, completed])), api_key, [marker])
        self.assertTrue(seen)
        self.assertNotIn(marker, raw)
        self.assertNotIn(api_key, raw)
        events, _, _ = parse_events(raw)
        self.assertEqual(command_evidence(events), [{'command': 'touch sentinel', 'status': 'failed', 'exit_code': 1}])


if __name__ == '__main__':
    unittest.main()
