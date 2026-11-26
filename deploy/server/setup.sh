#!/bin/sh
# One-time setup of the dashboard mirror on a Linux server (Debian/Ubuntu, systemd, Caddy).
# Run as root:  sh setup.sh git@github.com:<you>/<your-private-repo>.git
#               (run it again after adding the deploy key; it is idempotent)
#
# What it does: creates a locked-down user `jobdash`, gives it a READ-ONLY GitHub deploy key,
# clones the repo into /opt/job-search-agent, and installs a systemd timer that every 5 minutes
# pulls main and rebuilds the dashboard into /var/www/job-dashboard/index.html for Caddy to serve.
# Nothing is ever pushed from the server.
set -eu

REPO_SSH="${1:-${REPO_SSH:-}}"
[ -n "$REPO_SSH" ] || { echo "usage: sh setup.sh git@github.com:<you>/<your-private-repo>.git"; exit 1; }
APP_USER="jobdash"
REPO_DIR="/opt/job-search-agent"
WEB_DIR="/var/www/job-dashboard"
HERE="$(cd "$(dirname "$0")" && pwd)"

command -v git >/dev/null && command -v python3 >/dev/null || apt-get install -y git python3

id "$APP_USER" >/dev/null 2>&1 || useradd --system --create-home --home-dir "/home/$APP_USER" --shell /usr/sbin/nologin "$APP_USER"
KEY="/home/$APP_USER/.ssh/id_ed25519"
if [ ! -f "$KEY" ]; then
  install -d -m 700 -o "$APP_USER" -g "$APP_USER" "/home/$APP_USER/.ssh"
  sudo -u "$APP_USER" ssh-keygen -q -t ed25519 -N "" -C "job-dashboard-readonly" -f "$KEY"
  sudo -u "$APP_USER" sh -c "ssh-keyscan -t ed25519 github.com >> /home/$APP_USER/.ssh/known_hosts 2>/dev/null"
fi

if ! sudo -u "$APP_USER" git ls-remote "$REPO_SSH" >/dev/null 2>&1; then
  echo
  echo "Add this key on GitHub: repo Settings > Deploy keys > Add deploy key"
  echo "(title: job-dashboard server, leave 'Allow write access' UNTICKED), then run this script again:"
  echo
  cat "$KEY.pub"
  exit 1
fi

if [ ! -d "$REPO_DIR/.git" ]; then
  install -d -m 700 -o "$APP_USER" -g "$APP_USER" "$REPO_DIR"
  sudo -u "$APP_USER" git clone --quiet "$REPO_SSH" "$REPO_DIR"
fi
install -d -m 755 -o "$APP_USER" -g "$APP_USER" "$WEB_DIR"

install -m 644 "$HERE/job-dashboard.service" /etc/systemd/system/job-dashboard.service
install -m 644 "$HERE/job-dashboard.timer" /etc/systemd/system/job-dashboard.timer
systemctl daemon-reload
systemctl enable --now job-dashboard.timer
systemctl start job-dashboard.service
ls -l "$WEB_DIR/index.html"
echo "OK. Now add the Caddy site block from $HERE/Caddyfile.example and reload Caddy."
