---
name: drupal-11-check
description: Assess an existing Drupal 10 site for an in-place upgrade to Drupal 11. Use to explain Composer blockers, plan compatible module and theme versions, triage Upgrade Status findings, find deprecated code in custom modules and themes with replacements that keep the UI and behavior unchanged, and verify that the proposed dependency changes resolve for a specified Drupal 11 release.
---

# Drupal 11 Check

Turn an existing Drupal 10 project's evidence into an ordered upgrade plan. Work in assessment mode by default. Keep the original project files, Drupal configuration, and database untouched during the assessment.

## Collect evidence

1. Identify the site and its Composer root. Read `composer.json` and any available `composer.lock`, including dev dependencies, platform overrides, repositories, and patch definitions. Identify the current Drupal release from a usable lockfile or supplied runtime evidence. If only a version constraint is available, report the current release as unknown. Identify the exact target Drupal 11 release. If the user gives only a minor or major, look up and name a supported stable patch release in that range. If you cannot identify one, report metadata findings and leave the exact-target solve unverified. Flag an explicitly selected target that is outside Drupal's supported release window.
2. Identify the target environment's PHP, extensions, database, and Composer versions from deployment files or supplied runtime output. Keep observed runtime, declared deployment settings, and Composer's modeled platform distinct. Verify prerequisites against Drupal's documentation for the selected release.
3. Use exported `core.extension.yml` or supplied read-only site output to identify enabled modules and themes. Label export versus live evidence. If neither is available, report enabled status as unknown. A package in the lockfile only establishes that Composer resolved it.
4. Use Upgrade Status output when available. Review changed or removed APIs in relevant custom code, extension constraints, items removed from core, and patches likely to be affected. For each material custom-code finding, cite its file and line or a scanner finding. Label unscanned coverage. For proposed contributed releases, verify the release's core and PHP requirements through package metadata or its release page. Cite the evidence and treat an issue-queue patch as an unverified option until tested.

## Check deprecated code without breaking anything

Find deprecated code in custom modules and themes, and propose a replacement for each one that keeps the site's UI and functionality exactly as they are.

1. **Scan.** Look for code that is deprecated in the source release or removed in the target, not only code that is already removed:
   - PHP: deprecated functions, methods, classes, hooks, services, constants, and `@deprecated` APIs the code calls or extends, using Upgrade Status, PHPStan deprecation rules, or `drupal-rector --dry-run` output when available.
   - Twig: removed filters, tags, and functions, such as `spaceless` and `{% filter %}`.
   - JavaScript and libraries: `jquery.once`, removed `core/` libraries, and deprecated `Drupal.*` APIs.
   - Info and library files: outdated `core_version_requirement`, deprecated library or dependency names.
   Cite the file and line for each finding.
2. **Choose a behavior-preserving replacement.** Propose the documented replacement that returns the same result, renders the same markup, and keeps the same CSS classes, IDs, `data-` attributes, Twig variables, form element keys, routes, permissions, cache metadata, and hook or event timing. Use the deprecation message and the change record as the source for the replacement, and link the change record when you can.
3. **Check what the replacement could affect.** Before proposing it, trace the code's callers and outputs: templates and preprocess functions, JavaScript selectors and behaviors, CSS that targets the markup, form alters, and other modules that call or override the code. Note any difference in return type, argument order, null handling, escaping, or ordering.
4. **Classify the risk.**
   - **Safe:** a drop-in replacement with identical behavior and output.
   - **Needs review:** the replacement differs in a way that could change behavior or the UI. Say exactly what differs and what to test, and offer the most behavior-preserving option, such as a compatibility shim or a version check.
   - **Do not change yet:** no replacement exists that keeps the current behavior, or the change would affect other extensions. Explain why and what decision is needed.
   Never present a fix as safe unless you have checked step 3.
5. **Do not apply fixes during the assessment.** Report them only. When the user asks for implementation, change only the deprecated code, keep everything around it as it is, and do not refactor, rename, reformat, or restyle anything else. After each change, run the relevant checks (PHP lint, PHPCS, Upgrade Status rescan, cache rebuild) and list the pages, forms, or features to check by hand so the user can confirm nothing else changed.

## Verify the dependency plan

Use [the Composer verification procedure](references/composer-verification.md) for exact commands, staged upgrades, and failure classification.

