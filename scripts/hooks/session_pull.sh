#!/bin/sh
# SessionStart hook: sync with your private GitHub repo before the agent reads its memory files.
# If you use the repo from more than one machine (or from claude.ai/code), always start from the latest pushed state.
# Never fails the session; prints a one-line status that Claude sees as context.
#
# Cloud sessions (claude.ai/code) run on their own claude/... or ccr-... branch and may push only to that
# branch. There we pull main into it instead; .github/workflows/merge-claude-branches.yml merges the pushed
# branch back into main.
cd "${CLAUDE_PROJECT_DIR:-$(dirname "$0")/../..}" || exit 0

# Setup reminder: config.toml [setup] done = false until /setup has run.
done_flag="$(python3 -I scripts/config.py get setup.done 2>/dev/null)"
[ "$done_flag" = "true" ] || echo "setup: not finished. Tell the user to run /setup (or continue it) before other work."

# Commits are authored as the candidate (config.toml [git]), not as "Claude" or a work account.
# Repo-local config, so it wins over any global identity on PCs and in cloud sessions.
name="$(python3 -I scripts/config.py get git.author_name 2>/dev/null)"
email="$(python3 -I scripts/config.py get git.author_email 2>/dev/null)"
[ -n "$name" ] && git config user.name "$name"
[ -n "$email" ] && git config user.email "$email"

git remote get-url origin >/dev/null 2>&1 || { echo "git: no origin remote, skipped pull"; exit 0; }
case "$(git remote get-url origin | tr 'A-Z' 'a-z')" in
  *varamadon/job-search-agent-template*) echo "git: WARNING origin is the public template repo. Personal data must go to the user's own PRIVATE repo: tell the user (README → Getting started) before committing anything. (Ignore if you are maintaining the template itself.)";;
esac

branch="$(git symbolic-ref --short -q HEAD 2>/dev/null)"
before="$(git rev-parse HEAD 2>/dev/null)"
case "$branch" in
  claude/*|ccr-*)
    cloud=1
    out="$(git pull --no-rebase --no-edit --autostash --quiet origin main 2>&1)"; rc=$? ;;
  *)
    cloud=0
    out="$(git pull --ff-only --autostash --quiet 2>&1)"; rc=$? ;;
esac

if [ "$rc" -eq 0 ]; then
  after="$(git rev-parse HEAD 2>/dev/null)"
  if [ "$before" = "$after" ]; then
    echo "git: pulled, already up to date"
  else
    echo "git: pulled $(git rev-list --count "$before..$after") new commit(s) from origin (made elsewhere): re-read files, don't rely on anything older"
  fi
else
  echo "git: PULL FAILED, files may be stale. Tell the candidate before doing anything else. Error: $(echo "$out" | tail -n 3 | tr '\n' ' ')"
fi

if [ "$cloud" -eq 1 ]; then
  echo "git: cloud session on $branch (main pulled in). Sync with \`sh scripts/sync.sh\` (merges main in, pushes, waits until it is on main). Other sessions may run in parallel."
else
  ahead="$(git rev-list --count '@{u}..HEAD' 2>/dev/null || echo 0)"
  [ "$ahead" -gt 0 ] 2>/dev/null && echo "git: $ahead local commit(s) not pushed yet: run \`sh scripts/sync.sh\`"
fi
exit 0
