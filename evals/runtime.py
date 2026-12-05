"""Exercise PHP syntax and real Composer solver modes on synthetic inputs."""

import argparse
import json
import os
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory


FIXTURES = Path(__file__).resolve().parent / 'fixtures'
CORE = 'drupal/core'
TARGET = '11.3.0'


def package(name, version, requirements=None):
    return dict(name=name, version=version, type='metapackage', require=requirements or {})


def manifest():
    packages = [
        package(CORE, '10.6.0', {'php': '>=8.1'}),
        package(CORE, TARGET, {'php': '>=8.3', 'fixture/shared': '^2'}),
        package('fixture/extension', '1.0.0', {CORE: '^10'}),
        package('fixture/extension', '2.0.0', {CORE: '^10 || ^11'}),
        package('fixture/shared', '1.0.0'),
        package('fixture/shared', '2.0.0'),
        package('fixture/dev-tool', '1.0.0', {'fixture/shared': '^1'}),
        package('fixture/dev-tool', '2.0.0', {'fixture/shared': '^2'}),
    ]
    return {
        'name': 'fixture/solver', 'description': 'Synthetic offline solver test',
        'license': 'proprietary',
        'require': {CORE: '10.6.0', 'fixture/extension': '^1'},
        'repositories': [{'type': 'package', 'package': packages}, {'packagist.org': False}],
    }


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8')


class Solver:
    def __init__(self, directory):
        self.path = directory
        self.env = {key: value for key, value in os.environ.items() if not key.startswith('COMPOSER_')}
        self.env.update(COMPOSER_HOME=str(directory / 'composer-home'),
                        COMPOSER_CACHE_DIR=str(directory / 'composer-cache'),
                        COMPOSER_DISABLE_NETWORK='1', COMPOSER_ROOT_VERSION='1.0.0')

    def stage(self, data):
        write_json(self.path / 'composer.json', data)

    def run(self, *arguments, plugins=False):
        command = ['composer', '--no-scripts', '--no-interaction', '--no-ansi']
        if not plugins:
            command.append('--no-plugins')
        command.extend(arguments)
        result = subprocess.run(command, cwd=self.path, env=self.env, text=True,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=30)
        return result.returncode, result.stdout

    def expect(self, status, fragments, *arguments, plugins=False):
        code, output = self.run(*arguments, plugins=plugins)
        for fragment in fragments:
            if fragment not in output:
                raise AssertionError(f'{arguments}: missing {fragment!r}; exit {code}\n{output}')
        if (code == 0) != status:
            raise AssertionError(f'{arguments}: unexpected exit {code}\n{output}')
        return f"{' '.join(arguments)} → exit {code}, matched {', '.join(fragments)}"

    def preview(self, status, fragments, *packages, plugins=False):
        def snapshot():
            paths = [self.path / 'composer.json', self.path / 'composer.lock', *self.path.glob('vendor/**/*')]
            return {path: path.read_bytes() for path in paths if path.is_file()}

        before = snapshot()
        result = self.expect(status, fragments, 'update', *packages, '--dry-run', plugins=plugins)
        if before != snapshot():
            raise AssertionError('dry run changed project files or created vendor')
        return result

    def seed_plugin(self):
        """Provide already-installed fixture files without running a package install."""
        vendor = self.path / 'vendor'
        plugin = vendor / 'fixture/metadata-plugin'
        plugin.mkdir(parents=True)
        shutil.copy2(FIXTURES / 'solver/MetadataPlugin.php', plugin)
        (vendor / 'composer').mkdir()
        write_json(vendor / 'composer/installed.json', {'packages': [{
            'name': 'fixture/metadata-plugin', 'version': '1.0.0', 'version_normalized': '1.0.0.0',
            'type': 'composer-plugin', 'require': {'composer-plugin-api': '^2.0'},
            'extra': {'class': 'Fixture\\Metadata\\MetadataPlugin'},
            'autoload': {'psr-4': {'Fixture\\Metadata\\': ''}},
            'install-path': '../fixture/metadata-plugin',
        }], 'dev': True, 'dev-package-names': []})


