#!/bin/sh
# One-time setup after cloning YOUR private copy of this repo on a machine.
#   sh scripts/setup-machine.sh
# Safe to run again. It changes only this repo's .git/ config and hooks.
set -e
root="$(git rev-parse --show-toplevel)"
cd "$root"

# Python 3.11+ (tomllib) for config.toml
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)' \
  || echo "WARNING: Python 3.11+ is needed (found $(python3 --version 2>&1)). Scripts fall back to default settings."

# git hooks are not cloned: link them (they rebuild log/dashboard.html after commits and pulls).
for h in post-commit post-merge; do
  ln -sf "../../scripts/githooks/$h" ".git/hooks/$h"
done
chmod +x scripts/githooks/* scripts/hooks/*.sh scripts/agent.sh
echo "linked .git/hooks/post-commit and post-merge"

# Commit identity from config.toml [git] (written by /setup).
name="$(python3 -I scripts/config.py get git.author_name 2>/dev/null || true)"
email="$(python3 -I scripts/config.py get git.author_email 2>/dev/null || true)"
if [ -n "$name" ] && [ -n "$email" ]; then
  git config user.name "$name"; git config user.email "$email"
  echo "git identity: $name <$email>"
else
  echo "git identity: not in config.toml yet (/setup asks for it); using your global git identity for now"
fi

git branch --set-upstream-to=origin/main main >/dev/null 2>&1 || true

case "$(git remote get-url origin 2>/dev/null | tr 'A-Z' 'a-z')" in
  *varamadon/job-search-agent-template*)
    echo
    echo "WARNING: origin is the PUBLIC template repo. Create your own PRIVATE repo first (README → Getting started)."
    ;;
esac

python3 -I scripts/dashboard.py >/dev/null 2>&1 && echo "built log/dashboard.html" || true

cat <<'TXT'

Next: start Claude Code in this folder and run /setup.
Not in git, set up by hand on each machine if you need them:
  - RenderCV for PDF CVs (see cv/rendercv/README.md)
  - .env, .claude/settings.local.json
  - Connectors (Gmail, Drive) in your Claude app, if you want email checks
  - Scheduled runs on ONE machine (or in the cloud) only.
TXT
