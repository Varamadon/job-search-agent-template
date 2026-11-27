#!/usr/bin/env python3
"""Build the job-search dashboard (several linked HTML pages) from the repo's files.

Usage: python3 -I scripts/dashboard.py [--out log/dashboard.html]

`--out` is the front page (overview). The other pages go into a `dash/` folder next to it:
  dash/processes.html       live processes, funnel, conversion rates by channel, queue, closed
  dash/<job_id>.html        one page per process (anything past `shortlisted`)
  dash/companies.html       ranked watchlist
  dash/coding.html          coding practice progress
  dash/system-design.html   system-design (and behavioural) practice progress
Stdlib only, no network. Re-run any time; the post-commit and post-merge hooks do it after every commit / pull.
Settings (targets, dates, weights) come from config.toml via scripts/config.py.

  --serve   serve the dashboard on localhost:<port> (config.toml [dashboard] port) and rebuild it whenever
            a repo file changed: a "server" for people without one. Localhost only unless you pass --host.
"""
import argparse
import datetime as dt
import html
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402  (scripts/config.py)

ROOT = Path(__file__).resolve().parent.parent
TODAY = dt.date.today()
CFG = config.load()
TITLE = config.get(CFG, "dashboard.title") or "Job search"
OFFER_TARGET = config.date(config.get(CFG, "search.offer_target"))      # playbook §1; None = no deadline
A_TIER_START = config.date(config.get(CFG, "search.top_tier_start"))    # playbook §3a; None = no date
PRACTICE_START = config.date(config.get(CFG, "practice.start"))         # None = from the first logged session
SD_PER_WEEK = int(config.get(CFG, "practice.system_design_per_week") or 0)
LC_PER_WEEK = config.coding_target(CFG, TODAY)
TARGETS = {k: int(config.get(CFG, f"targets.{k}") or 0) for k in ("screen", "technical", "final")}  # playbook §2
WEIGHTS = config.get(CFG, "watchlist.weights")
APPLY_NEXT = config.get(CFG, "watchlist.apply_next")
FORMULA = " + ".join(f"{WEIGHTS.get(k, 1)}·{k}" for k in ("want", "fit", "loc", "stab"))
LIVE = {"interviewing", "applied", "offer"}
CLOSED = {"rejected", "withdrawn", "archived"}
PRE = {"found", "shortlisted"}
STAGES = ["applied", "screen", "technical", "final", "offer"]
CHANNELS = [  # (key, label, tracker channel values)
    ("all", "All", None),
    ("cold", "Cold", {"cold"}),
    ("warm", "Warm (referral + outreach)", {"referral", "outreach"}),
    ("recruiter", "Inbound recruiter", {"recruiter-in"}),
]
# Common interview coding patterns, for the coverage table (keyword match on the log's Pattern column).
LC_PATTERNS = [
    ("Arrays & hashing", r"hash|array"), ("Two pointers", r"two pointer"), ("Sliding window", r"sliding"),
    ("Prefix sums", r"prefix"), ("Stack / monotonic stack", r"stack"), ("Binary search", r"binary search"),
    ("Linked list", r"linked"), ("Trees (DFS/BFS)", r"tree"), ("Heap / top-K", r"heap|top-k|priority"),
    ("Intervals", r"interval"), ("Graphs (BFS/DFS)", r"graph|bfs|dfs|grid"), ("Topological sort", r"topolog"),
    ("Union-find", r"union"), ("Backtracking", r"backtrack"), ("Tries", r"trie"),
    ("1-D DP", r"\bdp\b|dynamic"), ("2-D DP", r"2-d dp|2d dp|grid dp"), ("Greedy", r"greedy"),
    ("Bit manipulation", r"\bbit"), ("Design (LRU etc.)", r"design|lru"),
]


# ---------- parsing ----------

def table(path, first_col, after=None):
    """Parse the first Markdown table whose header starts with `first_col` (optionally after a heading match)."""
    rows, header = [], None
    if not path.exists():
        return rows
    text = path.read_text(encoding="utf-8")
    if after:
        m = re.search(after, text, re.M)
        text = text[m.end():] if m else ""
    for line in text.splitlines():
        if not line.startswith("|"):
            if header:
                break
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if header is None:
            if cells and cells[0] == first_col:
                header = cells
            continue
        if set(line.replace("|", "").strip()) <= {"-", " "}:
            continue
        rows.append(dict(zip(header, cells + [""] * (len(header) - len(cells)))))
    return rows


def frontmatter(text):
    m = re.match(r"---\n(.*?)\n---\n?", text, re.S)
    if not m:
        return {}, text
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            meta[k.strip()] = v.split(" #")[0].strip()
    return meta, text[m.end():]


def days(d):
    return (d - TODAY).days


def ago(d):
    n = -days(d)
    return "today" if n == 0 else "yesterday" if n == 1 else f"{n} days ago"


def parse_date(s):
    try:
        return dt.date.fromisoformat((s or "")[:10])
    except ValueError:
        return None


def esc(s):
    return html.escape(str(s))


def norm(name):
    """Company key for matching tracker rows to watchlist rows: 'Acme (Acme Corp)' -> 'acme'."""
    return re.sub(r"[^a-z0-9]", "", name.split("(")[0].lower())


def stage_idx(r):
    s = r.get("stage", "")
    return STAGES.index(s) if s in STAGES else -1


def channel(r):
    c = (r.get("channel") or "").strip()
    return c.rstrip("?"), c.endswith("?")


# ---------- tiny Markdown renderer (job files, notes) ----------

def inline(s):
    s = esc(s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"\[\[(TODO.*?)\]\]", r'<span class="todo">\1</span>', s)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2" target="_blank" rel="noopener">\1</a>', s)
    s = re.sub(r'(?<![="\'>])(https?://[^\s<)]+)', r'<a href="\1" target="_blank" rel="noopener">\1</a>', s)
    return s


def md(text):
    out, para, lst, tbl = [], [], None, []

    def flush():
        nonlocal para, lst, tbl
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
            para = []
        if lst:
            out.append(f"<{lst[0]}>" + "".join(f"<li>{inline(i)}</li>" for i in lst[1]) + f"</{lst[0]}>")
            lst = None
        if tbl:
            rows = [[c.strip() for c in l.strip().strip("|").split("|")] for l in tbl
                    if not set(l.replace("|", "").strip()) <= {"-", " ", ":"}]
            if rows:
                h = "".join(f"<th>{inline(c)}</th>" for c in rows[0])
                b = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows[1:])
                out.append(f'<div class="tablewrap"><table><tr>{h}</tr>{b}</table></div>')
            tbl = []

    for line in re.sub(r"<!--.*?-->", "", text, flags=re.S).splitlines():
        s = line.rstrip()
        if not s.strip():
            flush()
            continue
        if s.startswith("|"):
            if not tbl:
                flush()
            tbl.append(s)
            continue
        if tbl:
            flush()
        m = re.match(r"(#{1,6})\s+(.*)", s)
        if m:
            flush()
            lvl = min(6, len(m.group(1)) + 1)
            out.append(f"<h{lvl} class='md'>{inline(m.group(2))}</h{lvl}>")
            continue
        m = re.match(r"\s*([-*]|\d+\.)\s+(.*)", s)
        if m:
            kind = "ol" if m.group(1)[0].isdigit() else "ul"
            if para:
                flush()
            if lst and lst[0] == kind and not s.startswith("  "):
                lst[1].append(m.group(2))
            elif lst and s.startswith("  "):
                lst[1].append(m.group(2))
            else:
                flush()
                lst = (kind, [m.group(2)])
            continue
        if s.startswith(">"):
            flush()
            out.append(f"<p class='muted'>{inline(s.lstrip('> '))}</p>")
            continue
        if lst:
            lst[1][-1] += " " + s.strip()
            continue
        para.append(s.strip())
    flush()
    return "\n".join(out)


