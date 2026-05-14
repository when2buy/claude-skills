# Claude Code Skills

Reusable skills for Claude Code — drop into `~/.claude/skills/` or install via `/mcp-manage`.

## Available Skills

| Skill | Description |
|-------|-------------|
| [gpt-image](./gpt-image/) | Image generation pipeline — Codex CLI (free), OpenAI API, batch parallel |

## Installation

```bash
# Clone into your skills directory
git clone https://github.com/when2buy/claude-skills.git ~/.claude/skills/claude-skills

# Or symlink individual skills
ln -s ~/.claude/skills/claude-skills/gpt-image ~/.claude/skills/gpt-image
```

## Adding a New Skill

1. Create a directory: `skill-name/`
2. Add `SKILL.md` (Claude reads this for instructions)
3. Add scripts/code
4. Add entry to this README

## License

MIT
