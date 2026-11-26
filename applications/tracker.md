# Application tracker

> One row per job worth tracking (score ≥ "maybe", or anything the candidate asked about).
> `job_id` links the job file `jobs/<job_id>.md` and the folder `applications/<job_id>/`.
> Statuses and who may set them: see CLAUDE.md. Keep rows sorted by `updated`, newest first.
> `next_action` always says who does what next ("candidate: submit", "agent: draft", "wait for reply until 2026-12-01").
> Dates in `next_action` show up on the dashboard's "Next 2 weeks".
> `interviewing` = any live conversation with the company. `stage` = furthest stage reached: `applied` · `screen` · `technical` · `final` · `offer`
> (definitions and targets: `strategy/playbook.md` §2). `tier` = A/B from `strategy/watchlist.md` (§3a).
> `channel` = how the process started (fill when status reaches `applied`/`interviewing`): `cold` (applied via careers page/ATS) ·
> `referral` (someone inside put the candidate forward) · `recruiter-in` (inbound recruiter, in-house or agency) · `outreach`
> (candidate wrote to someone first). A trailing `?` = agent's guess, not confirmed. Used by the dashboard's conversion-rate table.
> **Queue** = rows with status `found`/`shortlisted`, ordered by the tier rule in the playbook.

| job_id | company | title | score | status | stage | tier | updated | next_action | applied_on | notes | channel |
|---|---|---|---|---|---|---|---|---|---|---|---|
