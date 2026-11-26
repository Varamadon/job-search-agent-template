#!/bin/sh
# Run by job-dashboard.service: mirror origin/main (read-only copy, never committed to) and rebuild.
set -eu
REPO_DIR="${REPO_DIR:-/opt/job-search-agent}"
WEB_DIR="${WEB_DIR:-/var/www/job-dashboard}"
cd "$REPO_DIR"
git fetch --quiet origin main
git reset --quiet --hard origin/main
python3 -I scripts/dashboard.py --out "$WEB_DIR/index.html.tmp" >/dev/null
chmod 644 "$WEB_DIR/index.html.tmp"
mv -f "$WEB_DIR/index.html.tmp" "$WEB_DIR/index.html"
# dashboard.py also writes the other pages into $WEB_DIR/dash/ (each file replaced atomically, stale ones removed)
