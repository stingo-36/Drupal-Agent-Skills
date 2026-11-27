---
name: drupal-sanity-check
description: Audit custom Drupal modules and themes for unused code, broken functionality, Drupal 10 and 11 compatibility, and deprecated or removed APIs. Use for Drupal extension reviews, pre-release sanity checks, cleanup candidates, and upgrade readiness checks for custom code.
---

# Drupal Sanity Check

Audit the requested custom extensions and return an evidence-based report. Review by default. Apply fixes or remove code only when the user requests implementation.

## Establish scope

1. Find the Drupal Composer root and docroot from the repository layout and Composer scaffold settings. Identify the requested modules and themes by machine name and path. For a broad audit, inventory project-owned extensions. Use contributed and core code as dependency evidence. Include them as audit targets if requested.
2. Read the locked core release and relevant constraints. Record the exact Drupal 10 and 11 versions checked, the available PHP runtimes, and any modeled or declared versions. If a target is unspecified, use project-declared supported targets or name the versions you can verify. Mark unverified versions explicitly. Keep code installed on disk, enabled extensions, and default or admin themes distinct. Label configuration export evidence separately from observed runtime state.
3. Load [the Drupal review checklist](references/drupal-review-checklist.md) for framework discovery, module and theme checks, and verification procedures. Use repo-provided commands, configuration, and tooling where available.

## Run the audit

1. **Unused code.** Trace definitions and references across PHP, Twig, YAML, JavaScript, and available configuration. Include Drupal's discovered hooks, callbacks, services, plugins, update paths, theme suggestions, components, and attached libraries. Report no-reference findings as candidates and name any unresolved dynamic, active configuration, integration, or theme-inheritance paths.
2. **Broken functionality.** Trace active entry points to their handlers, configuration, templates, and built assets. Look for concrete failures such as a route pointing to a missing method, a library targeting a missing asset, or a display still using a removed plugin. Run relevant existing analysis, tests, and local smoke checks where available and in scope. Record the command or route, expected behavior, actual behavior, and environment. Distinguish static defects from runtime failures and untested paths.
3. **Drupal 10 and 11 compatibility.** Compare extension metadata, dependencies, base themes, PHP, and APIs against each selected Drupal version. Check minor-version differences when material. Use available versioned core source, local tooling, or official documentation. If working in only one runtime, report separately which target was executed and which was reviewed statically or remains unverified.
4. **Deprecated APIs.** Use repository-configured static analysis, supplied Upgrade Status output, or Drupal API docs and change records. Resolve the actual call or configuration key before reporting. Record the deprecated and removal versions when verified, the earliest affected target, the supported replacement, and the behavior to retest. Check whether the replacement works across the supported Drupal 10 and 11 targets. Report a removed API still used on a reachable path as a compatibility or functionality blocker and cross-reference it in the deprecations summary.

## Report

Lead with the reviewed extensions, versions, and environments. Give a Drupal 10 row and a Drupal 11 row with **Blocked**, **Passed checked scope**, or **Unverified**, and name the evidence or gap for each. Use **Blocked** for a demonstrated blocker affecting that target. Use **Passed checked scope** only where a relevant test or check actually passed and clearly identify its scope.

Use these sections in order: **Broken functionality**, **Drupal 10 and 11 compatibility**, **Deprecated APIs**, **Unused-code candidates**, and **Verification coverage**. For each material finding, include the extension, severity, file and line or runtime evidence, relevant versions, recommended action, and a verification step. Use **confirmed**, **candidate**, or **unverified** as appropriate. A confirmed structural defect and a reproduced runtime failure carry different evidence. Deduplicate findings shared by multiple sections and mark gaps caused by missing tooling, active configuration, or runtime access. Keep the report usable even when only a static review is possible.
