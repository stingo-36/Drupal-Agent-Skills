# Module development and verification

| Purpose | Drupal placement |
| --- | --- |
| Metadata | `<module>.info.yml` with `name`, `type: module`, `core_version_requirement` and dependency names such as `drupal:node` |
| Routes, access and UI links | `<module>.routing.yml`, `<module>.permissions.yml` and applicable `<module>.links.*.yml` |
| Container services and subscribers | `<module>.services.yml` and PSR-4 paths such as `src/EventSubscriber/` |
| Controllers, forms, entities and plugins | `src/Controller/`, `src/Form/`, `src/Entity/` and the specific plugin manager's discovery path |
| Hooks and lifecycle | `src/Hook/` or `<module>.module` for compatible hooks, `<module>.install` for numbered updates, `<module>.post_update.php` for post-updates |
| Configuration | `config/install/` for defaults, `config/optional/` for optional configuration and `config/schema/<module>.schema.yml` for configuration types |
| Rendering and browser assets | `templates/`, `<module>.libraries.yml`, `css/` and `js/` as needed |
| Tests | `tests/src/Unit/`, `Kernel/`, `Functional/` or `FunctionalJavascript/` under `tests/src/` |

- Match exact core and PHP floors to the project. For example, `~10.6.0 || ~11.3.0` accepts patch releases in the two named minor lines. Align any module-level Composer manifest with the info file. A declared range expresses intent and needs testing.
- Inject services through the constructor, with the container definition or factory appropriate to the controller, form or plugin type. Keep procedural entry points thin. Use Entity API storage and explicit query `accessCheck()` decisions and check entity and field access when exposing results. A database query or Entity API load alone does not apply every output access rule.
- For hooks that support class-based discovery, `#[Hook]` in `src/Hook/` is available from Drupal 11.1. The documented Drupal 10.1–11.0 compatibility pattern uses a registered service and a procedural `#[LegacyHook]` wrapper. Choose it when the supported floors and hook allow it. Verify each hook fires once. Check the exact hook before migrating discovery, including lifecycle hooks that require a specific procedural file. Likewise, use plugin attributes only where the exact manager supports them on both floors.
- Use typed configuration and schema for deployable settings. Pick config, state, content or key/secret storage according to the data's lifecycle. Defaults in `config/install` apply on installation and do not backfill an already-enabled module. Plan existing-site defaults or migrations explicitly and preserve saved data. Keep entity operations, input validation, and error handling in the appropriate APIs.
- Include the source `langcode` in defaults for config with translatable properties such as `label` or `text`. Preserve an existing language code and handle older or absent records before typed form validation. Use `string` for intentionally non-translatable values. Verify that the form saves and the updated value renders on both clean and already-enabled fixtures.

## Security and code quality checks

- Resolve routes to callable handlers and match route and operation access to declared permissions or entity and field access. Use Form API for form validation and CSRF handling. Use the route's documented CSRF check for state-changing non-form requests where appropriate, and constrain HTTP methods so GET requests do not change state. Check denied as well as permitted access.
- Validate inputs according to their use. Use Database API conditions or placeholders for query values, and allowlist dynamic identifiers or operators. Keep untrusted text escaped using Twig autoescaping or `#plain_text`. Check raw markup, URLs and JavaScript DOM insertion separately. Use translation APIs for interface strings and placeholders.
- Use `managed_file` with file validator constraints supported by the target versions. Limit type and size, use a non-executable storage path, and check file ownership, access and lifecycle before exposing downloads. For confidential files, use private storage outside the webroot and enforce download authorization. A private URI alone does not define who may read a file.
- Inject the HTTP client and keep TLS certificate verification enabled. Constrain request destinations and redirects when endpoint configuration can be influenced by users. Keep credentials in the project's approved secret source and out of source, exported config, URLs, logs and error responses. Validate responses and handle failures or timeouts with a bounded, appropriate retry policy when the operation supports retries.
- Check service constructor signatures and registrations, plugin discovery, module and class names, schema/default agreement, and exception handling. Carry access and entity/config cacheability into render arrays or cacheable responses. Vary by the actual context, invalidate with dependency tags and honor max-age. Test that personalized output cannot be reused for the wrong visitor.

## Verification

- Run the repository's checks in its runner. For Drupal Coder without repository overrides, use `vendor/bin/phpcs --standard=Drupal,DrupalPractice --extensions=php,module,inc,install,profile,theme,test,yml <module-path>` with Coder registered. Use the project's PHPStan config and deprecation rules. Linting and style results do not establish runtime compatibility.
- Use a unit test for standalone logic, kernel tests for container, config or storage integration and functional tests for routes, forms and permissions. Check existing installations, fresh defaults, invalid input, access and cache invalidation when relevant. Run with disposable data and report any missing PHP, database or frontend checks.

## Drupal sources

- [Module metadata and core ranges](https://www.drupal.org/docs/develop/creating-modules/let-drupal-know-about-your-module-with-an-infoyml-file), [supported core releases](https://www.drupal.org/project/drupal), [PHP requirements](https://www.drupal.org/docs/getting-started/system-requirements/php-requirements)
- [Object-oriented hooks and the compatibility shim](https://www.drupal.org/node/3442349), [attribute-based plugins](https://www.drupal.org/docs/drupal-apis/plugin-api/attribute-based-plugins)
- [Route access checking](https://www.drupal.org/docs/drupal-apis/routing-system/access-checking-on-routes), [Cache API](https://www.drupal.org/docs/drupal-apis/cache-api), [Configuration API](https://www.drupal.org/docs/drupal-apis/configuration-api), [Entity API](https://www.drupal.org/docs/drupal-apis/entity-api), [Form API](https://www.drupal.org/docs/drupal-apis/form-api)
- [Drupal 10 configuration data types](https://api.drupal.org/api/drupal/core%21config%21schema%21core.data_types.schema.yml/10) and [Drupal 11 configuration data types](https://api.drupal.org/api/drupal/core%21config%21schema%21core.data_types.schema.yml/11.x)
- [Writing secure Drupal code](https://www.drupal.org/docs/administering-a-drupal-site/security-in-drupal/writing-secure-code-for-drupal), [file validator constraints](https://www.drupal.org/node/3363700), [Key providers](https://www.drupal.org/project/key)
- [Coding standards](https://www.drupal.org/project/coding_standards), [Coder](https://www.drupal.org/project/coder), [test types](https://www.drupal.org/docs/develop/automated-testing/types-of-tests)
