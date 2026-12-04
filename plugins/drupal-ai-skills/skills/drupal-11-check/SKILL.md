---
name: drupal-11-check
description: Check whether an existing Drupal 10 site is ready for an in-place upgrade to Drupal 11, and say Ready or Not ready at the end. Use to explain Composer blockers, plan compatible module and theme versions, triage Upgrade Status findings, find deprecated code in custom modules and themes, smoke-test the site, and, after the user approves, apply only fixes that keep the UI and behavior unchanged, then recheck everything.
---

# Drupal 11 Check

Check an existing Drupal 10 project for Drupal 11 readiness, report it briefly, offer to fix what can be fixed safely, then recheck and give a final verdict. Keep the project files, Drupal configuration, and database untouched until the user approves fixes.

The workflow is:

1. Collect evidence.
2. Check deprecated code.
3. Verify the dependency plan.
4. Run a baseline smoke test.
5. Report briefly and give the verdict.
6. Ask the user whether to fix the issues.
7. If yes, fix safely, skipping anything that would break.
8. Recheck everything and give the final verdict.

## 1. Collect evidence

1. Identify the site and its Composer root. Read `composer.json` and any available `composer.lock`, including dev dependencies, platform overrides, repositories, and patch definitions. Identify the current Drupal release from a usable lockfile or supplied runtime evidence. If only a version constraint is available, report the current release as unknown. Identify the exact target Drupal 11 release. If the user gives only a minor or major, look up and name a supported stable patch release in that range. If you cannot identify one, report metadata findings and leave the exact-target solve unverified. Flag an explicitly selected target that is outside Drupal's supported release window.
2. Identify the target environment's PHP, extensions, database, and Composer versions from deployment files or supplied runtime output. Keep observed runtime, declared deployment settings, and Composer's modeled platform distinct. Verify prerequisites against Drupal's documentation for the selected release.
3. Use exported `core.extension.yml` or supplied read-only site output to identify enabled modules and themes. Label export versus live evidence. If neither is available, report enabled status as unknown. A package in the lockfile only establishes that Composer resolved it.
4. Use Upgrade Status output when available. Review changed or removed APIs in relevant custom code, extension constraints, items removed from core, and patches likely to be affected. For each material custom-code finding, cite its file and line or a scanner finding. Label unscanned coverage. For proposed contributed releases, verify the release's core and PHP requirements through package metadata or its release page. Cite the evidence and treat an issue-queue patch as an unverified option until tested.

## 2. Check deprecated code

Find deprecated code in custom modules and themes, and pick a replacement for each that keeps the site's UI and functionality exactly as they are.

1. **Scan** for code that is deprecated in the source release or removed in the target, citing file and line:
   - PHP: deprecated functions, methods, classes, hooks, services, constants, and `@deprecated` APIs the code calls or extends. Use Upgrade Status, PHPStan deprecation rules, or `drupal-rector --dry-run` output when available.
   - Twig: removed filters, tags, and functions, such as `spaceless` and `{% filter %}`.
   - JavaScript and libraries: `jquery.once`, removed `core/` libraries, and deprecated `Drupal.*` APIs.
   - Info and library files: outdated `core_version_requirement`, deprecated library or dependency names.
2. **Choose a behavior-preserving replacement** that returns the same result, renders the same markup, and keeps the same CSS classes, IDs, `data-` attributes, Twig variables, form element keys, routes, permissions, cache metadata, and hook or event timing. Base it on the deprecation message and the change record.
3. **Trace what it could affect** before proposing it: templates and preprocess functions, JavaScript selectors and behaviors, CSS that targets the markup, form alters, and other modules that call or override the code. Note any difference in return type, argument order, null handling, escaping, or ordering.
4. **Classify the risk:**
   - **Safe** — a drop-in replacement with identical behavior and output.
   - **Needs review** — the replacement could change behavior or the UI. Say what differs and what to test.
   - **Do not change** — no replacement keeps current behavior, or the change would affect other extensions.

   Never call a fix Safe unless you have done step 3.

## 3. Verify the dependency plan

Use [the Composer verification procedure](references/composer-verification.md) for exact commands, staged upgrades, and failure classification.

- Explain the root constraint or dependency chain behind each conflict. Record the current locked version and proposed version or constraint where known.
- Check a Drupal 10 preparation phase when you recommend preparatory Composer changes. Then check the Drupal 11 plan with the intended target platform and normal dependency scope, including dev dependencies by default. Scope each result to the actual inputs and execution mode.
- Run dry runs only in a disposable copy. Use a targeted pass with a usable starting lockfile and a fresh, full solve when no usable starting lockfile exists. Check whether the project relies on solver-affecting Composer plugins or unavailable private/path repositories before treating a plugin-free pass as representative. Report an incomplete simulation as unverified.

## 4. Run a baseline smoke test

Run a read-only smoke test on a local or development copy of the site, never on production. Record each result so you can compare it after fixes.

1. **Bootstrap:** `drush status` reports a working bootstrap and database connection.
2. **Syntax:** `php -l` passes on every PHP file in the custom modules and themes in scope.
3. **Caches:** `drush cr` completes without errors.
4. **Pages:** request the home page, a node page, a page for each custom module's routes, a page using each custom theme, `/user/login`, and an admin page such as `/admin/content`. Record each HTTP status and whether the output shows a PHP error or white screen.
5. **Errors:** read recent PHP and Drupal errors with `drush watchdog:show --severity=Error --count=20`, or the web server error log.
6. **Assets:** confirm the custom themes' CSS and JavaScript files load (HTTP 200).

