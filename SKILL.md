---
name: claude-wrapped-local
description: Generate a "Claude Code Wrapped" year-in-review (tokens, sessions, streaks, busiest hours, top projects, tools, models, archetype) from the local ~/.claude transcripts, as a self-contained HTML file on disk. Nothing is uploaded or downloaded. Use when the user asks for their Claude wrapped, year in review, usage recap or Claude Code stats.
---

# Claude Wrapped (local only)

1. Run the bundled script. Pass a year if the user named one; default is the current year.

   ```bash
   python3 -I "<this skill's folder>/wrapped.py" [YEAR] [--out PATH]
   ```

   It reads `~/.claude/projects/**/*.jsonl` (or `$CLAUDE_CONFIG_DIR/projects`), uses only the Python standard library, makes no network calls, and writes one HTML file with no external assets (default `~/claude-wrapped-YEAR.html`). It prints the path and a JSON summary.

2. Give the user the file path and a 3 to 5 line recap from the JSON summary.

3. Do not send the stats, the HTML or project names to any web service, artifact, gist or connector unless the user explicitly asks. Project names can reveal client work; if the user wants to share the page, point out that `--anon` replaces project names with "project 1, 2, ...".
