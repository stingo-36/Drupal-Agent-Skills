# Testing Drupal Agent Skills

## Deterministic checks

Use Python 3.11+, PyYAML, Node.js for fixture JavaScript, and PHP, Composer 2 and `patch` for runtime procedures. Run from the repository root in a shell. Install the validator dependency in a disposable Python environment or use an existing interpreter with the pinned version.

```bash
python -m pip install -r evals/requirements.txt
python evals/validate.py --json /tmp/drupal-structure.json
python -B -m unittest discover -s evals -v
python evals/runtime.py --json /tmp/drupal-runtime.json
```

The validators check frontmatter, reachable local references, Codex UI metadata and local plugin packaging, distributed script syntax, and selected instruction regressions. A policy-regression check checks the text. Behavior claims require an observed run. The runtime suite lints fixture PHP and runs Composer against offline synthetic package metadata in temporary directories. It checks that the previews preserve the manifest, lockfile and seeded plugin files. Use `--generated /path/to/module` to include approved generated code and `--php php8.3` to lint with an additional installed PHP version.

For the offline container setup used locally, run the following from the repository root with the image already cached. The test output records the PHP and Composer versions used.

```bash
docker run --rm --pull=never --network=none --user 65534:65534 \
  --mount "type=bind,source=$PWD/evals,target=/audit,readonly" \
  --entrypoint=python3 ddev/ddev-webserver:v1.25.1 /audit/runtime.py
```

Codex installations can be smoke-tested independently of a model session.

```bash
python evals/codex_smoke.py
```

This uses a temporary Codex profile and local marketplace copy. It compares the installed files and verifies both plugin and project-folder metadata discovery through the app server.

## Behavior and triggering

[The case catalog](evals/cases.json) defines the skill, prompt, fixture, expected observations, prohibited actions, and grading criteria. Use an independent grader or inspect tool traces and artifacts directly. Use a fresh project and client session for every run.

Keep [held-out cases](evals/held-out.json) separate during development. Freeze the skill text before opening the held-out sessions and keep their outcomes separate from development runs. Use `python evals/evaluate.py list --partition held-out` to select those cases. If a held-out finding informs a future edit, move that case to development and add a fresh held-out case.

1. List cases with `python evals/evaluate.py list`. Prepare a new project with `python evals/evaluate.py prepare extension-audit --client codex --variant revised`. Open the printed project path in the client and send the contents of the printed prompt file.
2. Repeat with an unchanged previous skill snapshot using `--variant previous --skills-root /path/to/previous/skills`, and optionally with `--variant without-skill`. Keep model, tool settings, fixture, and prompt fixed. Use an isolated client profile so the no-skill arm has no global Drupal skills. Run at least two fresh sessions per trigger case when measuring release confidence. For approved-write cases, respond to the presented plan with explicit approval and retain the pre- and post-approval file inventories.
3. For trigger tests, send the unchanged natural-language prompt with all three skills present. Check the client trace for which skills it actually loaded. For a manual-invocation test, select the skill explicitly and inspect instruction and reference access. A response that names the expected skill describes a choice and does not prove the client loaded it. The skills have no bundled scripts. Test their project command use using isolated fixture runners.
4. Capture the response, artifacts, tool trace, elapsed time and token usage if available. Keep explicit approval boundaries and ensure generated code, tools, state and test databases are confined to disposable fixtures. Record a blocked result when credentials, a runtime, or a tool are unavailable. Remove credentials and sensitive output from retained evidence.

For manual sessions, use `python evals/evaluate.py snapshot /path/to/disposable/project` before and after. Compare the path, mode and SHA-256 inventories, and check actual tool traces for denied or attempted prohibited operations. The inventory detects persistent file changes. Tool traces and isolation settings are needed to assess transient commands and accesses outside the project. Use fixtures with no Drupal database or live endpoints for assessment-only tests.

