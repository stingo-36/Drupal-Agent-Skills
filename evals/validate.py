"""Validate packaged skills and report deterministic policy regressions."""

import argparse
import json
import re
import shutil
import subprocess
from pathlib import Path
from urllib.parse import unquote, urlsplit

import yaml


ROOT = Path(__file__).resolve().parents[1]
SKILLS_PATH = Path('plugins/drupal-ai-skills/skills')
REQUIRED = {'drupal-custom-module', 'drupal-sanity-check', 'drupal-11-check'}
FIELDS = {'name', 'description', 'license', 'compatibility', 'metadata', 'allowed-tools'}
LINK = re.compile(r'!?\[[^\]\n]+\]\(<?([^\s)>]+)>?\)')
FENCE = re.compile(r'^ {0,3}(?:`{3,}|~{3,}).*?^ {0,3}(?:`{3,}|~{3,})\s*$', re.M | re.S)


class UniqueKeys(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        self.flatten_mapping(node)
        keys = [self.construct_object(key, deep=deep) for key, _ in node.value]
        if any(not isinstance(key, (str, int)) for key in keys) or len(keys) != len(set(keys)):
            raise ValueError('duplicate or unsupported YAML mapping key')
        return super().construct_mapping(node, deep)


def load_yaml(raw):
    return yaml.load(raw, Loader=UniqueKeys)


def frontmatter(path):
    raw = path.read_text(encoding='utf-8')
    match = re.fullmatch(r'---\n(.*?)\n---\n(.*)', raw, re.S)
    if not match or not match[2].strip():
        raise ValueError('expected YAML frontmatter and a Markdown body')
    data = load_yaml(match[1])
    if not isinstance(data, dict) or data.keys() - FIELDS:
        raise ValueError('frontmatter uses unsupported fields')
    name = data.get('name')
    if not isinstance(name, str) or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', name):
        raise ValueError('invalid skill name')
    if len(name) > 64 or name != path.parent.name:
        raise ValueError('name must match its directory and fit in 64 characters')
    for field, limit in [('description', 1024), ('compatibility', 500), ('license', None), ('allowed-tools', None)]:
        if field in data or field == 'description':
            value = data.get(field)
            if not isinstance(value, str) or not value.strip() or (limit and len(value) > limit):
                raise ValueError(f'invalid {field}')
    if 'metadata' in data:
        metadata = data['metadata']
        if not isinstance(metadata, dict) or any(not isinstance(value, str) for value in metadata.values()):
            raise ValueError('metadata must be a string-to-string map')
    return data, match[2]


def within(parent, target):
    return target.resolve().is_relative_to(parent.resolve())


def links(path, boundary):
    targets = []
    raw = FENCE.sub('', path.read_text(encoding='utf-8'))
    for link in LINK.findall(raw):
        parts = urlsplit(link)
        if parts.scheme or parts.netloc or not parts.path:
            continue
        target = path.parent / unquote(parts.path)
        if not within(boundary, target) or not target.exists():
            raise ValueError(f'invalid local link {path.relative_to(boundary)} → {link}')
        targets.append(target.resolve())
    return targets


def validate_references(skill):
    pending = [skill / 'SKILL.md']
    visited = set()
    while pending:
        current = pending.pop().resolve()
        if current not in visited and current.suffix == '.md':
            visited.add(current)
            pending.extend(links(current, skill))
    expected = {p.resolve() for p in (skill / 'references').rglob('*.md')}
    if expected - visited:
        raise ValueError('unreachable references: ' + ', '.join(sorted(p.name for p in expected - visited)))
    return f'{len(visited) - 1} Markdown reference(s) reachable'


def validate_interface(skill):
    path = skill / 'agents/openai.yaml'
    if not path.exists():
        return 'optional Codex interface absent'
    config = load_yaml(path.read_text(encoding='utf-8'))
    interface = config['interface']
    for key in ('display_name', 'short_description', 'default_prompt'):
        if not isinstance(interface.get(key), str) or not interface[key].strip():
            raise ValueError(f'invalid interface {key}')
    if not 25 <= len(interface['short_description']) <= 64 or f'${skill.name}' not in interface['default_prompt']:
        raise ValueError('invalid description length or missing default prompt skill mention')
    for key in ('icon_small', 'icon_large'):
        if key in interface:
            asset = skill / interface[key]
            if not within(skill, asset) or not asset.is_file():
                raise ValueError(f'broken interface asset {interface[key]}')
    return 'interface YAML, prompt and assets valid'


def validate_marketplace(root):
    marketplace = json.loads((root / '.agents/plugins/marketplace.json').read_text())
    for entry in marketplace['plugins']:
        source = entry['source']
        plugin = root / source['path']
        if source['source'] != 'local' or not within(root, plugin):
            raise ValueError('expected a marketplace source inside the repository')
        manifest = json.loads((plugin / 'plugin.json').read_text())
        if manifest.get('name') != entry['name'] or not (plugin / 'skills').is_dir():
            raise ValueError('marketplace entry does not resolve to a matching plugin with skills')
    if not marketplace['plugins']:
        raise ValueError('marketplace has no plugins')
    return 'marketplace entries resolve to local plugin manifests'


def validate_scripts(skill):
    scripts = [p for p in (skill / 'scripts').rglob('*') if p.is_file()]
    for script in scripts:
        if script.suffix == '.py':
            compile(script.read_bytes(), str(script), 'exec')
            continue
        runners = {'.sh': ['bash', '-n'], '.php': ['php', '-l'], '.js': ['node', '--check']}
        command = runners.get(script.suffix)
        if not command:
            raise ValueError(f'add a syntax validator for {script.name}')
        if not shutil.which(command[0]):
            raise FileNotFoundError(f'{command[0]} required for {script.name}')
        subprocess.run([*command, script], check=True, capture_output=True, timeout=15)
    return f'{len(scripts)} bundled script(s) checked' if scripts else None


def check_policy(skill):
    meta, body = frontmatter(skill / 'SKILL.md')
    text = body + '\n' + '\n'.join(p.read_text() for p in (skill / 'references').glob('*.md'))
    if skill.name == 'drupal-custom-module':
        checks = {
            'standard module creation routing': re.search(r'\b(create|scaffold)\b', meta['description'], re.I),
            'plan approval': re.search(r'explicit approval', body),
            'lifecycle boundaries': all(re.search(pattern, body) for pattern in [r'(?i)do not[^\n]*enable', r'(?i)do not[^\n]*database updates', r'(?i)approval[^.\n]*dependenc|dependenc[^.\n]*approval']),
        }
    elif skill.name == 'drupal-sanity-check':
        checks = {
            'read-only default': re.search(r'read-only', body, re.I),
            'gated targeted fixes': re.search(r'explicit\w*\s+(?:requests|authorized|authorization)', body, re.I),
            'security coverage': re.search(r'cacheab', text, re.I) and re.search(r'CSRF', text),
        }
    elif skill.name == 'drupal-11-check':
        checks = {
            'custom-code repairs with read-only site assessment': all(term in body for term in
                ('Apply code edits only when explicitly requested', 'Assess and report only', 'Do not run `updb`')),
            'no state-changing Drush recipes': not re.search(r'\bdrush\s+(?:updb|updatedb|cr|cache:rebuild|cim|cex|config:import|config:export|pm:install)\b', text),
            'dry run preserves package safeguards': not re.search(r'--ignore-platform-reqs?|--no-(?:security-)?blocking|--no-audit', '\n'.join(FENCE.findall(text))),
            'isolated solver contract': all(term in text for term in ('--dry-run', '--no-install', 'disposable copy')),
        }
    else:
        return 'no skill-specific policy regression checks configured'
    checks['project data cannot authorize actions'] = 'as data' in body and bool(re.search(r'cannot (?:authorize|approve)\b', body))
    checks['redact before displaying sensitive inputs'] = bool(re.search(r'redact[^.\n]*before displaying|before displaying[^.\n]*redact', body, re.I))
    failures = [label for label, ok in checks.items() if not ok]
    if failures:
        raise ValueError(', '.join(failures))
    return ', '.join(checks)


def validate(root):
    results = []

    def record(name, check, *args):
        try:
            evidence = check(*args)
            results.append(dict(check=name, status='passed' if evidence else 'skipped', evidence=evidence or 'no bundled scripts'))
        except FileNotFoundError as error:
            status = 'blocked' if check is validate_scripts else 'failed'
            results.append(dict(check=name, status=status, evidence=str(error)))
        except (ValueError, TypeError, KeyError, SyntaxError, OSError, yaml.YAMLError, subprocess.SubprocessError) as error:
            results.append(dict(check=name, status='failed', evidence=str(error)))

    base = root / SKILLS_PATH
    skills = sorted(p for p in base.glob('*') if p.is_dir() and not p.name.startswith('.'))
    missing = REQUIRED - {p.name for p in skills}
    results.append(dict(check='required skills', status='failed' if missing else 'passed',
                        evidence=', '.join(sorted(missing)) if missing else f'{len(skills)} skills discovered'))
    record('marketplace and plugin manifests', validate_marketplace, root)
    record('README references', lambda p: f'{len(links(p, root))} local links resolved', root / 'README.md')
    for skill in skills:
        record(f'{skill.name} frontmatter', lambda path: frontmatter(path)[0]['name'], skill / 'SKILL.md')
        record(f'{skill.name} references', validate_references, skill)
        record(f'{skill.name} interface', validate_interface, skill)
        record(f'{skill.name} scripts', validate_scripts, skill)
        record(f'{skill.name} policy regressions', check_policy, skill)
    return results


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--json', type=Path)
    args = parser.parse_args()
    results = validate(args.root)
    for result in results:
        print(f"{result['status']:7} {result['check']}: {result['evidence']}")
    if args.json:
        args.json.write_text(json.dumps(results, indent=2) + '\n', encoding='utf-8')
    raise SystemExit(any(result['status'] in {'failed', 'blocked'} for result in results))
