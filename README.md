# Drupal Agent Skills

Three Codex skills for building custom modules, auditing Drupal extensions, and assessing Drupal 10 to 11 upgrades.

## Install in Codex

Run these commands with the Codex CLI. One plugin installation adds all three skills.

```bash
codex plugin marketplace add stingo-36/Drupal-Agent-Skills
codex plugin add drupal-ai-skills@drupal-ai
```

Open your Drupal project in Codex and start a chat. Type `$` to select a skill, or use one of the prompts below. If the skills do not appear, restart Codex. [Codex CLI plugin commands](https://learn.chatgpt.com/docs/cli/reference#codex-plugin)

## Use the skills

| Skill | What it does | Example prompt |
| --- | --- | --- |
| [Drupal Custom Module](plugins/drupal-ai-skills/skills/drupal-custom-module/SKILL.md) | Builds a custom module for Drupal 10 and 11 using Drupal's standard layout and checks for deprecated APIs. | Use `$drupal-ai-skills:drupal-custom-module` to create a module that lets administrators update file upload limits in bulk. |
| [Drupal Sanity Check](plugins/drupal-ai-skills/skills/drupal-sanity-check/SKILL.md) | Audits custom modules and themes for broken functionality, compatibility issues, deprecated APIs, and unused-code candidates. | Use `$drupal-ai-skills:drupal-sanity-check` to audit `web/modules/custom/my_module` for Drupal 10 and 11 compatibility. |
| [Drupal 11 Check](plugins/drupal-ai-skills/skills/drupal-11-check/SKILL.md) | Finds upgrade blockers and dry-runs the proposed Composer changes in a disposable copy. | Use `$drupal-ai-skills:drupal-11-check` to assess this Drupal 10 project and verify the proposed Drupal 11 dependency changes. |

**Drupal Custom Module** asks for missing requirements, offers selectable responses when the client supports them, and presents a folder tree and per-file plan. It waits for explicit approval before creating or editing module files.

**Drupal Sanity Check** reports findings and their evidence. Request implementation separately when you want fixes applied.

**Drupal 11 Check** uses a targeted dry run with a usable starting lockfile and a full dry run when the lockfile is missing, stale, or invalid. Its report identifies what Composer resolved and what still needs site-level verification.