def solver_cases(record):
    with TemporaryDirectory(prefix='drupal-solver-') as temp:
        solver = Solver(Path(temp))
        data = manifest()
        solver.stage(data)
        record('create baseline lock without packages', lambda: solver.expect(True, ['Writing lock file'], 'update', '--no-install'))
        record('validate starting lock', lambda: solver.expect(True, ['is valid'], 'validate', '--no-check-publish'))
        record('list locked versions', lambda: solver.expect(True, ['10.6.0', '1.0.0'], 'show', '--locked'))
        record('baseline real runner platform', lambda: solver.expect(True, ['php', 'success'], 'check-platform-reqs', '--lock'))
        record('prove incompatibility from starting lock', lambda: solver.expect(False, ['fixture/extension', 'requires'], 'prohibits', '--locked', '--tree', CORE, TARGET))
        data['require'][CORE] = TARGET
        solver.stage(data)
        record('target preview reports incompatible extension', lambda: solver.preview(False, ['fixture/extension', 'requires drupal/core ^10'], CORE, '--with-all-dependencies'))
        data['require']['fixture/extension'] = '^2'
        solver.stage(data)
        record('targeted preview resolves coordinated changes', lambda: solver.preview(True, [TARGET, 'fixture/extension'], CORE, 'fixture/extension', '--with-all-dependencies'))
        record('stale lock is detected', lambda: solver.expect(False, ['not up to date'], 'validate', '--no-check-publish'))
        (solver.path / 'composer.lock').write_text('{ invalid lock', encoding='utf-8')
        record('malformed lock is detected', lambda: solver.expect(False, ['composer.lock', 'valid JSON'], 'validate', '--no-check-publish'))
        (solver.path / 'composer.lock').unlink()
        record('partial preview without a lock fails', lambda: solver.preview(False, ['lock file'], CORE, '--with-all-dependencies'))
        record('full preview without a lock resolves', lambda: solver.preview(True, [TARGET, 'fixture/extension']))
        data['require-dev'] = {'fixture/dev-tool': '^1'}
        solver.stage(data)
        record('dev transitive conflict matters', lambda: solver.preview(False, ['fixture/dev-tool', 'fixture/shared']))
        data['require-dev']['fixture/dev-tool'] = '^2'
        solver.stage(data)
        record('proposed dev change resolves conflict', lambda: solver.preview(True, [TARGET, 'fixture/dev-tool (2.0.0)']))
        data['config'] = {'platform': {'php': '8.2.0'}}
        solver.stage(data)
        record('modeled PHP 8.2 blocks Drupal 11', lambda: solver.preview(False, ['requires php >=8.3', '8.2.0']))
        del data['config']
        data['repositories'].insert(0, {'type': 'path', 'url': 'packages/private'})
        solver.stage(data)
        record('missing repository fails before solver evidence', lambda: solver.preview(False, ['PathRepository', 'packages/private']))
        data['repositories'].pop(0)
        data['repositories'].insert(0, {'type': 'composer', 'url': 'https://private.example.invalid'})
        solver.stage(data)
        record('offline private repository is unverified', lambda: solver.preview(False, ['private.example.invalid', 'Network disabled']))
        data['repositories'].pop(0)
        # A declared allowed plugin is not an installed, active metadata provider.
        data['config'] = {'allow-plugins': {'fixture/metadata-plugin': True}}
        data['require']['fixture/plugin-provided'] = '^1'
        solver.stage(data)
        record('plugin-free mode lacks plugin-provided metadata', lambda: solver.preview(False, ['fixture/plugin-provided', 'could not be found']))
        record('allow-listed but absent plugin cannot affect solver', lambda: solver.preview(False, ['fixture/plugin-provided', 'could not be found'], plugins=True))
        solver.seed_plugin()
        record('trusted installed fixture plugin affects solver', lambda: solver.preview(True, ['Synthetic fixture metadata plugin active', 'fixture/plugin-provided (1.0.0)'], plugins=True))


def extended_solver_cases(record):
    with TemporaryDirectory(prefix='drupal-solver-prep-') as temp:
        solver = Solver(Path(temp))
        data = manifest()
        packages = data['repositories'][0]['package']
        core_packages = ('drupal/core-recommended', 'drupal/core-composer-scaffold')
        for name in core_packages:
            for version in ('10.6.0', TARGET):
                packages.append(package(name, version, {CORE: version}))
        del data['require'][CORE]
        data['require'].update(dict.fromkeys(core_packages, '10.6.0'))
        solver.stage(data)
        record('lock coordinated Drupal 10 simulation', lambda: solver.expect(True, ['Writing lock file'], 'update', '--no-install'))

        data['require']['fixture/extension'] = '^2'
        solver.stage(data)
        prep = ('fixture/extension', '--with-all-dependencies')
        record('verify Drupal 10 preparation preview', lambda: solver.preview(True, ['fixture/extension (1.0.0 => 2.0.0)'], *prep))
        record('save solver-only Drupal 10 preparation lock', lambda: solver.expect(True, ['Writing lock file'], 'update', *prep, '--no-install'))
        record('prepared lock exposes the coordinated package blocker', lambda: solver.expect(False, ['drupal/core-composer-scaffold', '10.6.0'], 'prohibits', '--locked', '--tree', CORE, TARGET))
        data['require'][core_packages[0]] = TARGET
        solver.stage(data)
        record('one core package move conflicts with prepared lock', lambda: solver.preview(False, [f'requires drupal/core {TARGET}', 'conflicts with another require'], core_packages[0], '--with-all-dependencies'))
        data['require'][core_packages[1]] = TARGET
        solver.stage(data)
        record('coordinated exact Drupal 11 preview resolves from prep lock', lambda: solver.preview(True, [f'drupal/core-recommended (10.6.0 => {TARGET})', f'drupal/core-composer-scaffold (10.6.0 => {TARGET})'], *core_packages, '--with-all-dependencies'))

    with TemporaryDirectory(prefix='drupal-solver-metadata-') as temp:
        solver = Solver(Path(temp))
        data = manifest()
        packages = data['repositories'][0]['package']
        packages.extend([package('fixture/preview', '2.0.0-beta.1'), package('fixture/preview', 'dev-main'),
                         dict(package('fixture/retired', '1.0.0'), abandoned='fixture/replacement')])
        data['require']['fixture/preview'] = '^2'
        solver.stage(data)
        record('stable policy rejects prerelease-only package', lambda: solver.preview(False, ['fixture/preview', 'minimum-stability']))
        # These are separate test inputs modeling projects with explicit opt-ins.
        data['require']['fixture/preview'] = '^2@beta'
        solver.stage(data)
        record('scoped beta requirement chooses the prerelease', lambda: solver.preview(True, ['fixture/preview (2.0.0-beta.1)']))
        data['require']['fixture/preview'] = 'dev-main'
        solver.stage(data)
        record('explicit dev branch is eligible', lambda: solver.preview(True, ['fixture/preview (dev-main']))
        data['require']['ext-fixture-cms'] = '*'
        solver.stage(data)
        record('missing PHP extension blocks target platform', lambda: solver.preview(False, ['ext-fixture-cms', 'missing from your system']))
        del data['require']['ext-fixture-cms']
        data['require']['fixture/retired'] = '^1'
        solver.stage(data)
        record('abandonment metadata is visible during preview', lambda: solver.preview(True, ['fixture/retired is abandoned', 'fixture/replacement']))

        path = solver.path / 'packages/local-profile'
        path.mkdir(parents=True)
        write_json(path / 'composer.json', package('fixture/local-profile', '1.0.0', {CORE: '^10'}))
        data['repositories'].insert(0, {'type': 'path', 'url': 'packages/local-profile', 'options': {'symlink': False}})
        data['require']['fixture/local-profile'] = '^1'
        solver.stage(data)
        record('local path profile resolves offline', lambda: solver.preview(True, ['fixture/local-profile (1.0.0)']))
        data['require'][CORE] = TARGET
        data['require']['fixture/extension'] = '^2'
        solver.stage(data)
        record('local profile core constraint blocks target', lambda: solver.preview(False, ['fixture/local-profile', 'requires drupal/core ^10']))