- Explain the root constraint or dependency chain behind each conflict. Record the current locked version and proposed version or constraint where known.
- Check a Drupal 10 preparation phase when you recommend preparatory Composer changes. Then check the Drupal 11 plan with the intended target platform and normal dependency scope, including dev dependencies by default. Scope each result to the actual inputs and execution mode.
- Run dry runs only in a disposable copy. Use a targeted pass with a usable starting lockfile and a fresh, full solve when no usable starting lockfile exists. Check whether the project relies on solver-affecting Composer plugins or unavailable private/path repositories before treating a plugin-free pass as representative. Report an incomplete simulation as unverified.
- Keep custom code, database updates, configuration, patch application, and runtime behavior open until separately verified. Upgrade Status and a successful dependency solve each support specific findings. Recommend a staging rehearsal after the blockers are resolved.

## Return the plan

Lead with the source version, exact target, and two statements:

- **Composer verdict** — **Resolves**, **Blocked**, or **Unverified**, with the exact scope and reason. Name the candidate being evaluated. Use **Blocked** for a demonstrated conflict in that candidate. Use **Unverified** if access, runtime facts essential to the solve, or required solver behavior are missing. Report confirmed baseline conflicts separately when a revised candidate remains unverified.
- **Site readiness** — **Known blockers** or **Staging verification pending**, with any unresolved custom-code, database, or environment checks. Only report **Verified on staging** when the evidence actually covers the stated target and scope.

Do not use tables. Report findings as point-wise lists grouped under these headings, in this order, and omit a heading that has no findings:

1. **Custom modules**
2. **Custom themes**
3. **Contributed modules and themes**
4. **Composer and patches**
5. **Environment**

Under each heading, give every affected extension or item its own `###` entry, named with its machine name and path. Number its issues as top-level points, each with a short bold title, and nest the details as sub-points beneath it. Leave a blank line between issues. Use this shape:

```markdown
### example_module (`web/modules/custom/example_module`)

1. **`user_load()` removed in Drupal 11**
   - **Current issue:** The module still calls `user_load()`, which no longer exists.
   - **Evidence:** `example_module.module:42`
   - **How to fix:** Load the user through the entity type manager's `user` storage.
   - **Impact:** Safe. Returns the same user entity or `NULL`; no UI or behavior change.
   - **Status:** Blocker, before the upgrade.
     - Verify: Upgrade Status rescan.

2. **Core version constraint excludes Drupal 11**
   - **Current issue:** `core_version_requirement: ^9 || ^10` doesn't allow Drupal 11.
   - **Evidence:** `example_module.info.yml:4`
   - **How to fix:** Change it to `^10.3 || ^11`.
   - **Impact:** Safe. Metadata only.
   - **Status:** Blocker, before the upgrade.
```

- **Title** — name the problem in a few words, so a reader can scan the numbered points alone.
- **Current issue** — state the direct cause in one or two sentences.
- **Evidence** — cite a local path with line number, a scanner finding, a package version, or a direct source link. Put several pieces of evidence as their own sub-points.
- **How to fix** — give the proposed change concretely, such as the replacement API, the new version constraint, or the patch to reroll or drop. When the fix has several steps, list them as numbered sub-points.
- **Impact** — required for every code fix. Give the risk class from the deprecated-code check (**Safe**, **Needs review**, or **Do not change yet**) and say in one line whether the UI or behavior could change. For **Needs review**, list what differs and what to test as sub-points.
- **Status** — include it when it adds information. State whether the issue is a **Blocker**, a **Warning**, or a **Manual decision**, and when it must happen (**Before the upgrade** or **During the upgrade**). Put the next verification step as a `Verify:` sub-point. Mark anything not yet confirmed as **Unverified**.

Keep each sub-point to one line or two where possible. When an extension was scanned and has no findings, you may list it once as `No issues found` instead of omitting it.

After the findings, add:

- **Dry run** — the command you ran and the decisive lines of its result, in code blocks, when available.
- **Not checked** — a bulleted list of what the assessment could not check and why.

Omit credentials from excerpts and reports.

When the user provides only files or output, complete as much of the assessment as the evidence supports. When the user asks for implementation, apply only the requested changes in their authorized environment and verify them against the plan.
