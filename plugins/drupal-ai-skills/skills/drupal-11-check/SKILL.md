---
name: drupal-11-check
description: Assess an existing Drupal 10 site for an in-place upgrade to Drupal 11. Use to explain Composer blockers, plan compatible module and theme versions, triage Upgrade Status findings, and verify that the proposed dependency changes resolve for a specified Drupal 11 release.
---

# Drupal 11 Check

Turn an existing Drupal 10 project's evidence into an ordered upgrade plan. Work in assessment mode by default. Keep the original project files, Drupal configuration, and database untouched during the assessment.

## Collect evidence

1. Identify the site and its Composer root. Read `composer.json` and any available `composer.lock`, including dev dependencies, platform overrides, repositories, and patch definitions. Identify the current Drupal release from a usable lockfile or supplied runtime evidence. If only a version constraint is available, report the current release as unknown. Identify the exact target Drupal 11 release. If the user gives only a minor or major, look up and name a supported stable patch release in that range. If you cannot identify one, report metadata findings and leave the exact-target solve unverified. Flag an explicitly selected target that is outside Drupal's supported release window.
2. Identify the target environment's PHP, extensions, database, and Composer versions from deployment files or supplied runtime output. Keep observed runtime, declared deployment settings, and Composer's modeled platform distinct. Verify prerequisites against Drupal's documentation for the selected release.
3. Use exported `core.extension.yml` or supplied read-only site output to identify enabled modules and themes. Label export versus live evidence. If neither is available, report enabled status as unknown. A package in the lockfile only establishes that Composer resolved it.
4. Use Upgrade Status output when available. Review changed or removed APIs in relevant custom code, extension constraints, items removed from core, and patches likely to be affected. For each material custom-code finding, cite its file and line or a scanner finding. Label unscanned coverage. For proposed contributed releases, verify the release's core and PHP requirements through package metadata or its release page. Cite the evidence and treat an issue-queue patch as an unverified option until tested.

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

Use a short table with **Phase | Finding | Evidence | Action | Verification**. Use the phases **Before the upgrade**, **During the upgrade**, and **Manual decision**. Include the direct cause, the proposed change, and the next verification for each actionable finding. List anything the assessment could not check and why. Include the dry-run command and relevant result when available. Use local paths, package versions, or direct source links as evidence and omit credentials from excerpts and reports.

When the user provides only files or output, complete as much of the assessment as the evidence supports. When the user asks for implementation, apply only the requested changes in their authorized environment and verify them against the plan.
