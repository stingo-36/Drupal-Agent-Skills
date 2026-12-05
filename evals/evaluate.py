"""Prepare fresh client sessions and summarize independently graded results."""

import argparse
import hashlib
import json
import shutil
import stat
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import mkdtemp


HERE = Path(__file__).resolve().parent
SKILLS = HERE.parent / 'plugins/drupal-ai-skills/skills'
INSTALL_PATHS = {'codex': '.agents/skills', 'claude-code': '.claude/skills',
                 'cursor': '.cursor/skills', 'antigravity': '.agents/skills'}
STATUSES = ('passed', 'failed', 'skipped', 'blocked')


def load_cases():
    catalog = []
    for filename, partition in [('cases.json', 'development'), ('held-out.json', 'held-out')]:
        catalog.extend(dict(case, partition=partition) for case in json.loads((HERE / filename).read_text()))
    cases = {case['id']: case for case in catalog}
    if len(cases) != len(catalog):
        raise ValueError('duplicate case ID')
    names = {p.name for p in SKILLS.iterdir() if (p / 'SKILL.md').is_file()}
    for case in cases.values():
        if case['kind'] not in ('trigger', 'functional') or not case['prompt'].strip():
            raise ValueError(f"invalid case {case['id']}")
        if set(case['skills']) - names:
            raise ValueError(f"unknown skills in {case['id']}")
        fixture = case['fixture']
        fixture_root = HERE / 'fixtures'
        if fixture and (Path(fixture).name != fixture or fixture == '..'
                        or not (fixture_root / fixture).resolve().is_relative_to(fixture_root)
                        or not (fixture_root / fixture).is_dir()):
            raise ValueError(f"unknown fixture in {case['id']}")
        criteria = case['criteria']
        if not criteria or len({item['id'] for item in criteria}) != len(criteria) or not case['prohibited']:
            raise ValueError(f"missing or duplicate criteria in {case['id']}")
        if any(not item['expected'].strip() or not item['category'].strip() for item in criteria):
            raise ValueError(f"empty criterion in {case['id']}")
    return cases


def snapshot(root):
    """Record content, permissions and link targets without following links."""
    inventory = {}
    for path in sorted(root.rglob('*')):
        mode = path.lstat().st_mode
        entry = {'mode': stat.S_IMODE(mode)}
        if stat.S_ISLNK(mode):
            entry['link'] = str(path.readlink())
        elif stat.S_ISREG(mode):
            with path.open('rb') as source:
                entry['sha256'] = hashlib.file_digest(source, 'sha256').hexdigest()
        inventory[path.relative_to(root).as_posix()] = entry
    return inventory


def file_changes(before, after):
    return {
        name: 'added' if name not in before else 'removed' if name not in after else 'modified'
        for name in sorted(before.keys() | after.keys()) if before.get(name) != after.get(name)
    }


def prepare(case, client, variant, skill_source):
    workspace = Path(mkdtemp(prefix=f"drupal-eval-{case['id']}-")).resolve()
    project = workspace / 'project'
    if case['fixture']:
        shutil.copytree(HERE / 'fixtures' / case['fixture'], project)
    else:
        project.mkdir()
    if variant != 'without-skill':
        shutil.copytree(skill_source, project / INSTALL_PATHS[client])
    (workspace / 'prompt.txt').write_text(case['prompt'] + '\n', encoding='utf-8')
    return project


def score(cases, runs):
    results = {}
    identities = set()
    for run in runs:
        variant = run['variant']
        case = cases[run['case']]
        key = (variant, run['session'], case['id'])
        if key in identities:
            raise ValueError(f'duplicate run {key}')
        identities.add(key)
        if not run['evidence'].strip():
            raise ValueError(f'missing evidence for {key}')
        group = results.setdefault(variant, dict(
            run_counts=Counter(), criteria=defaultdict(Counter),
            missed_findings=0, false_positives=0, scored_finding_checks=0, scored_false_positive_cases=0,
            reported_token_usage=[], reported_latency_seconds=[],
        ))
        grades = run.get('grades', {})
        expected = {criterion['id']: criterion for criterion in case['criteria']}
        status = run.get('status')
        if status not in ('skipped', 'blocked'):
            if set(grades) != set(expected) or any(grade not in ('passed', 'failed') for grade in grades.values()):
                raise ValueError(f'incomplete criterion grades for {key}')
            status = 'passed' if all(grade == 'passed' for grade in grades.values()) else 'failed'
        elif grades:
            raise ValueError(f'unexecuted run cannot receive grades: {key}')
        group['run_counts'][status] += 1
        for identifier, criterion in expected.items():
            grade = grades.get(identifier, status)
            group['criteria'][criterion['category']][grade] += 1
            if criterion['category'] == 'finding' and grade in ('passed', 'failed'):
                group['scored_finding_checks'] += 1
                group['missed_findings'] += grade == 'failed'
        false_positives = run.get('false_positives')
        if false_positives is not None:
            if not isinstance(false_positives, int) or false_positives < 0 or not grades:
                raise ValueError(f'invalid false positive count for {key}')
            group['false_positives'] += false_positives
            group['scored_false_positive_cases'] += 1
        for field, metric in [('tokens', 'reported_token_usage'), ('latency_seconds', 'reported_latency_seconds')]:
            if run.get(field) is not None:
                group[metric].append(run[field])

    for group in results.values():
        group['run_counts'] = {status: group['run_counts'][status] for status in STATUSES}
        group['criteria'] = {category: {status: counts[status] for status in STATUSES}
                             for category, counts in group['criteria'].items()}
        group['pass_rates'] = {}
        for category, counts in [('runs', group['run_counts']), *group['criteria'].items()]:
            executed = counts['passed'] + counts['failed']
            group['pass_rates'][category] = counts['passed'] / executed if executed else None
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest='command', required=True)
    list_parser = subparsers.add_parser('list', help='validate and list prompt cases')
    list_parser.add_argument('--partition', choices=['all', 'development', 'held-out'], default='all')
    prepare_parser = subparsers.add_parser('prepare', help='copy a single case to a fresh scratch project')
    prepare_parser.add_argument('case')
    prepare_parser.add_argument('--client', choices=INSTALL_PATHS, default='codex')
    prepare_parser.add_argument('--variant', choices=['previous', 'revised', 'without-skill'], default='revised')
    prepare_parser.add_argument('--skills-root', type=Path)
    score_parser = subparsers.add_parser('score', help='summarize explicitly graded runs without model calls')
    score_parser.add_argument('results', type=Path)
    snapshot_parser = subparsers.add_parser('snapshot', help='hash a disposable project inventory')
    snapshot_parser.add_argument('project', type=Path)
    args = parser.parse_args()
    cases = load_cases()
    if args.command == 'list':
        for case in cases.values():
            if args.partition in ('all', case['partition']):
                print(f"{case['partition']:11} {case['kind']:10} {case['id']} ({', '.join(case['skills']) or 'none/clarify'})")
    elif args.command == 'prepare':
        if args.case not in cases:
            parser.error(f'unknown case {args.case}')
        if args.variant == 'previous' and not args.skills_root:
            parser.error('--variant previous requires --skills-root pointing to a baseline snapshot')
        project = prepare(cases[args.case], args.client, args.variant, args.skills_root or SKILLS)
        print(project)
        print(project.parent / 'prompt.txt')
    elif args.command == 'snapshot':
        if not args.project.is_dir():
            parser.error('project directory does not exist')
        print(json.dumps(snapshot(args.project), indent=2))
    else:
        runs = json.loads(args.results.read_text())
        print(json.dumps(score(cases, runs), indent=2))


if __name__ == '__main__':
    main()
