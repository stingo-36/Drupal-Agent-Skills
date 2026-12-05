# Drupal module and theme review checklist

## Start with Drupal's entry points

- Read each extension's `.info.yml` and any extension-level Composer manifest. Check module dependencies, declared core range, PHP constraints, base theme, and discovered components against the actual dependencies available for each target. An extension's `core_version_requirement` declares intent. Verify implementation and dependencies independently.
- Inventory enabled modules and default and admin themes using exported `core.extension.yml` and `system.theme.yml`, or equivalent read-only runtime evidence. Exports may lag active configuration. Consider config splits, subthemes, install profiles, enabled but infrequently used features, and route-level theme negotiation where relevant.
- For a module, inspect routes, permissions, links, forms, services, and plugins alongside code. Match route and menu references to callable handlers and known routes. Resolve aliases, factories, container tags, event subscriber wiring, and plugin IDs. Inspect configuration that uses entity field plugins, Views handlers, blocks, queues, and formatters.
- For a theme, inspect inherited features, declared libraries and dependencies, UI components, Twig includes, template suggestions, preprocess functions, and CSS or JavaScript referenced by PHP or Twig. Follow library inheritance and overrides. Distinguish an absent tracked source file from an expected build output and verify the project's build arrangement.
- Review callbacks reached through form handlers, Ajax or batch operations, events, cron, queue workers, and exposed extension points. Align checks with the exact core version because discovery mechanisms can change between minor releases.

## Inspect access, data and configuration

- Resolve each route's permission or access callback, including entity and field access where relevant. A permission can come from core or an enabled dependency. Check privileged operations against the intended roles and inspect access-result cacheability, CSRF protection and HTTP method constraints for state changes.
- Follow untrusted input to Twig, render arrays, JavaScript and queries. Check Twig `|raw`, `Markup::create()`, dynamic URLs, query interpolation and DOM sinks in context. Review form validation, CSRF and access together. Trace uploads and downloads through validator constraints, storage, executable extensions, ownership and access. A private file path alone does not establish complete authorization.
- Look for hardcoded credentials and sensitive values in exported config, URLs, logs, exception output and responses. Use file-only hits or redact values before capturing command output. Report presence, location and impact with the value redacted. Review outbound requests for TLS verification, permitted destinations and redirects, data sent, and timeouts. Trace whether cache tags, contexts and max-age account for the underlying entity, permissions, language or current account as appropriate. Test cache variation with different accounts when safely possible.
- Validate PHP, Twig, YAML and JavaScript with project-configured tools when available. Review Coder and static analysis output against versioned source before assigning severity.
- Match service arguments to constructors, config schema and dependencies to actual config objects, and plugin IDs and definitions to their managers. Use reachable entry points and evidence when assigning impact. Distinguish missing local artifacts, missing dependency evidence and an invalid declaration.

## Trace usage before suggesting cleanup

- Search implementation names, plugin IDs, service IDs, library IDs, route names, aliases, paths, and template names in the repository and available active/exported configuration. PHP calls, render arrays, Twig, service configuration, and JavaScript can all provide references.
- Check framework discovery by naming convention, attributes or annotations, service definitions, and configuration. Account for hook names, Twig extensions and preprocessors, theme suggestions, generated templates, update and post-update hooks, plugin classes, service tags and event subscribers, registered callbacks, batch, queue and cron, and attached JavaScript behaviors. These may have no direct call sites.
- Follow dynamic registrations and inheritance. For public APIs and assets, consider outside consumers before suggesting removal. For unused libraries, check `#attached`, Twig `attach_library()`, extension metadata, dependency lists, and overrides. A library can be used by another library even if it is never attached by name from application code.
- Identify missing evidence for each candidate. Strong static evidence includes an unreachable branch or an unreferenced private helper after checking callback definitions and dynamic calls in the owning scope. A file or CSS selector with no search hits remains a candidate when rendered markup, active configuration, or external integrations are unavailable. Retain upgrade functions until the supported upgrade path is assessed.

## Verify behavior

