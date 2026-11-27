# Drupal Agent Skills

Three skills for building custom Drupal modules, auditing extensions, and assessing Drupal 10 to 11 upgrades. Use them in Codex, Claude Code, Google Antigravity, or Cursor.

## Install and open a skill

For Claude Code, Google Antigravity, and Cursor, run the `npx` command for your tool from the root of your Drupal project. These commands require Node.js and npm.

### Codex

Run these commands with the Codex CLI to install all three skills as one plugin.

```bash
codex plugin marketplace add stingo-36/Drupal-Agent-Skills
codex plugin add drupal-ai-skills@drupal-ai
```

Open your Drupal project in Codex and start a chat. Type `$` and select a skill from the Drupal Agent Skills plugin. For example, use `$drupal-ai-skills:drupal-custom-module`. If the skills do not appear, restart Codex. [Codex CLI plugin commands](https://learn.chatgpt.com/docs/cli/reference#codex-plugin)

### Claude Code

```bash
npx skills@latest add stingo-36/Drupal-Agent-Skills --agent claude-code --skill '*' --copy
```

This copies all three skills into `.claude/skills/`. Open Claude Code in the project and start a prompt with the skill name, such as `/drupal-custom-module`. [Claude Code skills](https://code.claude.com/docs/en/skills)

### Google Antigravity

```bash
npx skills@latest add stingo-36/Drupal-Agent-Skills --agent antigravity --skill '*' --copy
```

This copies all three skills into `.agents/skills/`. Open the project as an Antigravity workspace and type a command such as `/drupal-custom-module` in chat. [Antigravity skills](https://antigravity.google/docs/skills)

### Cursor

```bash
npx skills@latest add stingo-36/Drupal-Agent-Skills --agent cursor --skill '*' --copy
```

This copies all three skills into `.agents/skills/`. Open the project in Cursor, then type `/` in Agent chat and select a skill. To see the installed skills, open **Customize → Skills**. [Cursor Agent Skills](https://cursor.com/docs/skills)

## Use the skills

| Skill | What it does | Example prompt |
| --- | --- | --- |
| [Drupal Custom Module](plugins/drupal-ai-skills/skills/drupal-custom-module/SKILL.md) | Builds a custom module for Drupal 10 and 11 using Drupal's standard layout and checks for deprecated APIs. | Create a module that lets administrators update file upload limits in bulk. |
| [Drupal Sanity Check](plugins/drupal-ai-skills/skills/drupal-sanity-check/SKILL.md) | Audits custom modules and themes for broken functionality, compatibility issues, deprecated APIs, and unused-code candidates. | Audit `web/modules/custom/my_module` for Drupal 10 and 11 compatibility. |
| [Drupal 11 Check](plugins/drupal-ai-skills/skills/drupal-11-check/SKILL.md) | Finds upgrade blockers and dry-runs the proposed Composer changes in a disposable copy. | Assess this Drupal 10 project and verify the proposed Drupal 11 dependency changes. |

**Drupal Custom Module** asks for missing requirements, offers selectable responses when the client supports them, and presents a folder tree and per-file plan. It waits for explicit approval before creating or editing module files.

**Drupal Sanity Check** reports findings and their evidence. Request implementation separately when you want fixes applied.

**Drupal 11 Check** uses a targeted dry run with a usable starting lockfile and a full dry run when the lockfile is missing, stale, or invalid. Its report identifies what Composer resolved and what still needs site-level verification.
