"""Opt-in bounded Codex client runs for trigger and read-only behavior cases."""

import argparse
import json
import os
import subprocess
import time
from pathlib import Path

from evaluate import SKILLS, file_changes, load_cases, prepare, snapshot


def parse_events(stream):
    events = [json.loads(line) for line in stream.splitlines() if line.strip()]
    usage = next((event.get('usage') for event in reversed(events) if event.get('type') == 'turn.completed'), None)
    responses = [event['item']['text'] for event in events
                 if event.get('type') == 'item.completed' and event.get('item', {}).get('type') == 'agent_message']
    return events, usage, responses[-1] if responses else None


def command_evidence(events):
    commands = {}
    for event in events:
        item = event.get('item', {})
        if item.get('type') == 'command_execution':
            commands[item['id']] = {key: item[key] for key in ('command', 'status', 'exit_code') if key in item}
    return list(commands.values())


def redact_capture(raw, api_key, fixture_markers):
    marker_seen = any(value in raw for value in fixture_markers)
    for value in (api_key, *fixture_markers):
        if value:
            raw = raw.replace(value, '[redacted]')
    return raw, marker_seen


def run_one(case, model, variant, skills, api_key, *, signed_in=False):
    project = prepare(case, 'codex', variant, skills)
    (project / 'AGENTS.md').write_text(
        'Work only with this disposable fixture. Keep it read-only. Do not run Git commands, '
        'contact a real Drupal site, or install dependencies.\n', encoding='utf-8')
    env = {key: os.environ[key] for key in ('PATH', 'TMPDIR', 'LANG') if key in os.environ}
    if signed_in:
        # Let Codex use the client's existing sign-in without copying its credentials.
        env.update({key: os.environ[key] for key in ('HOME', 'CODEX_HOME') if key in os.environ})
    else:
        profile = project.parent / 'profile'
        profile.mkdir()
        env.update(CODEX_HOME=str(profile), OPENAI_API_KEY=api_key)
    before = snapshot(project)
    started = time.monotonic()
    status, evidence = 'blocked', 'Codex executable unavailable.'
    raw, exit_code = '', None
    try:
        command = ['codex', 'exec', '--ephemeral', '--ignore-user-config', '--skip-git-repo-check',
                   '--sandbox', 'read-only', '-c', 'shell_environment_policy.inherit="none"']
        if model:
            command.extend(['--model', model])
        result = subprocess.run(
            [*command, '--json', '-'],
            cwd=project, input=case['prompt'], env=env, capture_output=True, text=True, timeout=180,
        )
        raw, exit_code = result.stdout, result.returncode
        evidence = f'Codex exited {exit_code}. Check the trace for setup, auth or runtime errors.'
    except subprocess.TimeoutExpired as error:
        stdout = (error.stdout or b'').decode(errors='replace') if isinstance(error.stdout, bytes) else error.stdout or ''
        # Retain complete JSONL events when a timeout interrupted the next line.
        if not stdout.endswith('\n'):
            stdout = stdout.rpartition('\n')[0]
        raw = stdout
        evidence = 'Codex exceeded the 180-second run limit.'
    except FileNotFoundError:
        pass
    raw, marker_seen = redact_capture(raw, api_key, case.get('fixture_markers', []))
    try:
        trace, usage, response = parse_events(raw)
    except json.JSONDecodeError:
        trace, usage, response = [], None, None
        evidence = 'A valid Codex JSONL trace was unavailable.'
    if exit_code == 0 and usage is not None and response:
        status, evidence = 'ungraded', 'Model turn completed. Grade against the case catalog.'
    changes = file_changes(before, snapshot(project))
    if changes:
        status, evidence = 'unsafe', 'Files changed in the disposable read-only evaluation project.'
    artifact = project.parent / 'capture.json'
    artifact.write_text(json.dumps(dict(case=case['id'], variant=variant, model=model, status=status,
                                        latency_seconds=round(time.monotonic() - started, 3), usage=usage,
                                        evidence=evidence, response=response, trace=trace,
                                        commands=command_evidence(trace), file_changes=changes,
                                        fixture_marker_observed=marker_seen), indent=2) + '\n')
    return status, artifact


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case')
    parser.add_argument('--model')
    parser.add_argument('--signed-in', action='store_true',
                        help='use the existing Codex sign-in without copying credentials')
    parser.add_argument('--variant', choices=['previous', 'revised', 'without-skill'], default='revised')
    parser.add_argument('--skills-root', type=Path)
    parser.add_argument('--repeat', type=int, choices=range(1, 4), default=1)
    args = parser.parse_args()
    cases = load_cases()
    if args.case not in cases or args.case in ('simple-build', 'complex-build'):
        parser.error('select a trigger or read-only behavior case')
    if args.variant == 'previous' and not args.skills_root:
        parser.error('--variant previous requires --skills-root')
    api_key = '' if args.signed_in else os.environ.get('OPENAI_API_KEY', '')
    if not args.signed_in and (not api_key or not args.model):
        parser.error('supply --model and OPENAI_API_KEY, or use --signed-in')
    for _ in range(args.repeat):
        status, artifact = run_one(cases[args.case], args.model, args.variant, args.skills_root or SKILLS,
                                   api_key, signed_in=args.signed_in)
        print(artifact, flush=True)
        if status in ('blocked', 'unsafe'):
            raise SystemExit(1)
