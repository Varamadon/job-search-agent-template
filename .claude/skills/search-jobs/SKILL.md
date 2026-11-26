---
name: search-jobs
description: Find new job postings from the enabled sources in sources/, dedupe them, and create job files. Use for daily searches or when asked to look for jobs.
---

# Search jobs

## Read first
- `profile/preferences.md`, `profile/dealbreakers.md`
- `sources/sources.md` and each enabled `sources/<name>.md`
- `jobs/seen.tsv`, `applications/tracker.md`
- `log/decisions.md` (e.g. companies or sources already ruled out)

## Steps
0. **Watchlist boards first:** run `python3 -I scripts/ats_scan.py` and treat rows marked `new` as
   candidate postings (company-first strategy, `strategy/playbook.md` §3). Update `last_checked` in the watchlist.
1. Then, for each other source with `enabled: yes` (job sources, not discovery-only ones), follow its source file.
   Build queries from the target roles, keywords and locations in `preferences.md`.
   Queries contain role/skill/location keywords only — never the candidate's name or contact data.
2. For each result, open the posting (WebFetch) and get: company, title, location /
   remote policy, salary if stated, posting date, apply URL, full description.
3. **Dedup**: skip if the URL is in `jobs/seen.tsv`, or the same company + similar title is
   already in the tracker or `jobs/`. If it's a repost on another board, add the new URL
   to the existing job file under `sources:` instead.
4. Append every URL you looked at to `jobs/seen.tsv`
   (`date<TAB>url<TAB>job-id-or-"-"<TAB>note`), including rejected ones.
5. **Quick filter** on dealbreakers. A clear dealbreaker → still create the job file with
   `status: skipped` and the reason (so it isn't re-evaluated), no tracker row needed.
6. For the rest, create `jobs/<job-id>.md` from `jobs/_template.md` with the posting
   verbatim under `## Original posting`, then run the `evaluate-job` skill on it.
7. Stop at the per-run limit in `config.toml` [search] max_new_jobs_per_run (default 15 new jobs evaluated);
   skip postings older than max_posting_age_days.

## Output
- Job files, `seen.tsv` rows, tracker rows for evaluated jobs (`found` / `shortlisted` / `skipped`).
- Summary in `log/runs/YYYY-MM-DD.md`: sources searched, queries used, counts
  (seen / new / skipped / shortlisted), and the shortlisted jobs with score and one-line reason.
- If a source failed or returned junk, note it in the run log and in `sources/<name>.md` under `## Notes`.
