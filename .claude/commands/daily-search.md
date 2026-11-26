---
description: Search enabled sources for new jobs, evaluate them, update tracker and run log. Safe for headless runs.
---
Run the daily job search.

1. Follow the memory protocol in CLAUDE.md (read preferences, dealbreakers, tracker, inbox, decisions).
2. Run the `search-jobs` skill (it calls `evaluate-job` for each new posting).
3. Also mark tracker rows `archived` if their posting is clearly closed (only check rows in `found`/`shortlisted`).
4. Do NOT draft applications in this command.
5. Write the run log `log/runs/$(date +%F).md` and commit (`search: N new, M shortlisted`).
6. Final output: a short summary — new shortlisted jobs (score, company, title, link to job file),
   counts, and any new questions in `log/inbox.md`.

Extra instructions from the candidate (may be empty): $ARGUMENTS
