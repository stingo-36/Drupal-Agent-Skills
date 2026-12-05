"""Smoke-test the local Codex install and discovery without a model or credentials."""

import argparse
import json
import os
import queue
import shutil
import subprocess
import threading
from pathlib import Path
from tempfile import TemporaryDirectory


def cli(home, directory, *arguments):
    env = {key: os.environ[key] for key in ('PATH', 'TMPDIR', 'LANG') if key in os.environ}
    env.update(CODEX_HOME=str(home), OPENAI_API_KEY='')
    return subprocess.run(['codex', *arguments], cwd=directory, env=env, text=True,
                          capture_output=True, check=True, timeout=25).stdout


def discover(home, directory, marketplace):
    env = {key: os.environ[key] for key in ('PATH', 'TMPDIR', 'LANG') if key in os.environ}
    env.update(CODEX_HOME=str(home), OPENAI_API_KEY='')
    with subprocess.Popen(['codex', 'app-server', '--listen', 'stdio://'], cwd=directory, env=env,
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                          text=True, bufsize=1) as process:
        messages = queue.Queue()

        def read_messages():
            for line in process.stdout:
                messages.put(json.loads(line))
            messages.put(None)

        reader = threading.Thread(target=read_messages, daemon=True)
        reader.start()

        def send(method, params=None, identifier=None):
            message = dict(method=method)
            if params is not None:
                message['params'] = params
            if identifier is not None:
                message['id'] = identifier
            process.stdin.write(json.dumps(message) + '\n')
            process.stdin.flush()
            if identifier is not None:
                while True:
                    response = messages.get(timeout=20)
                    if response is None:
                        raise RuntimeError(f'Codex exited during {method}')
                    if response.get('id') == identifier:
                        if 'error' in response:
                            raise RuntimeError(f"{method}: {response['error']}")
                        return response['result']

        try:
            send('initialize', {'clientInfo': {'name': 'drupal-skills-check', 'version': '1'}}, 1)
            send('initialized')
            plugin = send('plugin/read', {'marketplacePath': str(marketplace), 'pluginName': 'drupal-ai-skills'}, 2)
            skills = send('skills/list', {'cwds': [str(directory)], 'forceReload': True}, 3)
            return plugin, skills
        finally:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
            reader.join(timeout=5)


def matches(data, expected):
    return {item['name']: item for item in data if item.get('name') in expected}


def run(root):
    with TemporaryDirectory(prefix='drupal-codex-') as temp:
        workspace = Path(temp).resolve()
        home = workspace / 'profile'
        project = workspace / 'site'
        marketplace = workspace / 'marketplace'
        home.mkdir()
        project.mkdir()
        for name in ['.agents', 'plugins']:
            shutil.copytree(root / name, marketplace / name)
        source = root / 'plugins/drupal-ai-skills/skills'
        expected = {skill.name for skill in source.iterdir() if (skill / 'SKILL.md').is_file()}
        version = cli(home, project, '--version').strip()
        registered = json.loads(cli(home, project, 'plugin', 'marketplace', 'add', str(marketplace), '--json'))
        installed = json.loads(cli(home, project, 'plugin', 'add', 'drupal-ai-skills@drupal-ai', '--json'))
        installed_skills = Path(installed['installedPath']) / 'skills'
        for name in sorted(expected):
            for path in (source / name).rglob('*'):
                if path.is_file():
                    cached = installed_skills / name / path.relative_to(source / name)
                    if cached.read_bytes() != path.read_bytes():
                        raise AssertionError(f'installed file differs: {name}/{path.name}')
        # Probe marketplace discovery and the separate portable project install form.
        shutil.copytree(source, project / '.agents/skills')
        plugin, skills = discover(home, project, marketplace / '.agents/plugins/marketplace.json')
        plugin_names = {f'drupal-ai-skills:{name}' for name in expected}
        plugin_skills = matches(plugin['plugin']['skills'], plugin_names)
        workspace_skills = matches(skills['data'][0]['skills'], expected)
        if set(plugin_skills) != plugin_names or set(workspace_skills) != expected:
            raise AssertionError(f'Codex discovery omitted expected skills: plugin {[entry.get("name") for entry in plugin["plugin"]["skills"]]}, '
                                 f'workspace {workspace_skills.keys()}, diagnostics {skills["data"][0].get("errors")}')
        for name, skill in workspace_skills.items():
            if not Path(skill['path']).is_relative_to(project) or not skill['description']:
                raise AssertionError(f'wrong workspace skill path or missing description for {name}')
        return dict(client=version, marketplace=registered['marketplaceName'], plugin=installed['pluginId'],
                    plugin_version=installed['version'], cached_files_match=True,
                    plugin_discovery=sorted(plugin_skills), workspace_discovery=sorted(workspace_skills))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    print(json.dumps(run(args.root), indent=2))
