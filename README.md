# Drupal Agent Skills

| Skill | Use it for |
| --- | --- |
| [Drupal Custom Module](plugins/drupal-ai-skills/skills/drupal-custom-module/SKILL.md) | Create custom Drupal modules using Drupal's standard layout and APIs. Approve the file plan before implementation. |
| [Drupal Sanity Check](plugins/drupal-ai-skills/skills/drupal-sanity-check/SKILL.md) | Check existing custom modules and themes for Drupal coding standards, unused code, and broken code. |
| [Drupal 11 Check](plugins/drupal-ai-skills/skills/drupal-11-check/SKILL.md) | Replace deprecated PHP functions and class methods and fix other Drupal 11 compatibility issues in custom modules and themes. Verify features and UI. Database updates are out of scope. |

For a compatibility repair, try “Use Drupal 11 Check to make `my_module` and `my_theme` work on Drupal 11. Preserve their features and UI.” An explicit site-wide readiness request uses the same skill's read-only assessment procedure.

## Install

### Codex

Register this checkout as a local marketplace and install the bundled plugin.

```bash
codex plugin marketplace add /path/to/Drupal-Agent-Skills
codex plugin add drupal-ai-skills@drupal-ai
```

In a new Codex session for the Drupal project, type `$` and select a skill such as `$drupal-ai-skills:drupal-custom-module`. You can also copy the individual skill folders into the Drupal project's `.agents/skills/` and use the unqualified skill name. The local marketplace install and both discovery paths were verified with the Codex CLI version in [the test report](TEST_REPORT.md). [Codex CLI reference](https://learn.chatgpt.com/docs/cli/reference#codex-plugin)

### Claude Code, Cursor and Google Antigravity

Copy each required folder from `plugins/drupal-ai-skills/skills/` into the client directory below in the Drupal project. Copy the complete skill folder so the relative references and assets remain available. Start a fresh project session and use the client's skill picker or slash command when available.

| Client | Project directory | Verification |
| --- | --- | --- |
| Claude Code | `.claude/skills/` | Native CLI found all three project skill commands. Activation requires a signed-in session. |
| Cursor | `.cursor/skills/` | Standalone CLI launch verified. Discovery and triggering are unverified. |
| Google Antigravity | `.agents/skills/` | Standalone CLI launch verified. Discovery and triggering are unverified. |

[Claude Code skills](https://code.claude.com/docs/en/skills) · [Cursor 2.4 skills](https://cursor.com/changelog/2-4) · [Google Antigravity skills](https://antigravity.google/docs/skills)

## Development and evaluation

- [Testing and evaluation](TESTING.md)
- [Audit findings and changes](AUDIT_REPORT.md)
- [Observed test results and release status](TEST_REPORT.md)
- [Follow-up quality review and before/after ratings](QUALITY_REPORT.md)
- [Changelog](CHANGELOG.md)
