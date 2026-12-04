# claude-wrapped-local

A Claude Code skill that builds a "Wrapped" year in review of your Claude Code usage: prompts, sessions, tokens, active days, longest streak, busiest hour and weekday, top projects, tools and models, plus an archetype.

Everything runs locally. The script reads `~/.claude/projects/**/*.jsonl` (or `$CLAUDE_CONFIG_DIR/projects`), uses only the Python standard library, makes no network calls and writes one self-contained HTML file.

## Install

```bash
git clone https://github.com/gpilatti/claude-wrapped-local ~/.claude/skills/claude-wrapped-local
```

Then ask Claude Code for "my Claude wrapped". Or run it directly:

```bash
python3 -I ~/.claude/skills/claude-wrapped-local/wrapped.py 2026 --out wrapped.html
```

Use `--anon` before sharing the page: it replaces project names with "project 1, 2, ...".

## Test

```bash
python3 test_wrapped.py
```

## License

MIT