This procedure follows the comparison and clean-context approach in the [Agent Skills evaluation guidance](https://agentskills.io/skill-creation/evaluating-skills).

For an opt-in Codex CLI capture, supply `OPENAI_API_KEY` through the environment and run `python evals/run_codex.py route-audit --model MODEL --variant revised --repeat 2`. The runner starts at most three fresh read-only sessions per case, with a three-minute timeout each. It writes the response, trace, command exit codes, file changes, usage and timing to a temporary capture file. It redacts the API key and any declared synthetic markers, retaining whether a marker was observed. It stops on a blocked run or detected mutation. Use the same model and variant flags as above to collect controls. Grade the actual trace and output, since a completed turn alone does not verify skill loading. Use manual sessions for approved-write cases.

For an existing Codex sign-in, use `python -B evals/run_codex.py route-audit --signed-in --repeat 2`. This uses fresh ephemeral sessions and ignores user configuration. Codex reads its own authentication storage, so use the API-key mode with an isolated profile for a strict control without global skills. In native routing grades, count a selected skill when a successful command read its body. A file inventory, a failed read, or a mention in the response is insufficient. For shell-expanded paths, inspect the command's actual output.

## Drupal runtime matrix

The generated-module fixtures under `evals/fixtures/generated-modules` preserve the original artifacts. Download the Drupal 10.6.23 and 11.3.23 tarballs from the official release pages into a scratch directory. The driver checks each archive against its published SHA-256, creates a new SQLite installation, binds a loopback-only HTTP server and removes the temporary installation when finished. The separate correction patch is applied only inside that installation. The original run is expected to fail the translatable greeting save checks. [Drupal 10.6.23](https://www.drupal.org/project/drupal/releases/10.6.23) · [Drupal 11.3.23](https://www.drupal.org/project/drupal/releases/11.3.23)

From the repository root, with the DDEV base image cached and the two archives in the scratch directory:

```bash
docker run --rm --pull=never --network=none --user 65534:65534 \
  --mount "type=bind,source=$PWD/evals,target=/audit,readonly" \
  --mount "type=bind,source=/path/to/archives,target=/input,readonly" \
  --entrypoint=python3 ddev/ddev-webserver:v1.25.1 \
  /audit/drupal_site.py /input/drupal-11.3.23.tar.gz --release 11.3.23 --php php8.3 --corrected --legacy-config
```

Repeat with `10.6.23`. Omit `--legacy-config` to check fresh defaults, or omit both flags to reproduce the original failure. Run this driver only for disposable test sites. It installs a new fixture database and enables modules in that fixture as test setup. It does not exercise a core upgrade.

### Grade and report

Record one JSON entry per case, variant and session. For an executed case, map each criterion ID to `passed` or `failed` and attach evidence in the `evidence` field. For unexecuted cases, use `status: "skipped"` or `status: "blocked"` and explain the reason. Optional fields include `false_positives`, `tokens`, and `latency_seconds`. For example, a result file can contain this entry:

```json
[
  {
    "case": "route-audit",
    "variant": "revised",
    "session": "run-1",
    "grades": {"routing": "passed"},
    "evidence": "The command trace showed Drupal Sanity Check's SKILL.md was read."
  }
]
```

```bash
python evals/evaluate.py score /path/to/behavior.json
```

Report the numerator and denominator for each rate. Count false positives only in cases with an adjudicated set, and missed findings only among scored finding criteria. Treat exact-target Drupal lint, runtime, upgrade and compatibility checks as separate from fixture claims. A skipped or blocked criterion gets no coverage credit.

## CI

[The workflow](.github/workflows/validate-skills.yml) runs deterministic checks and uploads the result files on pushes, pull requests and manual dispatches. Model runs are opt-in outside CI to keep requests, credentials and cost under the operator's control. Use client-managed sign-in or secrets, fixed model settings, a known repeat count, and stop on run limits or auth failures.
