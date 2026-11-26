---
description: Rebuild the dashboard and say where to open it; with "publish", publish it as a private claude.ai artifact (if available).
argument-hint: [publish]
---
Rebuild the dashboard: run `python3 -I scripts/dashboard.py` and report the one-line result and the path
`log/dashboard.html`. Mention `--serve` for a localhost URL (`docs/dashboard-hosting.md`).

If the argument is `publish` (or the candidate asked to publish the dashboard) and the Artifact tool is available:
publish `log/dashboard.html` as the page, with the files in `log/dash/` as supporting files at `dash/<name>.html`,
as a **private** artifact. To update it, publish to the same artifact again (its URL is in `log/decisions.md`;
record it there the first time). Never share the link, never make it public, and never publish anything else
(CLAUDE.md hard rule 1 exception). If the tool isn't available, say so in one line and point to
`docs/dashboard-hosting.md`.

Extra instructions: $ARGUMENTS