# ---------- shared page chrome ----------

CSS = """
:root { --bg:#f7f7f5; --card:#fff; --text:#1d1d1f; --muted:#6b6b70; --line:#e4e4e0; --ok:#2f7d4f; --low:#c2662d; --accent:#3b5bdb; --stale:#fff4e5; --todo:#fde7e7; }
@media (prefers-color-scheme: dark) { :root { --bg:#141416; --card:#1e1e22; --text:#ececef; --muted:#9a9aa3; --line:#2e2e34; --ok:#5fbf86; --low:#e69455; --accent:#7f97ff; --stale:#3a2a14; --todo:#4a2020; } }
* { box-sizing:border-box } body { margin:0; background:var(--bg); color:var(--text); font:14px/1.45 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif; }
nav { background:var(--card); border-bottom:1px solid var(--line); position:sticky; top:0; z-index:5 }
nav .in { max-width:1100px; margin:0 auto; padding:0 16px; display:flex; gap:4px; overflow-x:auto }
nav a { padding:11px 10px; color:var(--muted); white-space:nowrap; border-bottom:2px solid transparent }
nav a.on { color:var(--text); border-bottom-color:var(--accent); font-weight:600 } nav a:hover { text-decoration:none; color:var(--text) }
main { max-width:1100px; margin:0 auto; padding:20px 16px 48px; }
h1 { font-size:22px; margin:0 0 4px } h2 { font-size:15px; margin:0 0 12px; color:var(--muted); font-weight:600; text-transform:uppercase; letter-spacing:.04em }
h3.md,h4.md,h5.md { font-size:14px; margin:16px 0 6px } h2.md { font-size:15px; text-transform:none; letter-spacing:0; color:var(--text); margin-top:14px }
.sub { color:var(--muted); margin-bottom:18px }
.grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(240px,1fr)); gap:14px; margin-bottom:14px }
.card { background:var(--card); border:1px solid var(--line); border-radius:10px; padding:16px; margin-bottom:14px } .grid .card { margin-bottom:0 }
a.card { display:block; color:inherit } a.card:hover { text-decoration:none; border-color:var(--accent) }
.big { font-size:30px; font-weight:700; font-variant-numeric:tabular-nums } .muted { color:var(--muted) } .small { font-size:12px }
.metric { margin-bottom:12px } .mlabel { color:var(--muted) } .mval { font-size:20px; font-weight:700 } .mtgt { font-size:13px; color:var(--muted); font-weight:400 }
.track { height:8px; background:var(--line); border-radius:4px; overflow:hidden } .fill { height:100%; border-radius:4px } .fill.ok { background:var(--ok) } .fill.low { background:var(--low) }
.funnel { display:flex; gap:10px; align-items:flex-end; height:150px } .fstage { flex:1; text-align:center }
.fbar { background:var(--accent); border-radius:4px 4px 0 0; opacity:.85 } .fbar:hover { opacity:1 } .fnum { font-weight:700; margin-top:4px } .fname { color:var(--muted); font-size:12px }
.tablewrap { overflow-x:auto } table { width:100%; border-collapse:collapse; font-size:13px }
th,td { text-align:left; padding:6px 8px; border-bottom:1px solid var(--line); vertical-align:top } th { color:var(--muted); font-weight:600 }
tr.stale td { background:var(--stale) }
a { color:var(--accent); text-decoration:none } a:hover { text-decoration:underline }
td.nw { white-space:nowrap } td.num,th.num { text-align:right; font-variant-numeric:tabular-nums } td.co { font-weight:600; white-space:nowrap }
td.why { color:var(--muted); font-size:12px; min-width:220px } td.live { color:var(--ok); font-weight:600 } td.cool { color:var(--low) }
.tier { display:inline-block; min-width:22px; text-align:center; border-radius:6px; padding:0 6px; font-weight:700; font-size:12px; border:1px solid var(--line) }
.tier.tA { background:var(--accent); color:#fff; border-color:var(--accent) }
.filters { display:flex; flex-wrap:wrap; gap:6px; margin-bottom:10px; align-items:center }
.filters button { font:inherit; font-size:12px; padding:3px 10px; border-radius:14px; border:1px solid var(--line); background:var(--card); color:var(--text); cursor:pointer }
.filters button.on { background:var(--accent); color:#fff; border-color:var(--accent) }
.filters input { font:inherit; font-size:13px; padding:4px 10px; border-radius:14px; border:1px solid var(--line); background:var(--card); color:var(--text); min-width:180px }
th.sort { cursor:pointer; white-space:nowrap } ul { margin:0; padding-left:18px } li { margin-bottom:4px }
li.today { font-weight:600 } li.today::marker { color:var(--accent) }
.pill { display:inline-block; padding:1px 8px; border-radius:10px; border:1px solid var(--line); margin:2px 4px 2px 0; font-size:12px }
.pill.live { border-color:var(--ok); color:var(--ok) } .pill.closed { color:var(--muted) }
.rate { font-size:18px; font-weight:700; font-variant-numeric:tabular-nums } .rate.na { color:var(--muted); font-weight:400; font-size:14px }
.steps { display:flex; gap:0; margin:6px 0 4px } .step { flex:1; text-align:center; font-size:12px; color:var(--muted); position:relative; padding-top:18px }
.step:before { content:""; position:absolute; top:5px; left:0; right:0; height:3px; background:var(--line) } .step:first-child:before { left:50% } .step:last-child:before { right:50% }
.step:after { content:""; position:absolute; top:0; left:calc(50% - 6px); width:12px; height:12px; border-radius:50%; background:var(--card); border:2px solid var(--line) }
.step.done { color:var(--text) } .step.done:before, .step.done:after { background:var(--accent); border-color:var(--accent) }
.step.fail:after { background:var(--low); border-color:var(--low) }
.kv { display:grid; grid-template-columns:max-content 1fr; gap:4px 14px } .kv div:nth-child(odd) { color:var(--muted) }
.todo { background:var(--todo); border-radius:4px; padding:0 3px }
details { border-top:1px solid var(--line); padding:8px 0 } details:first-of-type { border-top:0 } summary { cursor:pointer; font-weight:600 }
.md-body p { margin:6px 0 } .md-body ul { margin:4px 0 8px }
.chart svg { width:100%; height:auto; display:block } .chart rect.b:hover { opacity:1 } .chart rect.b { opacity:.85 }
.chart text { fill:var(--muted); font-size:11px } .chart line { stroke:var(--line) }
code { font-size:12px; background:var(--bg); padding:0 3px; border-radius:3px }
"""

NAV = [("index", "Overview"), ("processes", "Processes"), ("companies", "Companies"),
       ("coding", "Coding"), ("system-design", "System design")]
ICON = ("data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><rect width='64' height='64' rx='14' "
        "fill='%232563eb'/><rect x='23' y='13' width='18' height='14' rx='4' fill='none' stroke='white' stroke-width='5'/>"
        "<rect x='10' y='22' width='44' height='30' rx='6' fill='white'/><rect x='10' y='33' width='44' height='4' fill='%232563eb'/></svg>")


class Site:
    def __init__(self, out):
        self.front = Path(out)
        # refresh.sh writes `index.html.tmp` and renames it: links must use the final name
        self.front_name = self.front.name[:-4] if self.front.name.endswith(".tmp") else self.front.name
        self.dir = self.front.parent / "dash"
        self.written = set()

    def href(self, page, from_sub):
        """Link to a page ('index', 'processes', or a job id) from the front page or from a dash/ page."""
        if page == "index":
            return ("../" if from_sub else "") + self.front_name
        return ("" if from_sub else "dash/") + page + ".html"

    def render(self, page, title, body, active=None, script=""):
        sub = page != "index"
        nav = "".join(f'<a href="{self.href(k, sub)}"{" class=on" if k == (active or page) else ""}>{v}</a>' for k, v in NAV)
        doc = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="refresh" content="60">
