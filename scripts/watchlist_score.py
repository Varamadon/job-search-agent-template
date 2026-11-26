"""Compute the priority score for strategy/watchlist.md and sort the table.

priority = w_want*want + w_fit*fit + w_loc*loc + w_stab*stab   (each sub-score 1-5)
  weights: config.toml [watchlist] weights (default 3/2/2/1, so the range is 8-40)
  want : how much the candidate wants it (what drives "want" is in profile/preferences.md)
  fit  : how well the candidate matches (stack, level, domain)
  loc  : from the `route` column if left empty: config.toml [watchlist] route_scores
         (default local/listed 5, eor 4, unknown 3, relocation 2)
  stab : stability / brand
Sort order: tier A, B, untiered (a trailing '?' is ignored), then cooldown rows, then dropped rows;
priority (highest first) within each group. Tiers stay the candidate's call; the score only orders within a tier.

Usage:
  python3 -I scripts/watchlist_score.py          # recompute + rewrite the file in sorted order
  python3 -I scripts/watchlist_score.py --list   # also print the ranked active list
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402  (scripts/config.py)

ROOT = Path(__file__).resolve().parent.parent
WATCHLIST = ROOT / "strategy" / "watchlist.md"
SCORE_COLS = ["want", "fit", "loc", "stab", "priority"]
TIER_RANK = {"A": 0, "B": 1, "C": 2}


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def row_line(c):
    return "| " + " | ".join(c) + " |"


def num(s):
    try:
        return int(s)
    except ValueError:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    cfg = config.load()
    weights = config.get(cfg, "watchlist.weights")
    loc_scores = config.get(cfg, "watchlist.route_scores")

    lines = WATCHLIST.read_text(encoding="utf-8").splitlines()
    start = next((i for i, l in enumerate(lines) if l.startswith("| company")), None)
    if start is None:
        sys.exit("no table starting with '| company' in strategy/watchlist.md")
    end = start + 2
    while end < len(lines) and lines[end].startswith("|"):
        end += 1
    header = cells(lines[start])
    for col in SCORE_COLS:
        if col not in header:
            header.append(col)
    ix = {h: i for i, h in enumerate(header)}

    rows = []
    for l in lines[start + 2:end]:
        c = cells(l)
        c += [""] * (len(header) - len(c))
        if not c[ix["loc"]] and "route" in ix:
            c[ix["loc"]] = str(loc_scores.get(c[ix["route"]], loc_scores.get("unknown", 3)))
        vals = {k: num(c[ix[k]]) for k in ("want", "fit", "loc", "stab")}
        c[ix["priority"]] = (str(sum(int(weights.get(k, 1)) * v for k, v in vals.items()))
                             if None not in vals.values() else "")
        rows.append(c)

    def key(c):
        status = c[ix["status"]] if "status" in ix else ""
        group = 2 if status.startswith("dropped") else 1 if status.startswith("cooldown") else 0
        tier = TIER_RANK.get(c[ix["tier"]].rstrip("?"), 3) if "tier" in ix else 3
        return (group, tier if group == 0 else 0, -(num(c[ix["priority"]]) or 0), c[0].lower())

    rows.sort(key=key)
    table = [row_line(header), "|" + "---|" * len(header)] + [row_line(c) for c in rows]
    WATCHLIST.write_text("\n".join(lines[:start] + table + lines[end:]) + "\n", encoding="utf-8")

    if a.list:
        n = 0
        for c in rows:
            if "status" in ix and c[ix["status"]].startswith("dropped"):
                continue
            n += 1
            site = c[ix["website"]] if "website" in ix else ""
            print(f"{n}. {c[0]} ({site}) — {c[ix['tier']] or 'untiered'} — {c[ix['priority']]} — {c[ix['status']]}")


if __name__ == "__main__":
    main()
