#!/usr/bin/env python3
"""Scan public job boards (Greenhouse, Lever, Ashby) of watchlist companies.

Read-only: plain GET requests to the boards' public posting APIs. Nothing is submitted.

Usage (from the repo root):
  python3 -I scripts/ats_scan.py                 # all watchlist rows with ats+board, skipping dropped/cooldown
  python3 -I scripts/ats_scan.py --company arq   # one company (substring match)
  python3 -I scripts/ats_scan.py --all-titles    # don't filter titles by keywords
  python3 -I scripts/ats_scan.py --include-cooldown

Output: a Markdown table on stdout (company, title, location, remote, posted, url, new?).
"new" = URL not yet in jobs/seen.tsv. The agent decides what to do with the results
(job files, seen.tsv rows) per the search-jobs skill.
"""
import argparse
import json
import re
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402  (scripts/config.py)

ROOT = Path(__file__).resolve().parent.parent
WATCHLIST = ROOT / "strategy" / "watchlist.md"
SEEN = ROOT / "jobs" / "seen.tsv"

# Title filters: config.toml [ats_scan] include / exclude (set by /setup from the target roles).
_CFG = config.load()
INCLUDE = re.compile(config.get(_CFG, "ats_scan.include") or ".", re.I)
EXCLUDE = re.compile(config.get(_CFG, "ats_scan.exclude") or "(?!x)x", re.I)

API = {
    "greenhouse": "https://boards-api.greenhouse.io/v1/boards/{b}/jobs",
    "greenhouse-eu": "https://boards-api.eu.greenhouse.io/v1/boards/{b}/jobs",
    "lever": "https://api.lever.co/v0/postings/{b}?mode=json",
    "lever-eu": "https://api.eu.lever.co/v0/postings/{b}?mode=json",
    "ashby": "https://api.ashbyhq.com/posting-api/job-board/{b}",
}


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "job-board-reader/1.0", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as r:  # GET only
        return json.loads(r.read().decode("utf-8"))


def normalise(ats, data):
    out = []
    if ats.startswith("greenhouse"):
        for j in data.get("jobs", []):
            out.append(dict(title=j.get("title", ""), location=(j.get("location") or {}).get("name", ""),
                            remote="", posted=(j.get("updated_at") or "")[:10], url=j.get("absolute_url", "")))
    elif ats.startswith("lever"):
        for j in data:
            cat = j.get("categories") or {}
            locs = cat.get("allLocations") or [cat.get("location", "")]
            ts = j.get("createdAt")
            posted = ""
            if ts:
                import datetime
                posted = datetime.datetime.fromtimestamp(ts / 1000, datetime.timezone.utc).strftime("%Y-%m-%d")
            out.append(dict(title=j.get("text", ""), location="; ".join(l for l in locs if l),
                            remote=j.get("workplaceType", ""), posted=posted, url=j.get("hostedUrl", "")))
    elif ats == "ashby":
        for j in data.get("jobs", []):
            locs = [j.get("location", "")] + [s.get("location", "") for s in j.get("secondaryLocations") or []]
            remote = "remote" if j.get("isRemote") else (j.get("workplaceType") or "")
            out.append(dict(title=j.get("title", ""), location="; ".join(l for l in locs if l),
                            remote=remote, posted=(j.get("publishedAt") or "")[:10], url=j.get("jobUrl", "")))
    return out


def watchlist_rows():
    """Rows of the watchlist table, keyed by its header (column order doesn't matter)."""
    rows, header = [], None
    if not WATCHLIST.exists():
        return rows
    for line in WATCHLIST.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|") or line.startswith("|---"):
            continue
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if header is None:
            if c and c[0] == "company":
                header = c
            continue
        r = dict(zip(header, c + [""] * (len(header) - len(c))))
        rows.append(dict(company=r.get("company", ""), tier=r.get("tier", ""), route=r.get("route", ""),
                         ats=r.get("ats", "").lower(), board=r.get("board", ""), status=r.get("status", "")))
    return rows


def seen_urls():
    if not SEEN.exists():
        return set()
    return {norm(l.split("\t")[1]) for l in SEEN.read_text(encoding="utf-8").splitlines()[1:] if "\t" in l}


def norm(url):
    """Compare URLs without query/fragment, trailing slash or case."""
    return url.split("#")[0].split("?")[0].rstrip("/").lower()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--company")
    ap.add_argument("--all-titles", action="store_true")
    ap.add_argument("--include-cooldown", action="store_true")
    a = ap.parse_args()
    seen = seen_urls()
    print("| company | tier | title | location | remote | posted | new | url |")
    print("|---|---|---|---|---|---|---|---|")
    errors = []
    for w in watchlist_rows():
        if w["ats"] not in API or not w["board"]:
            continue
        if a.company and a.company.lower() not in w["company"].lower():
            continue
        if w["status"].startswith("dropped") or (w["status"].startswith("cooldown") and not a.include_cooldown):
            continue
        try:
            jobs = normalise(w["ats"], fetch(API[w["ats"]].format(b=w["board"])))
        except Exception as e:  # report and continue
            errors.append(f"{w['company']} ({w['ats']}/{w['board']}): {e}")
            continue
        for j in jobs:
            if not a.all_titles and (not INCLUDE.search(j["title"]) or EXCLUDE.search(j["title"])):
                continue
            new = "yes" if norm(j["url"]) not in seen else ""
            cells = [w["company"], w["tier"], j["title"], j["location"], j["remote"], j["posted"], new, j["url"]]
            print("| " + " | ".join(str(x).replace("|", "/") for x in cells) + " |")
    for e in errors:
        print(f"\nERROR {e}", file=sys.stderr)


if __name__ == "__main__":
    main()
