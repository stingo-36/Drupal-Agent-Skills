# Composer verification for Drupal 10 to 11

## Baseline and inputs

- Locate the manifest the project runner actually uses. Check Composer scaffold `extra.drupal-scaffold.locations.web-root`, installer paths, DDEV `composer_root` and `docroot`, or container mount and working-directory settings. A Composer root may be nested, with `web/`, `docroot/`, the project root or another docroot. Resolve inconsistent or inaccessible paths before choosing a runner. Keep the check read-only when only source is available.
- For multisite, inspect `sites/sites.php`, site directories, site-specific config sync paths, and available profile metadata without executing settings files. Check per-site extension exports and default/admin themes. A shared lock describes shared packages, while an export or supplied runtime inventory describes one site. Inspect custom installation profile modules, metadata, and local Composer path dependencies when they constrain the target.
- Use the project's established Composer runner when available. A DDEV, container, or CI command can use different PHP or extension versions from the host shell. Record the runner, Composer version, PHP and extensions, declared platform overrides, and target runtime evidence. For DDEV, run `ddev composer` from the isolated project's Composer context and verify the actual container working directory and mounts. Never reuse a DDEV project identity or the original site or database to make a solve run. Review project hooks and wrapper arguments before use. If the necessary isolated runner is unavailable, report that gap and label any alternative model.
- For projects below Drupal 10.3, plan an update to a suitable supported Drupal 10 release first so the prerequisite core database updates can be applied. Consult the [Drupal 10 to 11 upgrade guide](https://www.drupal.org/docs/upgrading-drupal/upgrading-drupal/how-to-upgrade-from-drupal-10-to-drupal-11) and the linked runtime requirements. Review enabled core extensions that moved to contrib, especially when they still provide site functionality.
- Inspect root requirements, `require-dev`, `conflict`, `replace`, `repositories`, `minimum-stability`, `config.platform`, locked platform requirements, patches and workflow-specific flags. Also check environment overrides, repository priority and Composer's security policy. Keep credentials, auth files, tokenized URLs and raw sensitive output out of copied fixtures and reports. Use the runner's approved credential mechanism only where needed.
- Check whether the starting lockfile is readable and matches the starting `composer.json` before staging changes for the phase. A missing, invalid, or already out-of-sync lockfile cannot establish a locked baseline. The expected mismatch after staging proposed constraints does not invalidate a previously usable baseline.
- Keep runtime and Composer platform checks distinct. `composer check-platform-reqs --lock` checks the real PHP and extensions against the current lockfile and ignores `config.platform`. Running it against a Drupal 10 lock does not verify a Drupal 11 candidate. For a target solve, use the target runtime where possible. If modeling a platform, use only observed or declared values and identify the model's limits. Do not make a passing result by ignoring required platform packages.

## Explain the current constraints

Run static checks with scripts and plugins off, using the project runner. Validate the starting files with `composer --no-plugins --no-scripts validate --no-check-publish`. Distinguish publish/schema warnings from an invalid manifest or stale lock. With a usable lock, run `composer --no-plugins --no-scripts show --locked` and `composer --no-plugins --no-scripts check-platform-reqs --lock` in the relevant runtime. These checks can run against the baseline in the isolated runner.

With a usable starting lockfile, run this command, substituting the exact target for `<11.x.y>`. Without one, use the root constraints and package metadata to explain known conflicts and report the locked dependency chain as unverified.

```bash
composer --no-plugins --no-scripts prohibits --locked --tree drupal/core '<11.x.y>'
```

The current root constraint and already-locked versions can appear in this tree. Explain which root packages need to change together and which transitive requirements actually conflict. Exclude a root constraint intentionally replaced in the proposal from the list of remaining blockers. Before recommending a candidate version, verify its core and PHP/extension constraints against the intended target in package metadata or the exact release. Check `abandoned`, security advisory coverage, replacement metadata and project maintenance. Treat replacement metadata as a lead until its compatibility is verified.

Trace prerelease or dev requirements to the consuming root or transitive constraint. Check branch aliases, repository priority, root `minimum-stability`, per-package stability flags and `prefer-stable`. `prefer-stable` is a preference among eligible candidates. Keep the project's stability and security policy intact. If no acceptable release is eligible, report the constraint rather than relaxing it to make the solver pass.

## Simulate the proposed changes

1. Create a disposable copy with the current Composer files and the minimum inputs essential to dependency resolution. Preserve path repositories, their package metadata and relevant layout. Back absolute or relative repository paths with copies inside the isolated filesystem. Keep original files and site state inaccessible to the runner, and contain the working directory, vendor, scaffold targets, Composer home and cache. Exclude site secrets and database dumps. Verify symlink and mount boundaries before any command. If the needed repository or environment cannot be reproduced, report why.
2. For a prep phase, retain the Drupal 10 core constraints and stage only the proposed prep changes in the copy. Select the dry-run command in step 4 based on the prep phase's starting lockfile. If the Drupal 11 phase needs the prepared lock after a successful preview, generate it **only inside the copy** with the same command, replacing `--dry-run` with `--no-install`. Keep scripts and plugins disabled for that baseline. This writes the copy's lockfile and does not install packages or model a Drupal database update.
3. In the disposable copy, express the proposed Drupal 11 constraints directly in `composer.json`. Move existing coordinated core packages together, such as `drupal/core-recommended`, `drupal/core-composer-scaffold`, `drupal/core-project-message`, `drupal/core-dev`, or direct `drupal/core` as applicable. Keep the project's existing scaffold strategy. Set the intended exact core target in the proposal when testing a specific patch. Adjust other root constraints only with evidence. For a targeted solve, include all newly added or changed direct packages, including changed dev packages, in the allowlist. For removed root requirements, check whether a transitive dependency still requires the package.
4. Choose the preview based on the phase's starting lockfile. A prepared lock generated in the copy can serve as the starting lock for the Drupal 11 phase. Run the chosen command from the disposable copy.

   **With a usable lockfile**, run a targeted preview. Replace the example package list with the packages relevant to the phase.

   ```bash
   composer --no-plugins --no-scripts update \
     drupal/core-recommended drupal/core-composer-scaffold drupal/core-project-message \
     drupal/example --with-all-dependencies --dry-run --no-interaction
   ```

   **Without a usable lockfile**, leave any unusable lockfile out of the disposable copy and run a full preview with no package arguments. Composer requires a usable lockfile for a partial update.

   ```bash
   composer --no-plugins --no-scripts update --dry-run --no-interaction
   ```

5. Record the exit code, material operations, and decisive messages. Ensure the resulting core version matches the phase's intended version or constraint. For a locked solve, check for unexpected upgrades, removals, downgrades, and dev-package changes. For a fresh solve, report the selected versions and scope the verdict to the proposed manifest, repositories, and platform. Leave changes relative to the existing installation unverified unless supported by independent evidence. Preserve previously verified phase results and identify the lockfile each solve used, if any.
6. Use the plugin-free result for standard solving only. If the project relies on plugins that alter repositories, metadata, package selection or version constraints, mark it nonrepresentative. A separate dry run with scripts disabled may use an already-installed, explicitly allowed and reviewed plugin only inside an authorized isolated runner. Confirm the active plugin and version. A lock entry or `allow-plugins` setting alone does not load a plugin. Some plugins execute code even with scripts disabled, so keep their filesystem and credentials restricted. If the plugin is unavailable or isolation cannot be established, leave the representative solve unverified. Preserve real constraints and policy. Never add lenient exceptions, ignore platform requirements, or disable security blocking to make a solve pass.

## Interpret evidence

- **Resolves** requires a successful, sufficiently representative run for the stated exact target and package set. Include the runtime or modeled platform, and any expected limitations of the solver pass. A modeled pass does not establish that the deployed runtime meets those requirements.
- **Blocked** requires a demonstrated failure under the evaluated constraints. Name the conflicting requirements and what would need to change. A package removed from the target root can still be required transitively.
- **Unverified** covers a missing or failed check whose outcome cannot be inferred. Note when plugins, platform facts, repository access, or reproducibility prevent a representative result.

A dry run establishes dependency resolution in the evaluated mode. Check patches independently against the exact candidate source. For a known trusted patch, inspect paths and context or use a non-applying patch check in a disposable copy of that package. Account for strip depth, patch order and upstream changes. Record unavailable source or unclear tooling as a gap. A contrib package replacing an enabled core extension needs an explicit site-level plan that preserves data and configuration. Leave the deployment rehearsal to the project owner.

- [Composer CLI](https://getcomposer.org/doc/03-cli.md), [schema and stability settings](https://getcomposer.org/doc/04-schema.md), [plugins](https://getcomposer.org/doc/articles/plugins.md), [repository priorities](https://getcomposer.org/doc/articles/repository-priorities.md), [security configuration](https://getcomposer.org/doc/06-config.md)
- [DDEV commands](https://docs.ddev.com/en/stable/users/usage/commands/), [DDEV project settings](https://docs.ddev.com/en/stable/users/configuration/config/), [Drupal multisite](https://www.drupal.org/docs/getting-started/multisite-drupal), [Drush status fields for supplied evidence](https://www.drush.org/13.x/commands/core_status/)
- [Upgrade Status](https://www.drupal.org/project/upgrade_status), [Drupal 10 to 11 upgrade guide](https://www.drupal.org/docs/upgrading-drupal/upgrading-drupal/how-to-upgrade-from-drupal-10-to-drupal-11), [Drupal 11.0 release notes](https://www.drupal.org/project/drupal/releases/11.0.0), [database requirements](https://www.drupal.org/docs/getting-started/system-requirements/database-server-requirements), [Composer requirements](https://www.drupal.org/docs/getting-started/system-requirements/composer-requirements)