def patch_case():
    source = FIXTURES / 'upgrade'
    with TemporaryDirectory(prefix='drupal-patch-') as temp:
        path = Path(temp)
        shutil.copytree(source / 'evidence/proposed-package', path, dirs_exist_ok=True)
        candidate = path / 'src/LegacyWidget.php'
        before = candidate.read_bytes()
        result = subprocess.run(['patch', '--dry-run', '--batch', '-p1', '-i', source / 'patches/legacy.patch'],
                                cwd=path, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=15)
        if result.returncode != 1 or 'FAILED' not in result.stdout or candidate.read_bytes() != before:
            raise AssertionError(result.stdout)
        return 'patch dry run exited 1 with failed hunk and candidate source remained unchanged'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', type=Path)
    parser.add_argument('--generated', type=Path, action='append', default=[],
                        help='also lint PHP under an approved generated module directory')
    parser.add_argument('--php', action='append', default=[],
                        help='also lint with an additional PHP executable')
    args = parser.parse_args()
    results = []

    def record(name, test):
        try:
            results.append(dict(check=name, status='passed', evidence=test()))
        except (AssertionError, OSError, subprocess.SubprocessError) as error:
            results.append(dict(check=name, status='failed', evidence=str(error)))

    def lint(executable, options, path):
        subprocess.run([executable, *options, path], check=True, capture_output=True, timeout=15)
        return f'{executable} {" ".join(options)} exited 0'

    lint_types = {'.php', '.module', '.install', '.inc', '.theme', '.profile', '.test'}
    for executable in ['php', *args.php]:
        if not shutil.which(executable):
            results.append(dict(check=f'{executable} lint', status='blocked', evidence='PHP executable unavailable'))
            continue
        record(f'{executable} runner', lambda: subprocess.check_output([executable, '-v'], text=True).splitlines()[0])
        for source in [FIXTURES, *args.generated]:
            if not source.is_dir():
                results.append(dict(check=f'{executable} lint {source}', status='blocked', evidence='directory unavailable'))
                continue
            for path in sorted(source.rglob('*')):
                if path.is_file() and path.suffix in lint_types:
                    check = f'{executable} lint {source.name}/{path.relative_to(source)}'
                    record(check, lambda: lint(executable, ['-l'], path))
    if shutil.which('composer'):
        record('Composer runner', lambda: subprocess.check_output(['composer', '--version'], text=True).splitlines()[0])
        solver_cases(record)
        extended_solver_cases(record)
    else:
        results.append(dict(check='Composer fixtures', status='blocked', evidence='Composer unavailable'))
    if shutil.which('patch'):
        record('stale patch fails non-applying check', patch_case)
    else:
        results.append(dict(check='patch applicability', status='blocked', evidence='patch unavailable'))
    for result in results:
        print(f"{result['status']:7} {result['check']}: {result['evidence']}")
    if args.json:
        write_json(args.json, results)
    return any(item['status'] in ('failed', 'blocked') for item in results)


if __name__ == '__main__':
    raise SystemExit(main())
