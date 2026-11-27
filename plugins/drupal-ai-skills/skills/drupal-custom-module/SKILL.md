---
name: drupal-custom-module
description: Create, scaffold, or implement a new custom Drupal module using one codebase for Drupal 10 and 11. Use when a request calls for a new module with Drupal's standard file layout, coding standards, and APIs free of known deprecations. For an audit or a site upgrade, use the relevant review workflow.
---

# Drupal Custom Module

Implement the requested feature as a custom module that works on both Drupal 10 and 11. Use the same module on both versions.

## Clarify before creating files

Review the request and relevant project code, configuration, and conventions. If a missing or ambiguous requirement would change the module's behavior, scope, or who can use it, ask the user for the needed decisions together in the interactive question prompt when available. Use one question per decision and offer two or three short, distinct choices when practical. Put the recommended choice first when the project or request supports a recommendation. Keep free-text entry available for a custom choice and use a free-text question for values the user needs to supply, such as an email address or numeric limit. If the interactive prompt is unavailable, present the same choices in chat. Wait for the answers before creating or scaffolding module files. Choose routine implementation details from project conventions. Move to the implementation plan when the behavior is clear.

For example, if asked to send email on node updates, ask about any unresolved content types, recipients, and whether every update or only specific field changes should trigger a message.

## Present the implementation plan

Find the Composer root, Drupal docroot, custom modules directory, and project conventions. Read the project's declared core and PHP support, CI matrix, and installed or locked versions. Verify the minimum Drupal minor and PHP version you intend to support on each major. When the project specifies no minimum, use the official supported release lines and PHP requirements to select a minimum for each major and state that assumption. Use locked versions to identify the current environment. Verify the other major separately.

Show the user a concise implementation plan before writing or scaffolding module files. Include the module name and location, a folder tree, and a table describing what each planned file will contain. Explain the Drupal APIs and compatibility choices, how the feature will be verified on Drupal 10 and 11, and any assumptions that affect the plan.

For a plan-only request, deliver the plan and end the turn. For an implementation request, show the plan before opening an interactive approval prompt when available. Offer choices to approve and build, request changes, or stop. If the interactive prompt is unavailable, ask in chat. Wait for explicit approval before creating, scaffolding, or editing any module files. The original request to build the module does not count as approval of the plan. If the user requests changes, show the revised plan and wait for explicit approval of that version.

## Build and verify

1. **Build in the existing layout.** Use `<docroot>/modules/custom/<machine_name>/` unless the project uses another custom module location. Use lowercase snake case for the machine name and `Drupal\<machine_name>` for PHP classes. Declare the supported core ranges and Drupal module dependencies in `<machine_name>.info.yml`. Keep any package-level Composer constraints consistent with the module metadata. Create only the files the feature needs. Use [the module development reference](references/module-development.md) for file placement and compatibility decisions.
2. **Use public APIs supported by both targets.** Check the relevant core or contributed API in both versions for symbols, signatures, discovery rules, and deprecations. Account for the lowest supported PHP version and external dependency constraints. Prefer class-based hooks in `src/Hook/` where supported for that hook. Keep any required procedural entry point thin and use Drupal's documented compatibility pattern for Drupal 10. If the feature needs different APIs, use a small, tested compatibility layer only when both code paths can avoid deprecated APIs on their respective targets. Surface a requirement that cannot be met under the requested support range before narrowing it.
3. **Verify before reporting completion.** Run the repository's Drupal coding standards, PHP lint, and Drupal-aware static analysis and deprecation checks on the new module. Exercise module installation and the requested behavior on Drupal 10 and 11 with the project's test runner or disposable environments. Correct failures in the new module and repeat the affected checks. Report the declared support range, exact versions and PHP runtimes checked, and any checks you could not run. Base a compatibility claim on the checks actually performed.
