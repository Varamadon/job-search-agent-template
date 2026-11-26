#!/usr/bin/env python3
"""Read config.toml (the candidate's settings) with defaults for anything missing.

Library:  sys.path.insert(0, scripts_dir); import config; cfg = config.load()
CLI:      python3 -I scripts/config.py get git.author_name     (prints the value, empty if unset)
          python3 -I scripts/config.py show                    (prints the merged settings)
Stdlib only. Needs Python 3.11+ for tomllib; on older Pythons it warns and uses the defaults.
"""
import copy
import datetime as dt
import json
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
    "practice": {"start": "", "coding_per_week": 10, "system_design_per_week": 2, "behavioural_per_week": 1},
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


def load():
    cfg = copy.deepcopy(DEFAULTS)
    if not PATH.exists():
        return cfg
    try:
        import tomllib
    except ImportError:
        print("config.py: Python 3.11+ needed to read config.toml; using defaults", file=sys.stderr)
        return cfg
    try:
        with PATH.open("rb") as f:
            return _merge(cfg, tomllib.load(f))
    except Exception as e:  # a typo in config.toml must not break the hooks
        print(f"config.py: could not parse config.toml ({e}); using defaults", file=sys.stderr)
        return cfg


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
