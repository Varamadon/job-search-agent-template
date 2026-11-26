#!/usr/bin/env python3
"""Check that this copy of the job-search agent is set up and ready. Read-only, stdlib only, no network.

Usage: python3 -I scripts/doctor.py          # human-readable checklist
       python3 -I scripts/doctor.py --json   # machine-readable (used by the /setup skill)

Each check is `ok`, `warn` (works, but worth fixing) or `todo` (needed for the agent to work well).
"""
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE_REPO = "varamadon/job-search-agent-template"   # the public template; personal data must never go there

# profile file -> (what it is for, needed for a working minimum?)
PROFILE = {
    "cv.md": ("master CV, source of truth for facts", True),
    "preferences.md": ("target roles, location, salary, scoring weights", True),
    "dealbreakers.md": ("hard no's", True),
    "skills.md": ("skills with evidence", True),
    "achievements.md": ("achievements with numbers", False),
    "voice.md": ("writing style", False),
    "stories.md": ("interview stories", False),
    "interview-practice.md": ("practice log", False),
}


def git(*args):
    try:
        return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, timeout=10).stdout.strip()
    except Exception:
        return ""


def frontmatter_status(text):
    m = re.match(r"---\n(.*?)\n---", text, re.S)
    if m:
        s = re.search(r"^status:\s*(\S+)", m.group(1), re.M)
        if s:
            return s.group(1).lower()
    return ""


def table_rows(path, first_col):
    if not path.exists():
        return 0
    n, in_table = 0, False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith(f"| {first_col} "):
            in_table = True
            continue
        if in_table:
            if not line.startswith("|"):
                break
            if not set(line.replace("|", "").strip()) <= {"-", " ", ":"}:
                n += 1
    return n


def checks():
    out = []

    def add(area, status, msg, fix=""):
        out.append(dict(area=area, status=status, msg=msg, fix=fix))

    # --- environment
    v = sys.version_info
    add("python", "ok" if v >= (3, 11) else "todo", f"Python {v.major}.{v.minor}",
        "" if v >= (3, 11) else "install Python 3.11+ (needed to read config.toml)")

    cfg = config.load()
    if not config.PATH.exists():
        add("config", "todo", "config.toml missing", "restore it from the template repo")
    else:
        add("config", "ok" if cfg["setup"].get("done") else "todo",
            "setup finished" if cfg["setup"].get("done") else "setup not finished", "run /setup")
        for key, label in [("candidate.home", "where you live/work from"), ("candidate.timezone", "time zone"),
                           ("git.author_name", "commit author name"), ("git.author_email", "commit author email")]:
            val = config.get(cfg, key)
            add("config", "ok" if val else "todo", f"{key} = {val!r}" if val else f"{key} empty ({label})", "" if val else "run /setup")

    # --- git
    origin = git("remote", "get-url", "origin")
    if not origin:
        add("git", "warn", "no `origin` remote: nothing is backed up or synced", "create a PRIVATE GitHub repo and add it as origin")
    elif TEMPLATE_REPO in origin.lower():
        add("git", "todo", "origin is the public TEMPLATE repo: personal data would be published",
            "create your own private repo (README → Getting started) and point origin at it")
    else:
        add("git", "ok", f"origin = {origin}", "make sure this repo is PRIVATE on GitHub")
    hooks = [h for h in ("post-commit", "post-merge") if not (ROOT / ".git" / "hooks" / h).exists()]
    add("git", "warn" if hooks else "ok", f"git hooks missing: {', '.join(hooks)}" if hooks else "git hooks installed",
        "sh scripts/setup-machine.sh" if hooks else "")
    email = git("config", "user.email")
    want = config.get(cfg, "git.author_email")
    if want and email != want:
        add("git", "warn", f"git user.email is {email!r}, config.toml says {want!r}", "sh scripts/setup-machine.sh")

    # --- profile
    for name, (what, needed) in PROFILE.items():
        p = ROOT / "profile" / name
        if not p.exists():
            add("profile", "todo" if needed else "warn", f"{name} missing ({what})", "run /setup")
            continue
        text = p.read_text(encoding="utf-8")
        st = frontmatter_status(text)
        todos = len(re.findall(r"\[\[TODO", text))
        if st == "template":
            add("profile", "todo" if needed else "warn", f"{name}: still the empty template ({what})",
                "run /setup" if needed else "fills in over time (/today asks one question a day)")
        else:
            add("profile", "warn" if todos else "ok", f"{name}: {st or 'filled'}" + (f", {todos} open TODOs" if todos else ""))

    # --- strategy and data
    w = table_rows(ROOT / "strategy" / "watchlist.md", "company")
    add("watchlist", "ok" if w >= 10 else "warn" if w else "todo", f"{w} companies on the watchlist",
        "" if w >= 10 else "name a few companies you like, then run the discover-companies skill")
    src = ROOT / "sources" / "sources.md"
    enabled = len(re.findall(r"^\|[^|]+\|\s*yes", src.read_text(encoding="utf-8"), re.M)) if src.exists() else 0
    add("sources", "ok" if enabled else "todo", f"{enabled} enabled sources in sources/sources.md", "" if enabled else "enable web-search")
    t = table_rows(ROOT / "applications" / "tracker.md", "job_id")
    add("tracker", "ok", f"{t} rows in applications/tracker.md")

    # --- optional
    cv_yaml = ROOT / "cv" / "rendercv" / "cv.yaml"
    if cv_yaml.exists() and "Alex Example" in cv_yaml.read_text(encoding="utf-8"):
        add("optional", "warn", "cv/rendercv/cv.yaml is still the example CV (needed only for PDF CVs)",
            "ask the agent: 'make cv/rendercv/cv.yaml from my profile'")
    if not (ROOT / "log" / "dashboard.html").exists():
        add("optional", "warn", "dashboard not built yet", "python3 -I scripts/dashboard.py")
    return out


def main():
    res = checks()
    if "--json" in sys.argv:
        print(json.dumps(res, indent=2))
        return
    mark = {"ok": "✓", "warn": "!", "todo": "✗"}
    area = None
    for r in res:
        if r["area"] != area:
            area = r["area"]
            print(f"\n{area}")
        print(f"  {mark[r['status']]} {r['msg']}" + (f"  → {r['fix']}" if r["fix"] and r["status"] != "ok" else ""))
    todo = sum(r["status"] == "todo" for r in res)
    warn = sum(r["status"] == "warn" for r in res)
    print(f"\n{todo} to do, {warn} warnings." + (" Ready." if not todo else " Next: run /setup in Claude Code."))


if __name__ == "__main__":
    main()
