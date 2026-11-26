---
description: Daily to-do list - new emails, pipeline by stage vs targets, follow-ups due, next applications from the queue, interview prep and practice for today. Safe for headless runs.
---
Prepare today's job-search to-do list. Read-only except for the files named below. Never send anything.

0. If `config.toml` [setup] done is false, say so in one line at the top and suggest `/setup`; then continue with what exists.
1. Follow the memory protocol in CLAUDE.md; also read `config.toml`, `strategy/playbook.md` (§2 targets, §3a tiers, §4 rules, §5a),
   `strategy/watchlist.md`, `profile/interview-practice.md`, the last 2 files in `log/runs/`.
2. **New emails** — only if read-only Gmail tools are available in this session (search, get thread/message):
   search since the last `/today` run (see `log/today/`) for replies from companies/recruiters, ATS emails
   (greenhouse, lever, ashby, workable, pinpoint…), calendar invitations, rejections. **Apply** what they show to the
   tracker, job files and watchlist: `next_action`, dates, `notes`, interview invites/booked calls →
   `interviewing` + `stage`, new processes → job file + tracker row (with `channel`). Never set `applied` or `offer`
   yourself — list ATS confirmations and offers for the candidate to confirm. **Rejections:** set `rejected` yourself with the cooldown (playbook §4); same for applications
   with no reaction for 14 days since `applied_on`. If Gmail isn't available, say so in one line and skip.
3. **Pipeline:** count live processes per `stage` (`screen`, `technical`, `final`, `offer`) vs targets in the playbook;
   list processes with no update for 7+ days.
4. **Follow-ups due today** (playbook §4 rules): list them; offer to run `/follow-ups` to draft them.
5. **Interviews** — source: `applications/interviews.md` (add rows for any invite found in step 2 or in tracker
   `next_action` that isn't there yet; mark past `scheduled` rows whose notes are missing → ask the candidate for notes).
   - **Today:** for each interview today, the brief **starts** with a `## Today's interviews` section: time (local),
     company, round, who, where the link is, then the refresher's key points (≤10 bullets: so far, keep consistent,
     2–3 likely questions → story, questions to ask, watch out) and the refresher path. Write the refresher first if
     it's missing (interview-prep skill, "Refresher"). If the interview is before this run, still include it.
   - **Next 2 days:** write the refresher if missing (headless is fine: it's prep, not an application).
   - **Next 7 days:** list them; say whether `interview-prep-*.md` / refresher exists; suggest `/prep` and a mock-interview topic.
   - **Yesterday's / past interviews without notes in `applications/<job-id>/interviews.md`:** one item "send me your
     notes from <company> <round>" (and a thank-you note if none is logged).
6. **Next applications:** if any stage is under target, pick the next 3 from the queue (tracker rows `found`/`shortlisted`,
   then watchlist companies with relevant openings) in **tier order** (practice-first rule, A-tier date in `config.toml` if set);
   for each, note whether a referral/contact exists. If the queue is thin, suggest `discover-companies` or `/daily-search`.
7. **Practice for today:** coding problem due (interview-practice.md; number + title + link only, never its pattern/theme), one system-design topic, one story to rehearse
   (a gap from `profile/stories.md`), and any open question from `log/inbox.md` that blocks something.
   **Profile deepening:** one question from `log/inbox.md` → Profile backlog (the most useful for upcoming drafts or
   interviews). Interactive: ask it and save the answer to `profile/` right away. Headless: list it as a to-do item.
8. Run `python3 -I scripts/dashboard.py` to refresh the dashboard.
9. Write the list to `log/today/YYYY-MM-DD.md` as a checklist (max ~15 items, most important first; the
   `## Today's interviews` section from step 5 goes above it and doesn't count) and print it. On interview days the
   printed summary also **starts** with today's interviews (time, company, round, 3–5 key reminders) — it is the
   morning push notification.
   Commit (`today: YYYY-MM-DD`).

Extra instructions from the candidate (may be empty): $ARGUMENTS
