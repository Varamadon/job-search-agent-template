# Where to look at the dashboard

`scripts/dashboard.py` turns the repo's Markdown files into a few linked HTML pages: an overview, every process,
the company watchlist, and practice progress. It uses only the standard library and makes no network calls. The pages
reload themselves every 60 seconds, so you can keep one open in a pinned tab.

The dashboard shows your pipeline, salary targets and notes. **Never put it anywhere public.**

Pick one of these options. You can switch any time.

## 1. Local file (default, no setup)
```bash
python3 -I scripts/dashboard.py        # writes log/dashboard.html (+ log/dash/)
```
Open `log/dashboard.html` in your browser and pin the tab. The git hooks rebuild it after every commit
(`post-commit`) and after every `git pull` that brings in changes (`post-merge`), for example work done in a
cloud session or on another machine. `sh scripts/setup-machine.sh` installs both hooks.

Good for: one main computer. The generated files are git-ignored, so each machine builds its own copy.

## 2. Local server (`--serve`)
```bash
python3 -I scripts/dashboard.py --serve      # http://localhost:8765 (port: config.toml [dashboard])
```
A tiny built-in server that rebuilds the pages whenever a repo file changed, even without a commit. Bookmark the
URL. It listens on localhost only. `--host 0.0.0.0` makes it reachable from your phone on the same Wi-Fi, but with
**no password**, so use that only on a network you trust.

Good for: people who edit files by hand a lot, or want a stable URL.

## 3. Phone, with no server
- **GitHub app / github.com:** your private repo renders the Markdown itself. Bookmark
  `applications/tracker.md`, `applications/interviews.md` and the newest `log/today/` file. You get no charts,
  but it needs zero setup and is always current.
- **Private claude.ai artifact** (experimental, only if your Claude app offers Artifacts): ask the agent
  *"publish my dashboard as a private artifact"* (or add it to your daily `/today` task). The agent builds the
  pages and publishes them as an artifact that only you can see; ask again to update it. Never share its link.
  CLAUDE.md allows this one kind of publishing, and only when you ask.

## 4. Your own server
`deploy/server/` has a setup for a small Linux VPS. A read-only deploy key pulls `main` every 5 minutes and
rebuilds the pages, and Caddy serves them over HTTPS behind a password (`basic_auth`). The server never pushes
and never runs the agent. See `deploy/server/README.md`.

Good for: people who already run a VPS and want the full dashboard on every device.

## Don't
- **GitHub Pages:** on most plans a Pages site is public even when the repo is private.
- **Committing `log/dashboard.html`:** it duplicates data and creates merge conflicts on every run. It's
  git-ignored on purpose.
