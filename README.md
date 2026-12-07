# Drupal Agent Skills

| Skill | Use it for |
| --- | --- |
| [Drupal Custom Module](plugins/drupal-ai-skills/skills/drupal-custom-module/SKILL.md) | Create custom Drupal modules using Drupal's standard layout and APIs. Approve the file plan before implementation. |
| [Drupal Sanity Check](plugins/drupal-ai-skills/skills/drupal-sanity-check/SKILL.md) | Check existing custom modules and themes for Drupal coding standards, unused code, and broken code. |
| [Drupal 11 Check](plugins/drupal-ai-skills/skills/drupal-11-check/SKILL.md) | Replace deprecated PHP functions and class methods and fix other Drupal 11 compatibility issues in custom modules and themes. Verify features and UI. Database updates are out of scope. |

For a compatibility repair, try “Use Drupal 11 Check to make `my_module` and `my_theme` work on Drupal 11. Preserve their features and UI.” An explicit site-wide readiness request uses the same skill's read-only assessment procedure.

## Install

### Quick install with the Skills CLI

With Node.js 22.20 or later, run this from your Drupal project root.

```bash
npx skills add stingo-36/Drupal-Agent-Skills
```

Use `--agent` to choose a client explicitly. For Claude Code or Cursor, run the matching command.

```bash
# Claude Code
npx skills add stingo-36/Drupal-Agent-Skills --agent claude-code

# Cursor
npx skills add stingo-36/Drupal-Agent-Skills --agent cursor
```

The installer defaults to the current project. Add `--global` to install for your user account across projects, or `--skill drupal-sanity-check` to select just that skill. [Skills CLI documentation](https://github.com/vercel-labs/skills#install-a-skill)

### Manual install for Claude Code, Cursor, and other agents

Clone this repository from a directory where you keep your tools.

```bash
git clone https://github.com/stingo-36/Drupal-Agent-Skills.git
```

Set `skill_source` to the absolute path to that checkout, then run the commands from your Drupal project root. The example installs all three skills for Claude Code. Set `skill_target` to the directory in the table for your client.

```bash
cd /path/to/your-drupal-project
skill_source='/path/to/Drupal-Agent-Skills/plugins/drupal-ai-skills/skills'
skill_target='.claude/skills'
mkdir -p "$skill_target"
cp -R "$skill_source"/drupal-* "$skill_target/"
```

| Client | Set `skill_target` to | Try it in a new project session |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills` | Run `/drupal-sanity-check`. |
| [Cursor](https://cursor.com/changelog/2-4) | `.cursor/skills` | In Agent chat, type `/` and select `drupal-sanity-check`. |
| [Google Antigravity](https://antigravity.google/docs/skills) | `.agents/skills` | Run `/drupal-sanity-check`. |
| [Codex](https://developers.openai.com/codex/skills) | `.agents/skills` | Type `$` and select `drupal-sanity-check`. |
| [GitHub Copilot in VS Code](https://code.visualstudio.com/docs/agent-customization/agent-skills) | `.github/skills` | In Copilot Chat, type `/` and select `drupal-sanity-check`. |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) | `.gemini/skills` | Run `/skills list`, then ask Gemini to use `drupal-sanity-check`. |
| [OpenCode](https://opencode.ai/docs/skills/) | `.opencode/skills` | Ask OpenCode to use `drupal-sanity-check`. |

For a single skill, replace `drupal-*` with its folder name, such as `drupal-sanity-check`. Copy the entire folder to keep its references and assets alongside `SKILL.md`.

Claude Code CLI discovery was verified for all three skills. Cursor and Antigravity CLI launches were verified. Skill discovery and activation in those clients and in Copilot, Gemini CLI, and OpenCode still need testing. See [Testing and evaluation](TESTING.md).

### Codex plugin

Clone the repository as shown above, then register that checkout as a local marketplace and install the bundled plugin.

```bash
codex plugin marketplace add /path/to/Drupal-Agent-Skills
codex plugin add drupal-ai-skills@drupal-ai
```

In a new Codex session for the Drupal project, type `$` and select a skill such as `$drupal-ai-skills:drupal-custom-module`. The local marketplace install and discovery from both the plugin and `.agents/skills` were verified with Codex CLI `0.173.0-alpha.4.1`. [Codex CLI reference](https://learn.chatgpt.com/docs/cli/reference#codex-plugin)

## Development and evaluation

- [Testing and evaluation](TESTING.md)
- [Changelog](CHANGELOG.md)