<link rel="icon" href="{ICON}">
<title>{esc(title)}</title><style>{CSS}</style></head><body>
<nav><div class="in">{nav}</div></nav><main>
{body}
<div class="muted small" style="margin-top:20px">Generated {TODAY.isoformat()} from the repo files by <code>scripts/dashboard.py</code>.</div>
</main>{script}</body></html>"""
        path = self.front if page == "index" else self.dir / f"{page}.html"
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(path.name + ".part")
        tmp.write_text(doc, encoding="utf-8")
        os.chmod(tmp, 0o644)
        os.replace(tmp, path)
        self.written.add(path.name)

    def cleanup(self):
        """Remove pages of processes that no longer get one (e.g. a job id was renamed)."""
        os.chmod(self.dir, 0o755)
        for f in self.dir.glob("*.html"):
            if f.name not in self.written:
                f.unlink()


# ---------- widgets ----------

def bar(value, target, label):
    pct = min(100, int(100 * value / target)) if target else 0
    cls = "ok" if value >= target else "low"
    return (f'<div class="metric"><div class="mlabel">{esc(label)}</div>'
            f'<div class="mval">{value}<span class="mtgt"> / {target}</span></div>'
            f'<div class="track"><div class="fill {cls}" style="width:{pct}%"></div></div></div>')


def link(url, text):
    return f'<a href="{esc(url)}" target="_blank" rel="noopener">{esc(text)}</a>'


def card(title, body, extra=""):
    return f'<div class="card"{extra}><h2>{title}</h2>{body}</div>'


def column_chart(points, height=140, label_every=1):
    """Single-series column chart: points = [(label, value, tooltip)]. Thin columns, rounded top, <title> tooltips."""
    if not points:
        return '<div class="muted">no data yet</div>'
    w, pad_b, n = 1000, 18, len(points)
    top = max(v for _, v, _ in points) or 1
    slot = w / n
    bw = max(2.0, min(28.0, slot * 0.6))
    parts = [f'<line x1="0" y1="{height}" x2="{w}" y2="{height}"/>']
    for i, (lab, v, tip) in enumerate(points):
        x = i * slot + (slot - bw) / 2
        h = (height - 14) * v / top
        if v:
            parts.append(f'<rect class="b" x="{x:.1f}" y="{height - h:.1f}" width="{bw:.1f}" height="{h:.1f}" rx="2" fill="var(--accent)">'
                         f'<title>{esc(tip)}</title></rect>')
            parts.append(f'<text x="{x + bw / 2:.1f}" y="{height - h - 3:.1f}" text-anchor="middle">{v}</text>')
        parts.append(f'<rect x="{i * slot:.1f}" y="0" width="{slot:.1f}" height="{height}" fill="transparent"><title>{esc(tip)}</title></rect>')
        if i % label_every == 0:
            parts.append(f'<text x="{x + bw / 2:.1f}" y="{height + 13}" text-anchor="middle">{esc(lab)}</text>')
    return f'<div class="chart"><svg viewBox="0 -4 {w} {height + pad_b + 4}" role="img">{"".join(parts)}</svg></div>'


# ---------- data ----------

def load():
    tracker = table(ROOT / "applications" / "tracker.md", "job_id")
    watch = [w for w in table(ROOT / "strategy" / "watchlist.md", "company") if not w.get("status", "").startswith("dropped")]
    sync_status(watch, tracker)
    pfile = ROOT / "profile" / "interview-practice.md"
    lc = table(pfile, "Date", after=r"^## Coding")
    sd = table(pfile, "Date", after=r"^## System design")
    beh = table(pfile, "Date", after=r"^## Behavioural")
    return tracker, watch, lc, sd, beh


def load_interviews():
    """Rows of applications/interviews.md (the interview schedule), with a parsed `_date`."""
    path = ROOT / "applications" / "interviews.md"
    rows = table(path, "date") if path.exists() else []
    for r in rows:
        r["_date"] = parse_date(r.get("date"))
    return [r for r in rows if r["_date"]]


def interviews_card(site, interviews, has_page, from_sub=False, hi=7):
    """Card with scheduled interviews from today to `hi` days ahead; today's are highlighted."""
    up = sorted((r for r in interviews if r.get("status", "scheduled") in ("scheduled", "")
                 and 0 <= days(r["_date"]) <= hi), key=lambda r: (r["_date"], r.get("time", "")))
    if not up:
        return ""
    items = ""
    for r in up:
        d = days(r["_date"])
        when = "<b>Today</b>" if d == 0 else "<b>Tomorrow</b>" if d == 1 else f"<b>{r['_date']:%a %d %b}</b>"
        jid = r.get("job_id", "")
        name = esc(r.get("company", ""))
        if jid in has_page:
            name = f'<a href="{site.href(jid, from_sub)}">{name}</a>'
        ref = r.get("refresher", "")
        ref_html = (f' · <span class="pill live">refresher ready</span>' if ref
                    else ' · <span class="pill closed">no refresher yet</span>' if d <= 2 else "")
        items += (f'<li{" class=today" if d == 0 else ""}>{when} {esc(r.get("time", ""))} — {name}: {esc(r.get("round") or r.get("stage", ""))}'
                  f'{ref_html}<div class="muted small">{esc(r.get("with", ""))} · {inline(r.get("format", ""))}</div></li>')
    return card("Upcoming interviews", f"<ul>{items}</ul>", ' style="border-left:4px solid var(--accent)"')


STATUS_RANK = {"applied": 1, "in-process": 2}


def sync_status(watch, tracker):
    """The tracker is the source of truth for applications: a live tracker row lifts the company's
    watchlist status (watch/deferred/cooldown -> applied -> in-process) so the two can't drift apart."""
    derived = {}
    for r in tracker:
        st = {"applied": "applied", "interviewing": "in-process", "offer": "in-process"}.get(r.get("status"))
        k = norm(r.get("company", ""))
        if st and STATUS_RANK[st] > STATUS_RANK.get(derived.get(k), 0):
            derived[k] = st
    for w in watch:
        st = derived.get(norm(w["company"]))
        cur = w.get("status", "").split()[0] if w.get("status") else ""
        if st and STATUS_RANK[st] > STATUS_RANK.get(cur, 0):
            w["status"] = st
            w["_synced"] = True


def events_from(tracker, lo=-3, hi=21):
    ev = []
    for r in tracker:
        if r.get("status") not in LIVE | {"shortlisted", "drafting", "ready"}:
            continue
        for d in re.findall(r"20\d\d-\d\d-\d\d", r.get("next_action", "")):
            dd = parse_date(d)
            if dd and lo <= days(dd) <= hi:
                ev.append((dd, r))
    ev.sort(key=lambda e: e[0])
    return ev


def conversion(tracker):
    """Per channel group and stage transition: passed / decided, plus how many are still waiting.
    passed = reached the next stage; failed = closed (rejected/archived) at this stage; waiting = live at this stage.
    Withdrawn rows count as passed up to where they stopped but never as a failure (candidate's choice)."""
    started = [r for r in tracker if stage_idx(r) >= 0 and r.get("status") not in PRE | {"skipped", "drafting", "ready"}]
    res = {}
    for key, _, vals in CHANNELS:
        rows = [r for r in started if vals is None or channel(r)[0] in vals]
        trans = []
        for i in range(len(STAGES) - 1):
            passed = sum(1 for r in rows if stage_idx(r) >= i + 1)
            failed = sum(1 for r in rows if stage_idx(r) == i and r.get("status") in {"rejected", "archived"})
            waiting = sum(1 for r in rows if stage_idx(r) == i and r.get("status") in LIVE)
            trans.append((passed, failed, waiting))
        res[key] = (rows, trans)
    unknown = [r for r in started if not channel(r)[0]]
    guessed = [r for r in started if channel(r)[1]]
    return res, unknown, guessed