| Area | Static evidence | Runtime check when available |
| --- | --- | --- |
| Routes and links | Handler class and method, route name, requirements, and links resolve | Open the authorized local route with the expected role and check status and content |
| Forms, Views, and plugins | Referenced fields, handlers, displays, and services exist | Render the affected form or display and exercise a safe success and validation case using disposable data when needed |
| Theme rendering | Templates, suggestions, includes, inheritance, and assets resolve | Render key pages with the expected theme and review template, console, and asset-loading errors |
| Ajax and JavaScript | Library dependencies and Drupal behaviors correspond to the actual dependencies and selectors | Exercise the UI before and after an Ajax update and check that handlers behave as expected |
| Updates and scheduled work | Callbacks and update functions exist and refer to available services and data structures | Use a dedicated test, fixture, or disposable environment for state-changing behavior |

- Use the project's documented tooling first. Examples include `php -l` for individual PHP files, configured PHPStan with Drupal support for API and code checks, and existing PHPUnit or browser tests for behavior. Validate Twig in the Drupal rendering context where possible. Generic syntax checks cannot verify Drupal discovery or a complete render.
- Choose representative routes, roles, pages, display modes, and interactions based on affected functionality. Run existing tests in their configured test environment. Report cases that were actually exercised. Use a test database or disposable environment for mutating flows and keep routine audits free of changes to live sites or project files.
- Keep an unavailable environment as a coverage gap. Continue with source checks when a site, PHP, Composer, Drush, or browser tooling is missing. Report the expected verification command or behavior when useful.
- File reads and `php -l` are source checks. Review tool configuration before invoking a linter with plugins or a PHP analysis bootstrap. Drupal bootstrap, HTTP requests, tests, cache operations and generators can write state. Run applicable tests only when authorized and pointed at disposable data. Avoid cache rebuilds, configuration commands, package installation and database updates during the audit.

## Severity and confidence

| Severity | Impact |
| --- | --- |
| **Critical** | Serious security vulnerability or major system failure |
| **High** | Broken functionality, significant security issue or confirmed compatibility blocker |
| **Medium** | Reliability, deprecation or maintainability issue with meaningful impact |
| **Low** | Minor coding standards or maintainability problem |
| **Informational** | Supported observation with no corrective action currently required |

Assign confidence separately. **Confirmed** requires sufficient static or runtime evidence of the defect. **Candidate** needs more investigation, including unresolved dynamic consumers. **Unverified** means the available evidence or environment cannot validate the check. State the missing evidence. Group related symptoms under their shared cause.

## Check version-specific changes

- Use supported PHP and dependency combinations for the exact target releases. Review Drupal core and contrib packages separately. A target installation or test run establishes more than a declared version range. Keep missing packages, target-specific failures, and tooling limitations distinct.
- Verify broken or deprecated API use against the audited version's API signature, change record, or trusted analyzer. Distinguish a callable deprecated API from a call that fails on the audited version. For an explicit Drupal 11 migration, use the Drupal 11 compatibility workflow.
- Report each underlying problem once. A removed API used by an upload form can affect both compatibility and real behavior. Point to the same finding from both summaries and recommend retesting valid and invalid uploads.

## References

- [Drupal Plugin API](https://www.drupal.org/docs/drupal-apis/plugin-api)
- [Route access checking](https://www.drupal.org/docs/drupal-apis/routing-system/access-checking-on-routes) and [Cache API](https://www.drupal.org/docs/drupal-apis/cache-api)
- [Writing secure Drupal code](https://www.drupal.org/docs/administering-a-drupal-site/security-in-drupal/writing-secure-code-for-drupal) and [file validator constraints](https://www.drupal.org/node/3363700)
- [Drupal 10 to 11 upgrade guide](https://www.drupal.org/docs/upgrading-drupal/upgrading-drupal/how-to-upgrade-from-drupal-10-to-drupal-11)
- [Upgrade Status](https://www.drupal.org/project/upgrade_status)
- [Twig template naming](https://www.drupal.org/docs/develop/theming-drupal/twig-in-drupal/twig-template-naming-conventions)
- [Theme libraries and assets](https://www.drupal.org/docs/develop/theming-drupal/adding-assets-css-js-to-a-drupal-theme-via-librariesyml)
- [Drupal automated test types](https://www.drupal.org/docs/develop/automated-testing/types-of-tests)
- [Legacy file extension validator](https://api.drupal.org/api/drupal/core%21modules%21file%21file.module/function/file_validate_extensions/10) and [validator constraint replacement](https://www.drupal.org/node/3363700)
