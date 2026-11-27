# Composer verification for Drupal 10 to 11

## Baseline and inputs

- Use the project's established Composer runner when available. A DDEV, container, or CI command can use different PHP or extension versions from the host shell. Record the runner, Composer version, PHP version, declared platform overrides, and the target runtime evidence.
- For projects below Drupal 10.3, plan an update to a suitable supported Drupal 10 release first so the prerequisite core database updates can be applied. Consult the [Drupal 10 to 11 upgrade guide](https://www.drupal.org/docs/upgrading-drupal/upgrading-drupal/how-to-upgrade-from-drupal-10-to-drupal-11) and the linked runtime requirements. Review enabled core extensions that moved to contrib, especially when they still provide site functionality.
- Inspect root requirements, `require-dev`, `conflict`, `replace`, `repositories`, `minimum-stability`, `config.platform`, platform requirements in the lockfile, relevant patches, and any workflow-specific Composer flags. Read only relevant inputs and avoid printing inline authentication.
- Check whether the starting lockfile is readable and matches the starting `composer.json` before staging changes for the phase. A missing, invalid, or already out-of-sync lockfile cannot establish a locked baseline. The expected mismatch after staging proposed constraints does not invalidate a previously usable baseline.
- Keep runtime and Composer platform checks distinct. `composer check-platform-reqs --lock` checks the real PHP and extensions against the current lockfile and ignores `config.platform`. Running it against a Drupal 10 lock does not verify a Drupal 11 candidate. For a target solve, use the target runtime where possible. If modeling a platform, use only observed or declared values and identify the model's limits. Do not make a passing result by ignoring required platform packages.

## Explain the current constraints

With a usable starting lockfile, run this command, substituting the exact target for `<11.x.y>`. Without one, use the root constraints and package metadata to explain known conflicts and report the locked dependency chain as unverified.

```bash
composer --no-plugins --no-scripts prohibits --locked --tree drupal/core '<11.x.y>'
```

The current root constraint and already-locked versions can appear in this tree. Explain which root packages need to change together and which transitive requirements actually conflict. Exclude a root constraint intentionally replaced in the proposal from the list of remaining blockers. Validate that candidate releases support the selected target and the target PHP platform. Verify actual dependency ranges and branch stability. Latest, supported, and installable are distinct findings.

## Simulate the proposed changes

1. Create a disposable copy with the current Composer files and any project files essential to dependency resolution. Preserve path repositories and their package sources, relevant version metadata, and the project layout. Confirm that symlinks, bind mounts, and the runner's working directory will keep writes inside the copy. Where necessary, use the project's isolated runner and a normal authorized credential mechanism for private package metadata. If the needed repository or environment cannot be reproduced, report why.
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
6. Use the plugin-free result for standard dependency solving only. Check for project plugins that alter package metadata, repository behavior, package selection, or version constraints. If a trusted project-specific plugin mode is required and can be run with authorization in an isolated copy, verify that the solver-affecting plugin is already installed, permitted, and active when Composer starts in the isolated runner. A lockfile entry or an allow-plugins setting alone does not load a plugin. Record the plugin version and mode. Otherwise leave the representative solve unverified. Syntax, repository connectivity, authentication, and unavailable tooling can all prevent a solve and are distinct from dependency conflicts. Preserve real constraints in the simulation. Avoid adding lenient exceptions or bypassing package or security constraints merely to get a passing result.

## Interpret evidence

- **Resolves** requires a successful, sufficiently representative run for the stated exact target and package set. Include the runtime or modeled platform, and any expected limitations of the solver pass. A modeled pass does not establish that the deployed runtime meets those requirements.
- **Blocked** requires a demonstrated failure under the evaluated constraints. Name the conflicting requirements and what would need to change. A package removed from the target root can still be required transitively.
- **Unverified** covers a missing or failed check whose outcome cannot be inferred. Note when plugins, platform facts, repository access, or reproducibility prevent a representative result.

A dry run does not apply patches, run the scaffold/build, apply Drupal database updates, import configuration, or exercise site features. Check patch applicability and deprecated custom APIs independently to the extent evidence allows. An enabled module slated for removal needs a site-level decision before removing the Composer package. Recommend testing the actual build and database update on staging using the project's deployment process.

References: [Composer CLI documentation](https://getcomposer.org/doc/03-cli.md), [Upgrade Status](https://www.drupal.org/project/upgrade_status), [Drupal upgrade guide](https://www.drupal.org/docs/upgrading-drupal/upgrading-drupal/how-to-upgrade-from-drupal-10-to-drupal-11).