Use the project's own tooling to run these, such as `ddev drush` and `ddev exec`. Note when a browser or authenticated check isn't possible. If no runnable site is available, mark the smoke test **Not run** and say why.

## 5. Report briefly and give the verdict

Keep the report short. Do not use tables. Give each issue one or two lines.

Use this shape:

```markdown
## Drupal 11 readiness — <site or project>

Drupal 10.6.3 → 11.2.8 · PHP 8.3 · Composer: Blocked

### Custom modules

**example_events**
1. **`user_load()` removed** — `example_events.module:42`
   Fix: load via entity storage. Safe · Blocker
2. **Core constraint excludes D11** — `example_events.info.yml:4`
   Fix: set `^10.3 || ^11`. Safe · Blocker

### Custom themes

**example_theme**
1. **Twig `spaceless` removed** — `templates/node.html.twig:15`
   Fix: use `{%-` / `-%}` whitespace control. Needs review: check spacing on node pages · Blocker

### Contrib, Composer and environment

1. **webform 6.2.7 needs core ^10.3** — Fix: require `^6.3`. Blocker
2. **MySQL 5.7 below D11 minimum** — Fix: move to MySQL 8.0. Blocker, manual

### Smoke test
Pass: bootstrap, syntax, caches, 9/9 pages, assets · 0 new errors

### Not checked
- Per-site enabled modules (no `core.extension.yml`).

**Verdict: ❌ Not ready for Drupal 11** — 4 blockers (3 fixable safely, 1 manual).
```

Rules:

- Group findings under **Custom modules**, **Custom themes**, and **Contrib, Composer and environment**. Omit an empty group. Name each extension once in bold.
- Each issue: a short bold title, the evidence path, then `Fix:` with the replacement, the risk (**Safe**, **Needs review: what to test**, or **Do not change: why**), and the severity (**Blocker**, **Warning**, or **manual**).
- Do not list extensions with no findings. Do not repeat details across sections.
- Smoke test: one line for passes; one line per failure.
- Not checked: one line per item, only items that affect the verdict.
- Show the Composer dry-run command and output only if it failed, in a short code block.
- End with the verdict on its own line:
  - **✅ Ready for Drupal 11** — only when Composer resolves for the exact target, no blockers remain, the environment meets the requirements, and the smoke test passes.
  - **❌ Not ready for Drupal 11** — with the number of blockers and how many can be fixed safely.
  - **⚠️ Readiness not confirmed** — when no blocker was found but a check essential to the verdict couldn't run. Say which.
- Omit credentials from excerpts and reports.

## 6. Ask before fixing

If any issue is fixable, ask the user whether to fix the issues, using the client's question tool so it appears as a popup with choices, such as `AskUserQuestion` in Claude Code. If the client has no question tool, ask in plain text and wait for an answer. Offer:

- **Fix safe issues (Recommended)** — apply only the Safe fixes.
- **Fix safe + needs-review issues** — also apply Needs review fixes, each checked as in step 7.
- **No, report only** — make no changes.

Never apply fixes without a yes. Never fix issues marked **Do not change** or **manual**, such as database server upgrades, hosting changes, or root Composer changes the user did not approve.

## 7. Fix safely

Work in the user's local or development environment, on a branch or with a clean git working tree, so every change can be reverted.

For each approved issue, one at a time:

1. Change only the deprecated code. Do not refactor, rename, reformat, restyle, or touch anything else.
2. Run `php -l` on the changed file, PHPCS with the project's standards if available, and `drush cr`.
3. Rerun the smoke-test checks that cover the changed code, and compare with the baseline: same HTTP statuses, no new errors in the log, no PHP errors in the output, and the same CSS classes, IDs, and markup on affected pages where you can check them.
4. If anything differs or fails, revert that change immediately, mark the issue **Skipped**, and tell the user what would have broken. Then continue with the next issue.

Before changing code you have not traced, or when a fix would affect code outside the extension, skip it and tell the user instead of guessing.

After the fixes, report in the same short style:

```markdown
### Fixed
1. **example_events** — replaced `user_load()` (`example_events.module:42`).
2. **example_events** — core constraint set to `^10.3 || ^11`.

### Skipped
1. **example_theme** — Twig `spaceless`: node page spacing changed; reverted.
```

## 8. Recheck everything

After fixing, or when the user chose not to fix, rerun every check before the final answer:

1. Rescan custom code for deprecated and removed APIs (step 2).
2. Rerun the Composer dry run for the exact target (step 3).
3. Rerun the full smoke test (step 4) and compare it with the baseline.

End with the recheck result and the final verdict, in the same format as step 5:

```markdown
### Recheck
Deprecated code: 1 left (skipped) · Composer: Blocked (webform) · Smoke test: pass

**Verdict: ❌ Not ready for Drupal 11** — 2 blockers left: Twig `spaceless` in example_theme (skipped), MySQL 8.0 (manual).
```

List each remaining blocker in one line with what the user needs to do. Recommend a staging rehearsal of the actual upgrade, including `drush updb` and `drush cim` on each site, before upgrading production.
