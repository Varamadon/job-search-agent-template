# Daily job-search check — cloud scheduled task (optional)

A scheduled `/today` run every morning: reads new emails (if the Gmail connector is on), updates the tracker,
writes today's to-do list and interview refreshers, pushes, and sends you the summary. The `setup` skill can create
it for you if the scheduling tools are available in your Claude session; otherwise create it in claude.ai/code →
Scheduled tasks. Fill in the placeholders.

- **Name:** Daily job-search check
- **Repository:** `<you>/<your-private-repo>`
- **Schedule:** every day (or weekdays), e.g. 08:40 your time (cron `CRON_TZ=<Your/Timezone> 40 8 * * *`)
- **Each run:** a new session
- **Connectors:** Gmail, optionally Google Drive (read-only use; the prompt forbids sending, drafting and labelling)
- **Notifications:** push on (optional)

Alternative without the cloud: cron on an always-on machine, `scripts/agent.sh -p "/today"` (README → Scheduled runs).
Run scheduled jobs on **one** machine or in the cloud, never both.

## Prompt

```
Daily job-search check (headless, nobody will answer questions).

Work in the repository <you>/<your-private-repo>. If it isn't checked out in this session, attach and clone it.
Follow its CLAUDE.md exactly: pull first, the memory protocol, the hard rules (never send or submit anything; email
is read-only for you: no replies, no drafts, no labels), headless mode, and the git rules for cloud sessions (commit
as the author in config.toml, push only to this session's branch).

Then run the /today command (.claude/commands/today.md) for today's date. In short:
1. Search email since the last log/today/ file for replies from companies and recruiters, ATS emails, calendar
   invites and rejections, and apply them to applications/tracker.md, the job files and strategy/watchlist.md:
   rejections → rejected with the cooldown (playbook §4); invites or booked calls → interviewing + stage + a row in
   applications/interviews.md; new processes → job file + tracker row with channel; dates, next_action and notes.
   Applications with no reaction for 14 days since applied_on → rejected ("no response").
   Never set applied or offer yourself: list those for the candidate in log/inbox.md. If email tools aren't
   available in this session, say so at the top of the summary and in log/inbox.md.
2. Interviews (applications/interviews.md): for any interview today or in the next 2 days without a refresher, write
   applications/<job-id>/refresher-<date>.md (interview-prep skill, "Refresher" section). For past interviews without
   notes, ask the candidate for notes.
3. Write today's to-do list to log/today/YYYY-MM-DD.md (on interview days it starts with a "Today's interviews"
   section) and the summary to log/runs/YYYY-MM-DD.md, put questions in log/inbox.md, rebuild the dashboard
   (python3 -I scripts/dashboard.py), commit and push.
4. End with a short summary. On a day with an interview, START it with each of today's interviews: time, company,
   round, who, where the link is, and the 3–5 most important reminders from the refresher. Then: what changed in the
   pipeline, interviews in the next 7 days, what needs the candidate today.
```
