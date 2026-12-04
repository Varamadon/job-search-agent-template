#!/bin/sh
# Sync this checkout with origin safely when several sessions work in parallel. Run it instead of a bare
# `git push` at the end of every task (and any time you want the latest main):
#
#   sh scripts/sync.sh            merge the latest main in, push, and (cloud) wait until it has reached main
#   sh scripts/sync.sh --no-push  only merge the latest main in (e.g. right before editing tracker/watchlist)
#
# Exit codes: 0 = done · 1 = merge conflict: the merge is left in progress, the conflicted files are listed;
# resolve them (keep both sessions' work), `git add` them, `git commit --no-edit`, run this again ·
# 2 = pushed, but it is not on main yet (the merge Action failed or is slow): run this again.
#
# Append-only logs merge automatically (.gitattributes, merge=union). Only a plain push to origin is done
# (CLAUDE.md, guard_outbound.py). Commit your work before running it.
cd "$(dirname "$0")/.." || exit 1

push=1
[ "$1" = "--no-push" ] && push=0

if git rev-parse -q --verify MERGE_HEAD >/dev/null; then
  echo "sync: a merge is still in progress. Conflicted files:"
  git diff --name-only --diff-filter=U | sed 's/^/  /'
  echo "      resolve them, git add <files>, git commit --no-edit, then run this again"
  exit 1
fi
if [ -n "$(git status --porcelain --untracked-files=no)" ]; then
  echo "sync: uncommitted changes to tracked files; commit them first (git add -A && git commit -m ...)"
  exit 1
fi

branch="$(git symbolic-ref --short -q HEAD)"
case "$branch" in
  claude/*|ccr-*) cloud=1 ;;
  "") echo "sync: detached HEAD; check out a branch first"; exit 1 ;;
  *) cloud=0 ;;
esac

merge_main() {
  git fetch --quiet origin main || { echo "sync: fetch failed (offline?)"; exit 1; }
  if ! git merge --no-edit --quiet origin/main >/dev/null 2>&1; then
    echo "sync: CONFLICT merging main into $branch. Conflicted files:"
    git diff --name-only --diff-filter=U | sed 's/^/  /'
    echo "sync: resolve them keeping both sessions' work (re-read the file: the other session may have made a"
    echo "      decision you must adapt to, e.g. the Apply-next list), then: git add <files> && git commit --no-edit"
    echo "      && sh scripts/sync.sh"
    exit 1
  fi
}

merge_main
[ "$push" -eq 0 ] && { echo "sync: main merged into $branch (not pushed)"; exit 0; }

if [ "$cloud" -eq 1 ]; then
  git push --quiet -u origin "$branch" || { echo "sync: push failed"; exit 1; }
else
  git push --quiet origin "$branch" || { echo "sync: push rejected (origin moved?); run this again"; exit 1; }
  echo "sync: pushed $branch"; exit 0
fi

# Cloud: the GitHub Action merges the branch into main. Wait for it (up to ~90 s per round), and if main moved in a
# way the Action couldn't merge, merge main in here once more and push again.
head="$(git rev-parse HEAD)"
for round in 1 2; do
  i=0
  while [ $i -lt 18 ]; do
    git fetch --quiet origin main
    if git merge-base --is-ancestor "$head" origin/main; then
      echo "sync: pushed $branch and it is on main"
      exit 0
    fi
    # Branch deleted without our commit on main should not happen; branch still there = Action pending or failed.
    i=$((i + 1)); sleep 5
  done
  [ "$round" -eq 2 ] && break
  echo "sync: not on main after 90 s; merging main in again and re-pushing"
  merge_main
  git push --quiet -u origin "$branch" || { echo "sync: push failed"; exit 1; }
  head="$(git rev-parse HEAD)"
done
echo "sync: pushed, but NOT on main yet: the merge Action failed or is slow. Check the repo's Actions tab; run this again."
exit 2
