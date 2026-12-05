# Site-wide Drupal 11 readiness assessment

Use this read-only procedure when the user explicitly requests a site-wide assessment. Keep all source changes in this procedure confined to Composer simulations in disposable copies.

## Collect evidence

1. Read [the Composer verification procedure](composer-verification.md) to identify the Composer root, docroot, runner, sites and installation profiles. Use supplied runtime evidence for the source version and label lockfile-only resolution. Report the source as unknown when only a constraint exists. Verify the Drupal 10.3.0 minimum for the Drupal 11 transition. Identify the requested exact Drupal 11 patch. For a major or minor request, verify and state a supported stable patch in that range. Flag unsupported targets. If a target cannot be pinned, document the missing check.
2. Inspect `composer.json` and `composer.lock`. Start with file names and redact sensitive matches before displaying source, config or tool output. Identify direct and transitive requirements including dev dependencies, repository access, patches, and plugin-dependent resolution. Verify PHP, required extensions, Composer, database engine/version and other deployment requirements against the exact Drupal release. Distinguish declared, observed and Composer-modeled platforms. Check the approved project runner (including DDEV) before assuming host tools match.
3. Inventory packages resolved in the lock, extensions available on disk and enabled status per site from supplied runtime evidence or exported `core.extension.yml`. Identify default and admin themes when known. Compare enabled extensions with the target's release notes and source, including core extensions moved to contrib, obsolete functionality and missing replacement packages. Label the export and ask for runtime evidence if the distinction affects the verdict.
4. Review supplied Upgrade Status findings and scan relevant PHP, Twig, JavaScript and extension metadata for version-specific removals. Give file/line evidence and the supported replacement, and check impact on access, UI, cacheability and return values. For contrib, verify candidate core and PHP constraints, maintenance/security status, repository provenance and available releases. Review patch paths and hunks against the candidate source when available. A dry run does not establish patch applicability or runtime compatibility.

## Verify the dependency plan

Follow the reference for static inspection, isolated solves and error classification. Trace each conflict to root and transitive constraints. If a Drupal 10 preparation solve is needed, keep its result distinct from the exact Drupal 11 solve. Preserve real platform requirements, dependency constraints and Composer package security policy. Missing metadata, private access, plugins, permissions or tools can leave a solve unverified. Do not present a skipped, failed, or nonrepresentative check as successful.

## Report

Give the exact versions, execution mode and evidence for each material item. Classify **Confirmed blocker**, **Potential issue**, or **Unverified**. Present an ordered plan with the current and proposed dependency ranges, prerequisites and validation checkpoints. Include redacted commands and decisive output for attempted solves. Report Composer resolution, system requirements, contrib compatibility, custom code, patches, database update readiness, config readiness and runtime/functional readiness as separate checks. Leave database and runtime readiness **Unverified** without sufficient supplied evidence from the relevant site and version. Apply the same evidence rule to configuration. A successful solve establishes only the assessed dependency result.

- **Not ready** when a prerequisite or conflict is demonstrated.
- **Readiness unverified** when an essential check is missing or nonrepresentative.
- **Ready for upgrade rehearsal** when prerequisites, the representative exact-target solve, enabled extensions, patch and custom-code checks are verified within scope without blockers. An actual upgrade and its site behavior need separate verification.
