"""Claude Code Wrapped, local only: reads ~/.claude transcripts, writes one offline HTML file. Stdlib only, no network."""
import argparse, collections, datetime as dt, glob, html, json, os, sys

def load(root, year):
    msgs, seen = [], set()
    for path in glob.glob(os.path.join(root, "**", "*.jsonl"), recursive=True):
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                try:
                    d = json.loads(line)
                    ts = dt.datetime.fromisoformat(d["timestamp"].replace("Z", "+00:00")).astimezone()
                except (ValueError, KeyError, TypeError, AttributeError):
                    continue
                if ts.year != year or d.get("type") not in ("user", "assistant"):
                    continue
                m = d.get("message") or {}
                if d["type"] == "assistant":
                    mid = m.get("id") or d.get("uuid")
                    if mid in seen:  # streamed chunks repeat the same message id and usage
                        continue
                    seen.add(mid)
                elif not isinstance(m.get("content"), str):  # tool results, not human prompts
                    continue
                msgs.append((ts, d, m))
    return msgs

def stats(msgs, anon=False):
    s = {"prompts": 0, "replies": 0, "tokens": collections.Counter(), "models": collections.Counter(),
         "tools": collections.Counter(), "projects": collections.Counter(), "hours": collections.Counter(),
         "weekdays": collections.Counter(), "days": collections.Counter(), "sessions": set()}
    for ts, d, m in msgs:
        s["sessions"].add(d.get("sessionId"))
        s["days"][ts.date()] += 1
        if d["type"] == "user":
            s["prompts"] += 1
            s["hours"][ts.hour] += 1
            s["weekdays"][ts.strftime("%A")] += 1
            s["projects"][os.path.basename((d.get("cwd") or "?").rstrip("/")) or "/"] += 1
        else:
            s["replies"] += 1
            u = m.get("usage") or {}
            for k in ("input_tokens", "output_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"):
                s["tokens"][k] += u.get(k) or 0
            if m.get("model") and not m["model"].startswith("<"):
                s["models"][m["model"]] += 1
            for c in m.get("content") or []:
                if isinstance(c, dict) and c.get("type") == "tool_use":
                    s["tools"][c.get("name", "?")] += 1
    days = sorted(s["days"])
    best = cur = 0
    for i, day in enumerate(days):
        cur = cur + 1 if i and (day - days[i - 1]).days == 1 else 1
        best = max(best, cur)
    projects = s["projects"].most_common(5)
    if anon:
        projects = [(f"project {i + 1}", n) for i, (_, n) in enumerate(projects)]
    night = sum(n for h, n in s["hours"].items() if h >= 22 or h < 5)
    weekend = s["weekdays"]["Saturday"] + s["weekdays"]["Sunday"]
    p = s["prompts"] or 1
    archetype = ("Night Owl" if night / p > 0.25 else "Weekend Warrior" if weekend / p > 0.3
                 else "Streak Master" if best >= 14 else "Empire Builder" if len(s["projects"]) >= 10
                 else "Dedicated Dev")
    return {"prompts": s["prompts"], "replies": s["replies"], "sessions": len(s["sessions"]),
            "active_days": len(days), "longest_streak": best, "tokens": dict(s["tokens"]),
            "total_tokens": sum(s["tokens"].values()),
            "busiest_hour": s["hours"].most_common(1)[0][0] if s["hours"] else None,
            "busiest_weekday": s["weekdays"].most_common(1)[0][0] if s["weekdays"] else None,
            "top_projects": projects, "top_tools": s["tools"].most_common(5),
            "models": s["models"].most_common(), "archetype": archetype,
            "per_day": {str(k): v for k, v in s["days"].items()}}

def render(st, year):
    e = lambda x: html.escape(str(x))
    fmt = lambda n: f"{n:,}".replace(",", " ")
    peak = max(st["per_day"].values(), default=1)
    cells, day = [], dt.date(year, 1, 1)
    cells += ['<i></i>'] * day.weekday()
    while day.year == year:
        n = st["per_day"].get(str(day), 0)
        cells.append(f'<i title="{day}: {n}" style="opacity:{0.08 + 0.92 * n / peak:.2f}"></i>')
        day += dt.timedelta(days=1)
    lst = lambda rows: "".join(f"<li><span>{e(k)}</span><b>{fmt(v)}</b></li>" for k, v in rows) or "<li>none</li>"
    hour = "n/a" if st["busiest_hour"] is None else f'{st["busiest_hour"]:02d}:00'
    cards = [("Prompts you wrote", fmt(st["prompts"])), ("Sessions", fmt(st["sessions"])),
             ("Tokens processed", fmt(st["total_tokens"])), ("Active days", fmt(st["active_days"])),
             ("Longest streak", f'{st["longest_streak"]} days'), ("Busiest hour", hour),
             ("Favourite day", e(st["busiest_weekday"] or "n/a")), ("Output tokens", fmt(st["tokens"].get("output_tokens", 0)))]
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Claude Code Wrapped {year}</title>
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<style>body{{font:16px system-ui,sans-serif;background:#141413;color:#faf9f5;max-width:900px;margin:auto;padding:2rem}}
h1{{font-size:2.5rem;margin:0}}.a{{color:#d97757;font-size:1.6rem}}.g{{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:1rem;margin:2rem 0}}
.c{{background:#262624;border-radius:12px;padding:1rem}}.c small{{color:#b0aea5}}.c div{{font-size:1.7rem;font-weight:700}}
.h{{display:grid;grid-auto-flow:column;grid-template-rows:repeat(7,11px);gap:3px;overflow-x:auto}}.h i{{width:11px;height:11px;background:#d97757;border-radius:2px;opacity:0}}
ul{{list-style:none;padding:0}}li{{display:flex;justify-content:space-between;border-bottom:1px solid #333;padding:.3rem 0}}</style></head><body>
<h1>Claude Code Wrapped {year}</h1><p class="a">You are a {e(st["archetype"])}</p>
<div class="g">{"".join(f'<div class="c"><small>{k}</small><div>{v}</div></div>' for k, v in cards)}</div>
<h2>Activity</h2><div class="h">{"".join(cells)}</div>
<div class="g"><div class="c"><h3>Top projects</h3><ul>{lst(st["top_projects"])}</ul></div>
<div class="c"><h3>Top tools</h3><ul>{lst(st["top_tools"])}</ul></div>
<div class="c"><h3>Models</h3><ul>{lst(st["models"])}</ul></div></div>
<p><small>Generated locally from ~/.claude. No data left this machine.</small></p></body></html>"""

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("year", nargs="?", type=int, default=dt.date.today().year)
    ap.add_argument("--out")
    ap.add_argument("--anon", action="store_true", help="hide project names")
    a = ap.parse_args()
    root = os.path.join(os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude"), "projects")
    if not os.path.isdir(root):
        sys.exit(f"No transcripts found at {root}")
    st = stats(load(root, a.year), a.anon)
    out = a.out or os.path.expanduser(f"~/claude-wrapped-{a.year}.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(render(st, a.year))
    print(out)
    print(json.dumps({k: v for k, v in st.items() if k != "per_day"}, indent=1, default=str))

if __name__ == "__main__":
    main()
