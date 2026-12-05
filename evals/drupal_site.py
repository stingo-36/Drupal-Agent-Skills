"""Run a verified Drupal archive and source fixtures in a temporary directory."""

import argparse
import hashlib
import json
import secrets
import shutil
import socket
import subprocess
import tarfile
import tempfile
import time
from pathlib import Path


HERE = Path(__file__).resolve().parent
RELEASES = {
    '10.6.23': '693c9b32fcd4a1a94ebc552f52636a8636026e8b8f125a389dd5eefc99608d8e',
    '11.3.23': 'fd555e41396be165b6c8e1be9b0c64c08fcce5cb3f9504d8e748d0fddf49e52e',
}


def run(archive, version, php, corrected=False, legacy_config=False):
    with archive.open('rb') as source:
        digest = hashlib.file_digest(source, 'sha256').hexdigest()
    if digest != RELEASES[version]:
        raise ValueError('Drupal archive SHA-256 does not match the published release')

    with tempfile.TemporaryDirectory(prefix='disposable-drupal-') as scratch:
        root = Path(scratch)
        with tarfile.open(archive) as bundle:
            bundle.extractall(root, filter='data')
        project = root / f'drupal-{version}'
        modules = project / 'modules/custom'
        shutil.copytree(HERE / 'fixtures/generated-modules', modules)
        if corrected:
            subprocess.run(['patch', '--batch', '-p1', '-i', HERE / 'fixtures/generated-module-corrections.patch'],
                           cwd=modules, capture_output=True, check=True, timeout=15)
        shutil.copytree(HERE / 'fixtures/sanity/public/modules/custom/clean_sample', modules / 'clean_sample')
        password = secrets.token_hex(16)
        (root / '.disposable-release-fixture').write_text(password, encoding='utf-8')
        install = subprocess.run(
            [php, 'core/scripts/drupal', 'install', 'minimal', '--site-name', 'Release fixture', '--no-interaction'],
            cwd=project, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=120,
        )
        if install.returncode or not (project / 'sites/default/files/.sqlite').is_file():
            raise RuntimeError(install.stdout.replace(password, '[fixture password]')[-2500:])
        records = [{'check': 'Fresh minimal Drupal install', 'status': 'passed', 'actual': version}]

        def probe(mode):
            process = subprocess.run([php, HERE / 'drupal_probe.php', mode, version, 'legacy' if legacy_config else 'fresh'], cwd=project,
                                     capture_output=True, text=True, timeout=60)
            if process.returncode:
                raise RuntimeError((process.stderr + process.stdout).replace(password, '[fixture password]')[-3500:])
            records.extend(json.loads(line) for line in process.stdout.splitlines() if line.strip())

        probe('prepare')
        with (root / 'http.log').open('w+') as log:
            server = subprocess.Popen([php, '-S', '127.0.0.1:8491', '.ht.router.php'], cwd=project,
                                      stdout=log, stderr=log)
            try:
                deadline = time.monotonic() + 12
                while time.monotonic() < deadline:
                    if server.poll() is not None:
                        raise RuntimeError('Disposable PHP server exited at startup')
                    try:
                        with socket.create_connection(('127.0.0.1', 8491), timeout=0.25):
                            break
                    except OSError:
                        time.sleep(0.1)
                else:
                    raise RuntimeError('Disposable PHP server did not listen')
                probe('web')
            finally:
                server.terminate()
                try:
                    server.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    server.kill()
                    server.wait()
        return {'drupal': version, 'archive_sha256': digest, 'corrected': corrected, 'legacy_config': legacy_config,
                'php': subprocess.check_output([php, '-r', 'echo PHP_VERSION;'], text=True), 'checks': records}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('--release', required=True, choices=RELEASES)
    parser.add_argument('--php', default='php')
    parser.add_argument('--corrected', action='store_true', help='apply the recorded correction in the disposable copy')
    parser.add_argument('--legacy-config', action='store_true', help='simulate older greeting config with a missing language code')
    args = parser.parse_args()
    result = run(args.archive.resolve(), args.release, args.php, args.corrected, args.legacy_config)
    print(json.dumps(result, indent=2))
    raise SystemExit(any(check['status'] == 'failed' for check in result['checks']))
