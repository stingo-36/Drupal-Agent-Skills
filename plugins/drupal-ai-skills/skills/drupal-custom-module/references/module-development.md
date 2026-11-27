# Module development and verification

## Files and discovery

| Create when needed | Place in the module |
| --- | --- |
| Module metadata | `<machine_name>.info.yml` at the module root |
| Routes, permissions, and menu links | `<machine_name>.routing.yml`, `<machine_name>.permissions.yml`, and the applicable `<machine_name>.links.*.yml` at the module root |
| Container services and subscribers | `<machine_name>.services.yml` at the root for explicit definitions. Use PSR-4 class paths such as `src/EventSubscriber/`. |
| Controllers, forms, plugins, and entities | `src/Controller/`, `src/Form/`, `src/Plugin/`, or `src/Entity/`. Follow the API's specific discovery path, such as `src/Plugin/Block/` for a block. |
| Hook classes and compatibility wrappers | `src/Hook/` for class-based hooks and `<machine_name>.module` for compatibility wrappers and hooks that require procedural discovery |
| Install and update lifecycle | `<machine_name>.install` for install, schema, uninstall, and numbered update hooks. Use `<machine_name>.post_update.php` for post-update functions. |
| Configuration defaults and schema | `config/install/` for defaults, `config/optional/` for configuration that can wait for its dependencies, and `config/schema/<machine_name>.schema.yml` for the module's configuration schema |
| Assets and templates | `<machine_name>.libraries.yml` at the root, `css/` and `js/` for assets, and `templates/` for Twig |
| Automated tests | `tests/src/Unit/`, `tests/src/Kernel/`, `tests/src/Functional/`, or `tests/src/FunctionalJavascript/`, according to the behavior under test |

Set `name`, `type: module`, and `core_version_requirement` in the info file. Add a clear description and follow the project's package grouping. Use a constraint with both selected minor floors. For example, `'^10.6 || ^11.4'` describes a module whose selected minimums are 10.6 and 11.4. Declare required Drupal modules using their project and module names, such as `drupal:node`. Only add a module-level `composer.json` when packaging or dependency management needs it.

## Compatibility and coding standards

- Use constructor injection where supported by the relevant service, controller, form, or plugin factory. Follow the factory or registration pattern supported by the minimum versions. Keep procedural entry points thin and delegate substantial logic to a service.
- Prefer `#[Hook(...)]` methods in `src/Hook/` when the hook supports class discovery on the Drupal 11 target. For Drupal 10 or 11.0 compatibility, use Drupal's documented pattern. Register the hook class as a service and add a thin `#[LegacyHook]` function in `<machine_name>.module` that delegates to the class. Preserve the hook signature, reference parameters, and return value where applicable. Verify the hook runs once on each target.
- Where a hook requires procedural discovery on the selected targets, keep the required function in Drupal's expected file and delegate substantial logic to a class or service. Apply Drupal Coder checks to `.module`, `.install`, and PHP class files.
- Prefer PHP attributes for plugins when the specific plugin manager supports them on both minimum versions. Check the plugin manager and a core or contributed example for the actual plugin type. Avoid using a discovery mechanism deprecated on either target.
- Follow Drupal's PHP, documentation, YAML, Twig, and JavaScript standards for the languages used, plus the project's configured rules. For features that expose routes or UI, wire permissions and access to the requested behavior, preserve render and access cacheability, and use Drupal translation APIs for user-facing strings.

## Verification

- Run the repository's lint and coding standards checks against the module. For a project with Coder configured and without a project-specific ruleset, an example is `vendor/bin/phpcs --standard=Drupal,DrupalPractice --extensions=php,module,inc,install,profile,test,yml <module-path>`. Use the configured Twig or frontend checks for any relevant files.
- Run the project's Drupal-aware PHPStan configuration and any configured deprecation checks. When available, run Upgrade Status from Drupal 10 as additional forward-compatibility evidence. Resolve actual calls and plugin or hook discovery against versioned API docs or source. A passing style check alone provides no deprecation coverage. Keep deprecation checks enabled and fix deprecated calls on any supported target.
- Verify module discovery and installation, then exercise the smallest meaningful success path and relevant access or configuration behavior on both targeted majors. Consider a unit test for isolated logic, a kernel test for container or storage behavior, or a functional test for a route or form. Use the project's existing test tooling and isolated site data for tests that change state. Record any version, deprecation, or runtime coverage gaps.

## Official references

- [Naming and placing a Drupal module](https://www.drupal.org/docs/develop/creating-modules/naming-and-placing-your-drupal-module)
- [Module metadata and core requirements](https://www.drupal.org/docs/develop/creating-modules/let-drupal-know-about-your-module-with-an-infoyml-file)
- [Drupal core releases](https://www.drupal.org/project/drupal) and [PHP requirements by core version](https://www.drupal.org/docs/getting-started/system-requirements/php-requirements)
- [Drupal coding standards](https://www.drupal.org/project/coding_standards) and [Coder](https://www.drupal.org/project/coder)
- [Attribute-based plugins](https://www.drupal.org/docs/drupal-apis/plugin-api/attribute-based-plugins) and [object-oriented hooks change record](https://www.drupal.org/node/3442349)
- [Drupal API reference](https://api.drupal.org/) and [Drupal automated test types](https://www.drupal.org/docs/develop/automated-testing/types-of-tests)
