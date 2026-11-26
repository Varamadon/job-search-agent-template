# Dashboard server (optional)

Serves the dashboard from your own Linux server, behind a password, so you can see it from any device.
Not needed to use the agent; see `docs/dashboard-hosting.md` for the options without a server.

How the data gets there: you (or a cloud session) push → `main` on GitHub → the server pulls `main` every 5 minutes
with a **read-only** deploy key → rebuilds `/var/www/job-dashboard/index.html` + `dash/*.html` → Caddy serves them.
The server never pushes and never runs the agent.

The pages hold your pipeline, salary targets and notes: never serve them without `basic_auth`.

## Setup (once, as root, on a Debian/Ubuntu server with systemd and Caddy)

1. Copy this folder to the server (or clone your repo there) and run
   `sh deploy/server/setup.sh git@github.com:<you>/<your-private-repo>.git`.
   The first run prints a public key: add it in GitHub → your repo → Settings → Deploy keys, **without** write
   access. Then run `setup.sh` again.
2. DNS: add a record for a subdomain, e.g. `jobs.<your-domain>`, pointing at the server.
3. `caddy hash-password`, then add the block from `Caddyfile.example` to `/etc/caddy/Caddyfile` and run
   `systemctl reload caddy`.

Check: `systemctl list-timers job-dashboard.timer`, `journalctl -u job-dashboard.service -n 20`.

If Caddy runs in Docker (no system Caddy), mount `/var/www/job-dashboard` read-only into the container and add the
same site block to its Caddyfile; run `refresh.sh` from cron instead of the systemd timer if you have no root.

Remove: `systemctl disable --now job-dashboard.timer`, delete the Caddy block, delete the deploy key on GitHub.
