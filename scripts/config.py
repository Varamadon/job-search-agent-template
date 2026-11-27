#!/usr/bin/env python3
"""Read config.toml (the candidate's settings) with defaults for anything missing.

Library:  sys.path.insert(0, scripts_dir); import config; cfg = config.load()
CLI:      python3 -I scripts/config.py get git.author_name     (prints the value, empty if unset)
          python3 -I scripts/config.py show                    (prints the merged settings)
Stdlib only. Uses tomllib on Python 3.11+; on older Pythons (e.g. a server) a small built-in parser that
understands the subset config.toml uses: [sections], key = "string" / 'string' / '''string''' / int / true / false,
and one-line inline tables { a = 1, b = "x" }.
"""
import ast
import copy
import datetime as dt
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PATH = ROOT / "config.toml"

DEFAULTS = {
    "setup": {"done": False},
    "candidate": {"home": "", "timezone": "", "coding_language": "", "needs_work_permit": ""},
    "git": {"author_name": "", "author_email": ""},
    "search": {"offer_target": "", "top_tier_start": "", "max_new_jobs_per_run": 15, "max_posting_age_days": 30},
    "targets": {"screen": 5, "technical": 3, "final": 2},
    "practice": {"start": "", "coding_per_week": 10, "coding_per_week_until": "", "coding_per_week_after": 0,
                 "system_design_per_week": 2, "behavioural_per_week": 1},
    "watchlist": {
        "cap": 70,
        "weights": {"want": 3, "fit": 2, "loc": 2, "stab": 1},
        "route_scores": {"local": 5, "listed": 5, "eor": 4, "unknown": 3, "relocation": 2},
        "apply_next": {"B": 3, "A": 2},
    },
    "ats_scan": {
        "include": r"backend|back-end|platform|infrastructure|infra\b|software engineer|software developer",
        "exclude": r"intern\b|internship|junior|graduate|sales|marketing|recruit|designer",
    },
    "dashboard": {"title": "Job search", "port": 8765},
}


def _merge(base, over):
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(base.get(k), dict):
            _merge(base[k], v)
        else:
            base[k] = v
    return base


def _value(raw):
    raw = raw.strip()
    if raw.startswith("{") and raw.endswith("}"):
        out = {}
        for part in filter(None, (x.strip() for x in raw[1:-1].split(","))):
            k, v = part.split("=", 1)
            out[k.strip().strip('"')] = _value(v)
        return out
    if raw in ("true", "false"):
        return raw == "true"
    if raw.startswith("'''") and raw.endswith("'''") and len(raw) >= 6:
        return raw[3:-3]
    if raw.startswith("'") and raw.endswith("'"):
        return raw[1:-1]  # TOML literal string: no escapes
    if raw.startswith('"'):
        return ast.literal_eval(raw)
    return int(raw)


def _strip_comment(line):
    """Drop a trailing # comment that is outside quotes."""
    quote = None
    for i, ch in enumerate(line):
        if quote:
            if ch == quote:
                quote = None
        elif ch in "\"'":
            quote = ch
        elif ch == "#":
            return line[:i]
    return line


def parse_simple_toml(text):
    """Fallback for Python < 3.11 (no tomllib): the subset described in the module docstring."""
    data, cur = {}, None
    for n, line in enumerate(text.splitlines(), 1):
        line = _strip_comment(line).strip()
        if not line:
            continue
        m = re.fullmatch(r"\[([A-Za-z0-9_.-]+)\]", line)
        if m:
            cur = data
            for part in m.group(1).split("."):
                cur = cur.setdefault(part, {})
            continue
        if "=" not in line or cur is None:
            raise ValueError(f"line {n}: can't parse {line!r}")
        k, v = line.split("=", 1)
        cur[k.strip()] = _value(v)
    return data


def load():
    cfg = copy.deepcopy(DEFAULTS)
    if not PATH.exists():
        return cfg
    try:
        try:
            import tomllib
            with PATH.open("rb") as f:
                return _merge(cfg, tomllib.load(f))
        except ImportError:
            return _merge(cfg, parse_simple_toml(PATH.read_text(encoding="utf-8")))
    except Exception as e:  # a typo in config.toml must not break the hooks
        print(f"config.py: could not parse config.toml ({e}); using defaults", file=sys.stderr)
        return cfg


def coding_target(cfg, today=None):
    """Coding problems per week today: coding_per_week, or coding_per_week_after once coding_per_week_until has passed."""
    today = today or dt.date.today()
    until = date(get(cfg, "practice.coding_per_week_until"))
    if until and today > until:
        return int(get(cfg, "practice.coding_per_week_after") or 0)
    return int(get(cfg, "practice.coding_per_week") or 0)


def date(value):
    """'YYYY-MM-DD' -> date, '' or invalid -> None."""
    if isinstance(value, dt.date):
        return value
    try:
        return dt.date.fromisoformat(str(value or "")[:10])
    except ValueError:
        return None


def get(cfg, dotted, default=""):
    cur = cfg
    for part in dotted.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return default
        cur = cur[part]
    return cur


def main():
    if len(sys.argv) >= 3 and sys.argv[1] == "get":
        v = get(load(), sys.argv[2])
        print(json.dumps(v) if isinstance(v, (dict, list)) else ("true" if v is True else "false" if v is False else v))
    elif len(sys.argv) == 2 and sys.argv[1] == "show":
        print(json.dumps(load(), indent=2, default=str))
    else:
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