def rate_cell(passed, failed, waiting):
    dec = passed + failed
    w = f'<div class="muted small">{waiting} waiting</div>' if waiting else ""
    if not dec:
        return f'<td><span class="rate na">—</span>{w}</td>'
    return f'<td title="{passed} passed of {dec} decided"><span class="rate">{round(100 * passed / dec)}%</span> <span class="muted">{passed}/{dec}</span>{w}</td>'


# ---------- pages ----------

def process_link(site, r, from_sub, has_page):
    name = esc(r.get("company", ""))
    if r["job_id"] in has_page:
        return f'<a href="{site.href(r["job_id"], from_sub)}">{name}</a>'
    return name


def page_overview(site, tracker, watch, lc, sd, has_page, interviews=()):
    live = [r for r in tracker if r.get("status") in LIVE]
    by_stage = {s: sum(1 for r in live if r.get("stage") == s) for s in STAGES}
    queue = [r for r in tracker if r.get("status") in PRE]
    closed = [r for r in tracker if r.get("status") in CLOSED]
    conv, _, _ = conversion(tracker)
    ev = events_from(tracker, -3, 14)
    stale = [r for r in live if (u := parse_date(r.get("updated"))) and days(u) <= -7]
    needs = [r for r in tracker if r.get("status") in LIVE | {"drafting", "ready"} and r.get("next_action", "").lower().startswith("candidate")]

    def first_rate(key):
        p, f, w = conv[key][1][0]
        return f"{round(100 * p / (p + f))}% ({p}/{p + f})" if p + f else f"— ({w} waiting)"

    lc_days = sorted({d for p in lc if (d := parse_date(p.get("Date")))})
    last_lc = ago(lc_days[-1]) if lc_days else "never"
    sd_start = practice_start(sd)
    sd_due = SD_PER_WEEK * max(1, (TODAY - sd_start).days // 7 + 1)
    tA = sum(1 for w in watch if (w.get("tier") or "").startswith("A"))
    shown = set()
    groups = {}  # date -> (people actions, reply checks)
    for d, r in ev:
        is_check = re.search(r"check (outcome )?~?" + d.isoformat(), r.get("next_action", "")) and not r["next_action"].lower().startswith("candidate")
        groups.setdefault(d, ([], []))[1 if is_check else 0].append(r)
        shown.add(r["job_id"])
    ev_html = ""
    for d, (acts, checks) in sorted(groups.items()):
        when = f"<b>{d:%a %d %b}</b>" + (" <span class='pill closed'>past</span>" if d < TODAY else "")
        for r in acts:
            ev_html += f"<li>{when} — {process_link(site, r, False, has_page)} <span class='muted'>{esc(r['next_action'][:110])}</span></li>"
        if checks:
            ev_html += f"<li>{when} — check for replies: {', '.join(process_link(site, r, False, has_page) for r in checks)}</li>"
    needs = [r for r in needs if r["job_id"] not in shown]

    iv = interviews_card(site, interviews, has_page)
    offer_card = card("Offer target", f'<div class="big">{days(OFFER_TARGET)} days</div><div class="muted">to {OFFER_TARGET:%d %b %Y}</div>') if OFFER_TARGET else ""
    a_card = card("A-tier start", f'<div class="big">{max(0, days(A_TIER_START))} days</div><div class="muted">latest {A_TIER_START:%d %b %Y}</div>') if A_TIER_START else ""
    setup_note = "" if config.get(CFG, "setup.done") else card("Setup not finished", '<div>Run <code>/setup</code> in Claude Code in this folder. Until then most pages are empty.</div>', ' style="border-left:4px solid var(--low)"')
    body = f"""<h1>{esc(TITLE)}</h1><div class="sub">{TODAY:%A %d %B %Y}</div>
{setup_note}
{f'<div class="grid">{iv}</div>' if iv else ""}
<div class="grid">
  {offer_card}
  {a_card}
  {card("Live processes", f'<div class="big">{len(live)}</div><div class="muted">{by_stage["applied"]} waiting on CV · {len(live) - by_stage["applied"]} in conversation</div>')}
  {card("Stage targets", bar(by_stage['screen'], TARGETS['screen'], 'Screen') + bar(by_stage['technical'], TARGETS['technical'], 'Technical') + bar(by_stage['final'], TARGETS['final'], 'Final'))}
</div>
<div class="grid">
  {card("Next 2 weeks", "<ul>" + (ev_html or '<li class="muted">nothing dated</li>') + "</ul>")}
  {card("Also needs you", "<ul>" + ("".join(f"<li>{process_link(site, r, False, has_page)} <span class='muted'>— {esc(r['next_action'][11:120])}</span></li>" for r in needs) or '<li class="muted">nothing</li>') + "</ul>"
        + (f'<div class="muted small" style="margin-top:8px">{len(stale)} live processes with no update for 7+ days.</div>' if stale else ""))}
</div>
<div class="grid">
  <a class="card" href="{site.href('processes', False)}"><h2>Processes →</h2><div class="big">{len(live)}</div>
    <div class="muted">live · {len(queue)} in queue · {len(closed)} closed<br>CV → screen: cold {first_rate('cold')} · warm {first_rate('warm')}</div></a>
  <a class="card" href="{site.href('companies', False)}"><h2>Companies →</h2><div class="big">{len(watch)}</div>
    <div class="muted">on the watchlist · {tA} tier A<br>{sum(1 for w in watch if w.get('status', '').startswith(('applied', 'in-process')))} with an application</div></a>
  <a class="card" href="{site.href('coding', False)}"><h2>Coding →</h2><div class="big">{len(lc)}</div>
    <div class="muted">attempts · {len({p.get('#') for p in lc})} problems<br>last practice {last_lc}</div></a>
  <a class="card" href="{site.href('system-design', False)}"><h2>System design →</h2><div class="big">{len(sd)}<span class="mtgt"> / {sd_due}</span></div>
    <div class="muted">mock sessions vs plan ({SD_PER_WEEK}/week since {sd_start:%d %b})</div></a>
</div>"""
    site.render("index", f"{TITLE} — Dashboard", body)


def past_funnels():
    """'## Past interview funnels' section of profile/interview-practice.md (earlier searches, for comparison), as HTML."""
    p = ROOT / "profile" / "interview-practice.md"
    if not p.exists():
        return ""
    m = re.search(r"^## Past interview funnels.*?\n(.*?)(?=^## |\Z)", p.read_text(encoding="utf-8"), re.S | re.M)
    body = re.sub(r"<!--.*?-->", "", m.group(1), flags=re.S).strip() if m else ""
    return f'<div class="md-body small" style="margin-top:8px"><b>Earlier searches</b> (profile/interview-practice.md):{md(body)}</div>' if body else ""


def page_processes(site, tracker, has_page):
    live = [r for r in tracker if r.get("status") in LIVE]
    by_stage = {s: sum(1 for r in live if r.get("stage") == s) for s in STAGES}
    queue = [r for r in tracker if r.get("status") in PRE | {"drafting", "ready"}]
    closed = [r for r in tracker if r.get("status") in CLOSED]
    conv, unknown, guessed = conversion(tracker)

    top = max(by_stage.values()) or 1
    funnel = "".join(
        f'<div class="fstage" title="{by_stage[s]} live at {s}"><div class="fbar" style="height:{6 + int(90 * by_stage[s] / top)}px"></div>'
        f'<div class="fnum">{by_stage[s]}</div><div class="fname">{s}</div></div>' for s in STAGES)

    def row(r):
        u = parse_date(r.get("updated"))
        cls = ' class="stale"' if u and days(u) <= -7 else ""
        ch, g = channel(r)
        return (f'<tr{cls}><td class="co">{process_link(site, r, True, has_page)}</td><td>{esc(r.get("title", ""))}</td>'
                f'<td>{esc(r.get("stage", ""))}</td><td>{esc(r.get("tier") or "—")}</td><td class="nw">{esc(ch or "—")}{"?" if g else ""}</td>'
                f'<td class="nw">{esc(r.get("updated", ""))}</td><td class="why">{esc(r.get("next_action", ""))}</td></tr>')

    live_sorted = sorted(live, key=lambda r: (stage_idx(r), r.get("updated", "")), reverse=True)
    head = "<tr><th>company</th><th>role</th><th>stage</th><th>tier</th><th>channel</th><th>updated</th><th>next action</th></tr>"

    hdr = "".join(f"<th>{a} → {b}</th>" for a, b in zip(STAGES, STAGES[1:]))
    conv_rows = "".join(
        f'<tr><td class="co">{label}<div class="muted small">{len(conv[k][0])} processes</div></td>'
        + "".join(rate_cell(*t) for t in conv[k][1]) + "</tr>" for k, label, _ in CHANNELS)
    notes = []
    if guessed:
        notes.append(f"{len(guessed)} channels are the agent's guess (<code>?</code> in the tracker) — see the inbox.")
    if unknown:
        notes.append(f"{len(unknown)} processes have no channel yet: {', '.join(esc(r['company']) for r in unknown)}.")

    def closed_li(r):
        return (f"<li>{process_link(site, r, True, has_page)} <span class='muted'>— {esc(r['status'])} at {esc(r.get('stage') or '?')}"
                f"{' · ' + esc(channel(r)[0]) if channel(r)[0] else ''} · {esc(r.get('updated', ''))}</span></li>")

    body = f"""<h1>Processes</h1><div class="sub">{len(live)} live · {len(queue)} queued · {len(closed)} closed. Source: <code>applications/tracker.md</code>.</div>
<div class="grid">
  {card("Live pipeline by stage", f'<div class="funnel">{funnel}</div>')}
  {card("Stage targets", bar(by_stage['screen'], TARGETS['screen'], 'Screen') + bar(by_stage['technical'], TARGETS['technical'], 'Technical') + bar(by_stage['final'], TARGETS['final'], 'Final'))}
</div>
{card("Live processes", f'<div class="tablewrap"><table>{head}{"".join(row(r) for r in live_sorted)}</table></div><div class="muted small" style="margin-top:6px">Highlighted: no update for 7+ days. Company → process page.</div>')}
{card("Conversion by stage", f'''<div class="tablewrap"><table><tr><th>channel</th>{hdr}</tr>{conv_rows}</table></div>
<div class="muted small" style="margin-top:8px">Rate = passed ÷ decided (passed + rejected/closed at that stage); "waiting" = still live at that stage, not counted yet.
Inbound-recruiter processes start at <i>screen</i>, so their first step has no rate. No reaction within 14 days of applying counts as a rejection (playbook §4).
{" ".join(notes)}</div>{past_funnels()}''')}
<div class="grid">
  {card("Queue", "<ul>" + ("".join(f"<li>{process_link(site, r, True, has_page)} — {esc(r['title'])} <span class='muted'>({esc(r['status'])}, score {esc(r.get('score') or '—')}, tier {esc(r.get('tier') or '—')})</span></li>" for r in queue) or '<li class="muted">empty</li>') + "</ul>")}
  {card("Closed", "<ul>" + ("".join(closed_li(r) for r in closed) or '<li class="muted">none</li>') + "</ul>")}
</div>"""
    site.render("processes", f"Processes — {TITLE}", body)


def page_process(site, r, watch_by, interviews=()):
    jid = r["job_id"]
    job_path = ROOT / "jobs" / f"{jid}.md"
    meta, job_body = frontmatter(job_path.read_text(encoding="utf-8")) if job_path.exists() else ({}, "")
    si = stage_idx(r)
    failed = r.get("status") in {"rejected", "archived"}
    steps = "".join(
        f'<div class="step{" done" if i <= si else ""}{" fail" if failed and i == si else ""}">{s}</div>' for i, s in enumerate(STAGES))
    ch, g = channel(r)
    w = watch_by.get(norm(r.get("company", "")), {})
    kv = [("Status", r.get("status")), ("Stage", r.get("stage") or "—"), ("Channel", (ch or "—") + (" (guess)" if g else "")),
          ("Tier", r.get("tier") or w.get("tier") or "—"), ("Score", r.get("score") or "—"), ("Applied on", r.get("applied_on") or "—"),
          ("Updated", r.get("updated")), ("Location", meta.get("location")), ("Remote", meta.get("remote")), ("Salary", meta.get("salary")),
          ("Hiring route", w.get("route")), ("Watchlist priority", w.get("priority"))]
    kv_html = "".join(f"<div>{k}</div><div>{esc(v)}</div>" for k, v in kv if v)
    links = []
    if meta.get("url"):
        links.append(link(meta["url"], "posting"))
    if meta.get("apply_url") and meta.get("apply_url") != meta.get("url"):
        links.append(link(meta["apply_url"], "apply page"))

    sections = []
    if job_body.strip():
        sections.append(("Job file", f"jobs/{jid}.md", job_body))
    app_dir = ROOT / "applications" / jid
    if app_dir.is_dir():
        refs = sorted(app_dir.glob("refresher-*.md"), reverse=True)
        upcoming_ref = next((f for f in refs if (d := parse_date(f.stem[len("refresher-"):])) and days(d) >= 0), None)
        for f in sorted(app_dir.glob("*.md"), key=lambda p: (p != upcoming_ref, p.name != "checklist.md", p.name)):
            sections.append((f"Application: {f.name}", f"applications/{jid}/{f.name}", frontmatter(f.read_text(encoding="utf-8"))[1]))
    slug = meta.get("company_slug") or ""
    cpath = ROOT / "companies" / f"{slug}.md" if slug else None
    if cpath and cpath.exists():
        sections.append((f"Company notes", f"companies/{slug}.md", frontmatter(cpath.read_text(encoding="utf-8"))[1]))
    det = "".join(f'<details{" open" if i == 0 else ""}><summary>{esc(t)} <span class="muted small">{esc(p)}</span></summary>'
                  f'<div class="md-body">{md(b)}</div></details>' for i, (t, p, b) in enumerate(sections))

    body = f"""<div class="sub"><a href="processes.html">← Processes</a></div>
<h1>{esc(r.get('company'))}</h1><div class="sub">{esc(r.get('title'))} {" · ".join(links)}</div>
<div class="card"><div class="steps">{steps}</div></div>
<div class="grid">
  {card("Next action", f"<div>{inline(r.get('next_action', ''))}</div>")}
  {card("Details", f'<div class="kv">{kv_html}</div>')}
</div>
{card("Notes", f"<div>{inline(r.get('notes', '')) or '<span class=muted>—</span>'}</div>" + (f"<div class='muted small' style='margin-top:8px'>{esc(w.get('why / fit', ''))}</div>" if w.get('why / fit') else ""))}
{interviews_card(site, [i for i in interviews if i.get("job_id") == jid], set(), True, hi=60)}
{card("Files", det) if det else ""}"""
    site.render(jid, f"{r.get('company')} — {TITLE}", body, active="processes")


def watch_row(n, w, site, proc_by):
    site_url = (w.get("website") or "").split("·")[0].strip()
    name = link("https://" + site_url, w["company"]) if site_url else esc(w["company"])
    status = w.get("status", "")
    scls = "live" if status.startswith(("in-process", "applied")) else "cool" if status.startswith(("cooldown", "deferred")) else ""
    tip = f"want {w.get('want','?')} · fit {w.get('fit','?')} · loc {w.get('loc','?')} · stab {w.get('stab','?')}"
    tier = (w.get("tier") or "—")
    procs = proc_by.get(norm(w["company"]), [])
    st_html = esc(status)
    if status.startswith("watch (") or status.startswith("deferred ("):
        st_html = f'<span title="{esc(status)}">{esc(status.split(" (")[0])}*</span>'
    if procs:
        st_html = f'<a href="{site.href(procs[0]["job_id"], True)}">{st_html}</a>' + (f' <span class="muted small">+{len(procs) - 1}</span>' if len(procs) > 1 else "")
    synced_tip = ' title="from tracker; watchlist.md not updated yet"' if w.get("_synced") else ""
    return (f'<tr data-tier="{esc(tier.rstrip("?"))}" data-status="{esc(scls or "watch")}" data-open="{1 if w.get("_open") else 0}">'
            f'<td class="num">{n}</td><td class="co">{name}</td><td><span class="tier t{esc(tier.rstrip("?"))}">{esc(tier)}</span></td>'
            f'<td class="num" title="{esc(tip)}">{esc(w.get("priority",""))}</td><td>{esc(w.get("route",""))}</td>'
            f'<td class="{scls}"{synced_tip}>{st_html}</td><td>{jobs_link(w)}</td>'
            f'<td class="why">{esc(w.get("why / fit",""))}</td><td class="why">{esc(w.get("contacts / referral",""))}</td></tr>')


BOARD_URL = {
    "greenhouse": "https://job-boards.greenhouse.io/{b}",
    "greenhouse-eu": "https://job-boards.eu.greenhouse.io/{b}",
    "lever": "https://jobs.lever.co/{b}",
    "lever-eu": "https://jobs.eu.lever.co/{b}",
    "ashby": "https://jobs.ashbyhq.com/{b}",
}


def jobs_link(w):
    ats, b = (w.get("ats") or "").lower(), (w.get("board") or "").strip()
    if not b:
        return '<span class="muted">—</span>'
    if ats in BOARD_URL:
        return link(BOARD_URL[ats].format(b=b), ats)
    if "." in b and " " not in b:
        return link("https://" + b, "careers")
    return f'<span class="muted">{esc(b)}</span>'


TOUCHED = LIVE | CLOSED | {"drafting", "ready"}


def apply_next(untouched, b_slots=None, a_slots=None):
    """Next companies to apply to (watchlist '## Apply next' section): the candidate's picks that are still untouched,
    then refilled bottom-up within each tier (lowest priority first) to N B + M A (config.toml [watchlist] apply_next).
    Skips '?' tiers, 'no openings' rows and the 'Later:' list."""
    b_slots = int(APPLY_NEXT.get("B", 3)) if b_slots is None else b_slots
    a_slots = int(APPLY_NEXT.get("A", 2)) if a_slots is None else a_slots
    wl = ROOT / "strategy" / "watchlist.md"
    text = wl.read_text(encoding="utf-8") if wl.exists() else ""
    m = re.search(r"^## Apply next.*?\n(.*?)(?=^\| company|^## )", text, re.S | re.M)
    sec = m.group(1) if m else ""
    picks = [norm(x) for x in re.findall(r"^- ([^(\n—]+)", sec, re.M)]
    later = {norm(x) for l in re.findall(r"^Later:([^\n]*)", sec, re.M) for x in l.split("—")[0].split(",")}
    by = {norm(w["company"]): w for w in untouched}
    tier = lambda w: (w.get("tier") or "").strip()
    out = [by[k] for k in picks if k in by]
    for t, n in (("B", b_slots), ("A", a_slots)):
        have = sum(1 for w in out if tier(w).rstrip("?") == t)
        pool = sorted((w for w in untouched if tier(w) == t and w not in out and norm(w["company"]) not in later
                       and "no openings" not in w.get("status", "")), key=lambda w: int(w.get("priority") or 0))
        out += pool[:max(0, n - have)]
    return sorted(out, key=lambda w: (tier(w).rstrip("?") != "B", int(w.get("priority") or 0)))


def page_companies(site, watch, proc_by):
    # "untouched" = still on `watch` and no tracker row past shortlisted (an application, a draft or a closed process)
    for w in watch:
        touched = any(r.get("status") in TOUCHED for r in proc_by.get(norm(w["company"]), []))
        w["_open"] = w.get("status", "watch").startswith("watch") and not touched
    untouched = [w for w in watch if w["_open"]]
    nxt = apply_next(untouched)
    nxt_rows = "".join(
        f'<tr><td class="num">{i + 1}</td><td class="co">{link("https://" + (w.get("website") or "").split("·")[0].strip(), w["company"]) if w.get("website") else esc(w["company"])}</td>'
        f'<td><span class="tier t{esc((w.get("tier") or "").rstrip("?"))}">{esc(w.get("tier"))}</span></td><td class="num">{esc(w.get("priority"))}</td>'
        f'<td>{esc(w.get("route"))}</td><td>{jobs_link(w)}</td><td class="why">{esc(w.get("why / fit", ""))}</td></tr>'
        for i, w in enumerate(nxt))
    tier_counts, route_counts = {}, {}
    for w in untouched:
        t = w.get("tier") or "—"
        tier_counts[t] = tier_counts.get(t, 0) + 1
        k = w.get("route") or "unknown"
        route_counts[k] = route_counts.get(k, 0) + 1
    script = """<script>
(function(){
  const rows=[...document.querySelectorAll('#wl tbody tr')], q=document.getElementById('q'); let f='open';
  function apply(){ const t=q.value.toLowerCase();
    rows.forEach(r=>{ const okF= f==='all' || r.dataset.tier===f || (f==='open' && r.dataset.open==='1') || (f==='live' && r.dataset.status==='live') || (f==='cool' && r.dataset.status==='cool');
      r.style.display = okF && r.textContent.toLowerCase().includes(t) ? '' : 'none'; }); }
  document.querySelectorAll('.filters button').forEach(b=>b.onclick=()=>{ document.querySelectorAll('.filters button').forEach(x=>x.classList.remove('on')); b.classList.add('on'); f=b.dataset.f; apply(); });
  q.oninput=apply; apply();
  const tb=document.querySelector('#wl tbody'); let last=null, dir=1;
  document.querySelectorAll('#wl th.sort').forEach(th=>th.onclick=()=>{ const k=+th.dataset.k; dir = last===k ? -dir : (k===3 ? -1 : 1); last=k;
    rows.sort((a,b)=>{ const x=a.cells[k].textContent.trim(), y=b.cells[k].textContent.trim(); const nx=parseFloat(x), ny=parseFloat(y);
      return (isNaN(nx)||isNaN(ny) ? x.localeCompare(y) : nx-ny)*dir; }).forEach(r=>tb.appendChild(r)); });
})();
</script>"""
    body = f"""<h1>Companies</h1><div class="sub">{len(untouched)} not contacted yet · {len(watch) - len(untouched)} applied, in process or in cooldown ·
ranked by tier, then priority. Source: <code>strategy/watchlist.md</code>.</div>
{card("Next to apply", f'<div class="tablewrap"><table><tr><th class="num">#</th><th>company</th><th>tier</th><th class="num">priority</th><th>route</th><th>jobs</th><th>why</th></tr>{nxt_rows}</table></div><div class="muted small" style="margin-top:6px">Plan in <code>strategy/watchlist.md</code> → "Apply next": {APPLY_NEXT.get("B", 3)} B + {APPLY_NEXT.get("A", 2)} A, bottom-up within each tier (practice first); refills as you apply. Check the board for a matching role, then <code>/apply</code>.{f" Tier A should start by {A_TIER_START:%d %b}." if A_TIER_START else ""}</div>')}
<div class="card">
<div style="margin-bottom:8px">{''.join(f"<span class='pill'>tier {esc(k)}: {v}</span>" for k, v in sorted(tier_counts.items()))}{''.join(f"<span class='pill'>{esc(k)}: {v}</span>" for k, v in sorted(route_counts.items(), key=lambda kv: -kv[1]))}</div>
<div class="filters"><button data-f="open" class="on">Not contacted</button><button data-f="A">Tier A</button><button data-f="B">Tier B</button>
<button data-f="live">In process</button><button data-f="cool">Cooldown / deferred</button><button data-f="all">All</button><input id="q" type="search" placeholder="Filter by name, route, note…"></div>
<div class="tablewrap"><table id="wl"><thead><tr><th class="sort num" data-k="0">#</th><th class="sort" data-k="1">company</th><th class="sort" data-k="2">tier</th>
<th class="sort num" data-k="3" title="{FORMULA}; hover a number for the parts">priority</th><th class="sort" data-k="4">route</th>
<th class="sort" data-k="5">status</th><th>jobs</th><th>why / fit</th><th>contacts</th></tr></thead>
<tbody>{''.join(watch_row(i + 1, w, site, proc_by) for i, w in enumerate(watch))}</tbody></table></div>
<div class="muted small" style="margin-top:6px">Company → website · status → process page · jobs → public job board. Click a header to sort.</div></div>"""
    site.render("companies", f"Companies — {TITLE}", body, script=script)


def lc_url(p):
    """LeetCode link for rows with a problem number in the `#` column; other rows (own exercises) get no link."""
    if not re.fullmatch(r"\d+", (p.get("#") or "").strip()):
        return ""
    slug = re.sub(r"[^a-z0-9]+", "-", re.sub(r"\(.*?\)", "", p.get("Problem", "")).lower()).strip("-")
    return f"https://leetcode.com/problems/{slug}/"


def practice_start(sessions):
    """Start of the practice plan: config.toml [practice] start, else the first logged session, else today."""
    if PRACTICE_START:
        return PRACTICE_START
    ds = [d for s in sessions if (d := parse_date(s.get("Date")))]
    return min(ds) if ds else TODAY


def page_coding(site, lc):
    pfile = (ROOT / "profile" / "interview-practice.md").read_text(encoding="utf-8")
    m = re.search(r"^## Coding.*?\n(.*?)(?=^## )", pfile, re.S | re.M)
    notes = "\n".join(l for l in (m.group(1) if m else "").splitlines()
                      if not l.startswith(("|", "Goal:")))
    goal = re.search(r"^Goal:.*$", m.group(1), re.M).group(0) if m and re.search(r"^Goal:.*$", m.group(1), re.M) else ""

    def solved(p):
        res = p.get("Result", "").lower()
        return ("solved" in res or "accepted" in res) and "tle" not in res

    def minutes(p):
        mm = re.search(r"\d+", p.get("Time", ""))
        return int(mm.group(0)) if mm else None

    dates = [parse_date(p.get("Date")) for p in lc]
    active = sorted({d for d in dates if d})
    clean = [p for p in lc if solved(p) and p.get("Hints", "").lower().startswith("no")]
    times = [t for p in lc if solved(p) and (t := minutes(p)) is not None]
    in_target = sum(1 for t in times if t <= 30)
    week_ago = TODAY - dt.timedelta(days=6)
    this_week = sum(1 for d in dates if d and d >= week_ago)
    lc_target = LC_PER_WEEK

    start = min(active) if active else TODAY
    span = max(14, min(42, (TODAY - start).days + 1))
    per_day = []
    for i in range(span):
        d = TODAY - dt.timedelta(days=span - 1 - i)
        n = sum(1 for x in dates if x == d)
        per_day.append((d.strftime("%d %b"), n, f"{d:%a %d %b}: {n} problem{'s' if n != 1 else ''}"))

    pats = []
    for name, rx in LC_PATTERNS:
        hits = [p for p in lc if re.search(rx, p.get("Pattern", "").lower())]
        best = "—"
        if hits:
            best = "clean" if any(solved(p) and p.get("Hints", "").lower().startswith("no") for p in hits) else \
                   "with hints" if any(solved(p) for p in hits) else "not solved"
        pats.append((name, len(hits), best))
    covered = sum(1 for _, n, b in pats if b == "clean")
    cls = {"clean": "live", "with hints": "", "not solved": "cool", "—": "muted"}
    pat_rows = "".join(f'<tr><td>{esc(n)}</td><td class="num">{c or ""}</td><td class="{cls[b]}">{b}</td></tr>' for n, c, b in pats)

    att_rows = "".join(
        f'<tr><td>{esc(p.get("Date"))}</td><td class="num">{esc(p.get("#"))}</td><td>{link(lc_url(p), p.get("Problem", "")) if lc_url(p) else esc(p.get("Problem", ""))}</td>'
        f'<td class="num">{esc(p.get("Time"))}</td><td>{esc(p.get("Hints"))}</td><td class="{"live" if solved(p) else "cool"}">{esc(p.get("Result"))}</td><td>{esc(p.get("Pattern"))}</td></tr>'
        for p in reversed(lc))
    body = f"""<h1>Coding practice</h1><div class="sub">{esc(goal)} Source: <code>profile/interview-practice.md</code>.</div>
<div class="grid">
  {card("Attempts", f'<div class="big">{len(lc)}</div><div class="muted">{len({p.get("#") for p in lc})} distinct problems · {sum(1 for p in lc if solved(p))} solved</div>')}
  {card("Solved clean", f'<div class="big">{len(clean)}</div><div class="muted">no hints · {in_target}/{len(times)} solves within 30 min</div>')}
  {card("Avg time (solved)", f'<div class="big">{round(sum(times) / len(times)) if times else "—"} min</div><div class="muted">target 25–30, cap ~40</div>')}
  {card("Last 7 days", bar(this_week, lc_target, f"problems vs {lc_target}/week (config.toml)") + f'<div class="muted">last practice: {ago(active[-1]) if active else "never"}</div>')}
</div>
{card(f"Problems per day — last {span} days", column_chart(per_day, label_every=max(1, span // 10)))}
<div class="grid">
  {card(f"Pattern coverage — {covered}/{len(pats)} clean", f'<div class="tablewrap"><table><tr><th>pattern</th><th class="num">attempts</th><th>best</th></tr>{pat_rows}</table></div><div class="muted small" style="margin-top:6px">Matched by keyword on the log&#39;s Pattern column.</div>')}
  {card("Notes and what's due", f'<div class="md-body">{md(notes)}</div>')}
</div>
{card("All attempts", f'<div class="tablewrap"><table><tr><th>date</th><th class="num">#</th><th>problem</th><th class="num">min</th><th>hints</th><th>result</th><th>pattern</th></tr>{att_rows}</table></div>')}"""
    site.render("coding", f"Coding — {TITLE}", body)


def page_system_design(site, sd, beh):
    areas = ["Requirements", "Estimation", "Design", "Depth", "Trade-offs", "Communication"]
    scored = []
    for s in sd:
        nums = [int(x) for x in re.findall(r"\d", s.get("Scores (R/E/D/Dp/T/C)", ""))][:6]
        if len(nums) == 6:
            scored.append((s, nums))
    sd_start = practice_start(sd)
    weeks = max(1, (TODAY - sd_start).days // 7 + 1)
    due = SD_PER_WEEK * weeks

    # curriculum from prep/system-design-group.md (section B)
    prep = ROOT / "prep" / "system-design-group.md"
    curr = table(prep, "Wk") if prep.exists() else []
    done_topics = " ".join(s.get("Topic", "").lower() for s in sd)

    def practiced(problem):
        key = re.sub(r"\(.*?\)", "", problem).lower().split("/")[0].strip()
        return key and key in done_topics

    curr_rows = "".join(
        f'<tr><td class="num">{esc(c.get("Wk"))}</td><td>{esc(c.get("Problem"))}</td><td class="why">{esc(c.get("Main lessons"))}</td>'
        f'<td>{"✅ packet" if "✅" in c.get("Packet", "") else "<span class=muted>—</span>"}</td>'
        f'<td class="{"live" if practiced(c.get("Problem", "")) else "muted"}">{"done" if practiced(c.get("Problem", "")) else "not yet"}</td></tr>'
        for c in curr)
    n_done = sum(1 for c in curr if practiced(c.get("Problem", "")))

    if scored:
        avg = [sum(n[i] for _, n in scored) / len(scored) for i in range(6)]
        last = scored[-1][1]
        rubric_rows = "".join(
            f'<tr><td>{a}</td><td class="num">{avg[i]:.1f}</td><td class="num">{last[i]}</td>'
            f'<td style="width:45%"><div class="track" title="average {avg[i]:.1f} / 5"><div class="fill {"ok" if avg[i] >= 4 else "low"}" style="width:{int(20 * avg[i])}%"></div></div></td></tr>'
            for i, a in enumerate(areas))
        rubric = f'<div class="tablewrap"><table><tr><th>area</th><th class="num">avg</th><th class="num">last</th><th></th></tr>{rubric_rows}</table></div>'
        weakest = areas[min(range(6), key=lambda i: avg[i])]
        trend = column_chart([(s.get("Date", "")[5:], sum(n), f"{s.get('Date')} {s.get('Topic')}: {sum(n)}/30") for s, n in scored])
    else:
        rubric = '<div class="muted">No scored sessions yet. Run a mock with the <code>mock-interview</code> skill; scores land in <code>profile/interview-practice.md</code>.</div>'
        weakest, trend = "—", '<div class="muted">no sessions yet</div>'

    sess_rows = "".join(
        f'<tr><td>{esc(s.get("Date"))}</td><td>{esc(s.get("Topic"))}</td><td>{esc(s.get("Scores (R/E/D/Dp/T/C)"))}</td><td class="why">{esc(s.get("Top fixes"))}</td><td class="why">{esc(s.get("Next"))}</td></tr>'
        for s in reversed(sd)) or '<tr><td colspan="5" class="muted">none yet</td></tr>'
    beh_cols = list(beh[0].keys()) if beh else ["Date", "Question", "Story used", "Scores (STAR/specific/relevant/length)", "Fix"]
    beh_rows = "".join("<tr>" + "".join(f"<td>{esc(b.get(c, ''))}</td>" for c in beh_cols) + "</tr>" for b in reversed(beh)) \
        or f'<tr><td colspan="{len(beh_cols)}" class="muted">none yet</td></tr>'

    body = f"""<h1>System design</h1><div class="sub">Plan: {SD_PER_WEEK} mock sessions/week from {sd_start:%d %b}; rubric 1–5 per area. Sources: <code>profile/interview-practice.md</code>, <code>prep/system-design-group.md</code>.</div>
<div class="grid">
  {card("Sessions vs plan", bar(len(sd), due, f"week {weeks} — {SD_PER_WEEK}/week"))}
  {card("Curriculum", f'<div class="big">{n_done}<span class="mtgt"> / {len(curr)}</span></div><div class="muted">classic problems practised</div>')}
  {card("Weakest area", f'<div class="big" style="font-size:22px">{weakest}</div><div class="muted">lowest average score</div>')}
</div>
<div class="grid">
  {card("Rubric", rubric)}
  {card("Total score per session (of 30)", trend)}
</div>
{card("Sessions", f'<div class="tablewrap"><table><tr><th>date</th><th>topic</th><th>scores R/E/D/Dp/T/C</th><th>top fixes</th><th>next</th></tr>{sess_rows}</table></div>')}
{card("Curriculum — classic problems", f'<div class="tablewrap"><table><tr><th class="num">wk</th><th>problem</th><th>main lessons</th><th>interviewer packet</th><th>practised</th></tr>{curr_rows}</table></div>')}
{card("Behavioural mocks", f'<div class="tablewrap"><table><tr>{"".join(f"<th>{esc(c)}</th>" for c in beh_cols)}</tr>{beh_rows}</table></div>')}"""
    site.render("system-design", f"System design — {TITLE}", body)


def build(out):
    site = Site(out)
    tracker, watch, lc, sd, beh = load()
    interviews = load_interviews()

    watch_by = {norm(w["company"]): w for w in watch}
    proc_rows = [r for r in tracker if r.get("status") not in PRE | {"skipped"}]
    has_page = {r["job_id"] for r in proc_rows}
    proc_by = {}
    for r in sorted(proc_rows, key=lambda r: (r.get("status") not in LIVE, -stage_idx(r))):
        proc_by.setdefault(norm(r.get("company", "")), []).append(r)

    page_overview(site, tracker, watch, lc, sd, has_page, interviews)
    page_processes(site, tracker, has_page)
    for r in proc_rows:
        page_process(site, r, watch_by, interviews)
    page_companies(site, watch, proc_by)
    page_coding(site, lc)
    page_system_design(site, sd, beh)
    site.cleanup()
    live = sum(1 for r in tracker if r.get("status") in LIVE)
    return f"wrote {site.front} + {len(site.written) - 1} pages in {site.dir}: {live} live, {len(proc_rows)} process pages"


WATCHED = ["applications", "jobs", "strategy", "profile", "companies", "prep", "config.toml"]


def newest_source_mtime():
    """Newest modification time of the files the dashboard is built from."""
    newest = 0.0
    for name in WATCHED:
        p = ROOT / name
        files = [p] if p.is_file() else p.rglob("*.md") if p.is_dir() else []
        for f in files:
            try:
                newest = max(newest, f.stat().st_mtime)
            except OSError:
                pass
    return newest


def serve(out, host, port):
    """Tiny local server: rebuilds the pages when a source file changed, then serves them. Read-only, stdlib only."""
    import functools
    import http.server
    import threading

    out = Path(out)
    state = {"built": -1.0}
    lock = threading.Lock()

    def rebuild_if_needed():
        with lock:
            m = newest_source_mtime()
            if m != state["built"]:
                build(out)
                state["built"] = m

    class Handler(http.server.SimpleHTTPRequestHandler):
        def do_GET(self):
            if self.path in ("/", "") or self.path.split("?")[0].endswith(".html"):
                try:
                    rebuild_if_needed()
                except Exception as e:  # show the error instead of a stale page
                    self.send_error(500, f"dashboard build failed: {e}")
                    return
            if self.path in ("/", ""):
                self.path = "/" + out.name
            super().do_GET()

        def log_message(self, *args):
            pass

    rebuild_if_needed()
    handler = functools.partial(Handler, directory=str(out.parent))
    httpd = http.server.ThreadingHTTPServer((host, port), handler)
    shown = "localhost" if host in ("127.0.0.1", "localhost") else host
    print(f"Dashboard: http://{shown}:{port}/  (Ctrl+C to stop)")
    if host not in ("127.0.0.1", "localhost", "::1"):
        print("WARNING: reachable from other machines, with no password. Your pipeline and salary data are on it.")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "log" / "dashboard.html"), help="front page; other pages go to dash/ next to it")
    ap.add_argument("--serve", action="store_true", help="serve on localhost and rebuild on change")
    ap.add_argument("--host", default="127.0.0.1", help="with --serve: interface to bind (default localhost only)")
    ap.add_argument("--port", type=int, default=int(config.get(CFG, "dashboard.port") or 8765))
    a = ap.parse_args()
    if a.serve:
        serve(a.out, a.host, a.port)
    else:
        print(build(a.out))


if __name__ == "__main__":
    main()
