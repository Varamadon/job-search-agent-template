---
name: setup
description: First-run setup for a new user of this job-search agent - checks the repo is the user's own private copy, imports their CV and other documents, asks a short series of essential questions (proposing answers where it can), fills profile/, config.toml, the playbook and the watchlist, turns on optional features, and finishes with a real job evaluated end to end. Resumable - run /setup again to continue where it stopped. Use when the user runs /setup, when config.toml says setup is not done, or when the user asks how to get started.
---

# Setup

Goal: a **working agent in about 30 minutes**, not a complete profile. The profile keeps growing afterwards:
`/today` asks one question a day from the inbox's Profile backlog, and every draft the user edits teaches
`profile/voice.md`. So ask only what the agent needs to search, score and draft honestly; queue the rest.

Interactive only. In a headless run, don't start setup: add "Run /setup" to `log/inbox.md` and stop.

## How to run it
- **Documents before questions.** Anything the user can paste or attach (CV, LinkedIn PDF export, an old tracker
  spreadsheet, a job posting they liked) answers questions without asking them. Ask for documents first.
- **Propose, don't interrogate.** After the import, draft answers and ask the user to confirm or correct
  ("From your CV: target *Senior Backend Engineer*, *Platform Engineer*. Right?"). Offer defaults for everything
  that has a sensible one (weights, targets, cooldowns) and accept "ok".
- **Small batches.** One step per message, 2–4 questions, numbered so the user can answer "1. yes 2. Berlin 3. …".
  Where the AskUserQuestion tool is available, use it for choice questions (work mode, cover letters, features);
  free-text answers go in chat.
- **Save after every step**, before asking the next batch (files are the only memory). Tick the step in
  `log/setup.md` and show a one-line "saved: …" summary.
- **Never invent facts** (CLAUDE.md hard rule 2). Unknowns become `[[TODO: ask candidate — …]]` + a Profile backlog item.
- **Resumable.** The user can stop any time ("let's continue tomorrow"). Commit at the end of each step, so nothing is lost.
- **Privacy.** Say once, early: everything stays in their private repo; web searches use role/skill/location
  keywords only, never their name or contact details.

## Step 0 — Where are we? (always first)
1. Run `python3 -I scripts/doctor.py` and read `log/setup.md`. Continue from the first unticked step; tell the user
   in one line what's done and what's next. If everything is ticked, say so and offer: redo a step, or `/today`.
2. **Repo safety.** If `origin` is the public template repo (doctor says so), stop before writing anything personal:
   explain how to make their own **private** copy (README → Getting started), and continue only after they've done it
   or explicitly want to work local-only for now (then: no pushes, note it in `log/setup.md`).
3. **Commit identity.** Ask for the name and email to author commits with (suggest the GitHub noreply address, so their
   real email stays out of the history) → `config.toml` [git]; run `sh scripts/setup-machine.sh` (links the hooks,
   applies the identity).

## Step 1 — Documents
Ask for: their CV (PDF, DOCX or pasted text; a LinkedIn "Save to PDF" export works too), and optionally: an existing
job-search spreadsheet / tracker, interview stories they've written down, 1–2 texts they wrote and like (cover letter,
LinkedIn about, an answer to an application question), postings they liked or applied to.
- Run the import part of the `build-profile` skill: originals to `profile/raw/` (+ row in `raw/README.md`), facts to
  `cv.md`, `skills.md` (with evidence), `achievements.md` (numbers only where the document has them), texts to
  `voice.md` → Samples with first observations.
- An existing tracker → rows in `applications/tracker.md` for live processes (status, stage, channel; `applied` only
  for ones the user confirms they applied to) and `jobs/seen.tsv` for every URL. Companies → watchlist (Step 6).
- No CV at hand? Offer: paste LinkedIn experience as text, or a 10-minute interview (roles, dates, 2–3 bullets each).
- Set each touched profile file's `status:` to `draft`. Show what was extracted as a short list and ask for
  corrections (wrong dates, titles, missing roles). Unclear items → `log/inbox.md`.

## Step 2 — What you want (→ `preferences.md`, `config.toml` [ats_scan])
Propose from the CV, then ask:
1. Target roles in order, and level (e.g. Senior; Staff where the scope fits; not mid-level).
2. What makes a job exciting for you — the one or two things that drive "want" (domain, product, tech, mission, team)?
3. What do you want less of / not at all (roles, tasks, stacks)?
4. Long-term direction (e.g. team lead, staff IC, founder) — optional.
Then write: Target roles, What drives "want", Search keywords (positive / weak fit), Role content. Rewrite
`config.toml` [ats_scan] include / exclude as title regexes from the target roles and the "not at all" list (show them).

## Step 3 — Where and how (→ `preferences.md`, `config.toml` [candidate])
1. Where do you live and work from (city, country)? Time zone? → `home`, `timezone` (IANA name).
2. Work mode: remote / hybrid (how many days, which cities) / on-site; relocation: no / for the right role / yes
   (where to, where not)? Is there an order of preference (e.g. local company > remote with my country eligible > relocation)?
3. Work authorisation: where can you work without sponsorship? Anything tied to an employer (e.g. a permit that a
   new employer must take over)? → Work authorisation section; `needs_work_permit`.
Explain the watchlist `route` column in one sentence, in their terms ("can this company employ you in <country>?").

## Step 4 — Money and no-gos (→ `preferences.md`, `dealbreakers.md`, `strategy/offer-checklist.md`)
1. Compensation: target and walk-away (gross/year, currency); employee vs contractor; equity matters?
2. Dealbreakers — propose a list from Steps 2–3 (industries, on-site, level, pay below walk-away), ask what to add,
   and which items are only "strong negatives" (lower the score, don't auto-reject).
3. Cover letters: always / only when the posting asks / never? CV: length, photo, language.
4. Is the search public (OK to use work contacts) or confidential? Anything that must never be mentioned
   (reason for leaving, health, internal project names)? → `stories.md` → Sensitive, `preferences.md` → Search visibility.
Copy the must-haves (route, walk-away, start date) into `strategy/offer-checklist.md`.

## Step 5 — Timeline and pace (→ `config.toml` [search] [targets] [practice], tracker)
1. How urgent is it: do you need an offer by a date? → `offer_target` (empty if none). Notice period, earliest start.
2. Any processes already running (applied, interviews booked, recruiters talking to you)? → tracker rows with
   `stage` and `channel`, interview dates → `applications/interviews.md`.
3. Coding interviews in which language? How much practice per week is realistic (coding problems, system-design
   sessions)? → [candidate] coding_language, [practice] (start = today).
Then propose, as one compact table, the playbook defaults: stage targets (5 screen / 3 technical / 2 final, scaled down
for a relaxed search), tier rules, cooldowns (1 / 3 / 6 months), follow-up timing, watchlist cap (70) and
`top_tier_start` (about 2–3 weeks after the first interviews, if there's a deadline). Scoring weights for
`evaluate-job` (`preferences.md` → Scoring weights), adjusted to what they said matters. Save what they accept; set
the playbook's `status: tuned` if they changed anything.

## Step 6 — Seed the watchlist (→ `strategy/watchlist.md`)
1. Ask for 5–15 companies: dream companies, ones they'd be happy at, ones they're already in touch with, and
   contacts they have there (ex-colleagues → `contacts / referral`).
2. Add each with tier `A?`/`B?`, route, ATS board (check the board exists), scores, source `candidate`; run
   `python3 -I scripts/watchlist_score.py`. Fill "Apply next" with a first proposal (bottom-up per tier).
3. Offer to run `discover-companies` now (10–20 min, adds ~20–40 companies) or later (add it to `log/inbox.md`).
   Ask whether they know discovery sources worth adding (a local tech-employer list, a newsletter) → `sources/`.

## Step 7 — Optional features (ask as one multi-select; do only what they pick)
- **Email checks** — read-only Gmail so `/today` picks up replies, invites and rejections: in claude.ai/code or the
  desktop app, add the Gmail connector in the Claude settings (the agent can't do it). Local CLI: `docs/google-integration.md`.
- **Daily morning brief** — a scheduled `/today`: cloud scheduled task (template in `deploy/scheduled-daily-check.md`;
  the agent can create it if the scheduling tools are available, with their repo name, time zone and time), or cron
  with `scripts/agent.sh -p "/today"` on an always-on machine. One machine only.
- **Dashboard** — how they'll look at it (`docs/dashboard-hosting.md`): local file (default), `--serve` on localhost,
  a private claude.ai artifact, or their own server. Build it now: `python3 -I scripts/dashboard.py`.
- **PDF CVs** — write `cv/rendercv/cv.yaml` from `profile/cv.md` (replace the example; keep the structure), pick a
  design, and tell them how to install RenderCV (`cv/rendercv/README.md`).
- **Several machines / cloud sessions** — explain the sync (README → Using it from several machines).
Not chosen → one line each in `log/inbox.md` under "Later (optional)".

## Step 8 — First win
Ask for one real posting they're curious about (URL or pasted text). Create the job file, run `evaluate-job`, and
walk them through the result in 5 lines: score per dimension, verdict, gaps, strongest angles. Ask whether the score
feels right; if not, adjust weights or dealbreakers now (that's the cheapest moment). Offer `/apply` for it.

## Step 9 — Finish
1. **Profile backlog** in `log/inbox.md` → "Profile backlog": the most valuable missing pieces, one line each, most
   useful first: achievement numbers for the top 3 roles; interview stories for the gaps in `stories.md`;
   1–2 voice samples if none; skills without evidence; anything left as `[[TODO`.
2. `config.toml` [setup] `done = true`; all steps ticked in `log/setup.md`; `log/decisions.md` gets one line per lasting
   choice (e.g. "cover letters only when asked").
3. Run `python3 -I scripts/doctor.py` and fix anything quick it still flags; rebuild the dashboard.
4. Append to `log/runs/YYYY-MM-DD.md`, commit (`setup: profile, config, N companies`) and push.
5. Tell them what happens next, in 5 lines:
   - every morning: `/today` (or the scheduled brief) — one to-do list, one profile question;
   - found a job: `/apply <url>` → drafts + `checklist.md`; you submit;
   - interview booked: tell the agent, then `/prep <job-id>`; practice: "mock interview, system design";
   - weekly: `/weekly-review`;
   - anything changes ("I got rejected by X", "I moved to Lisbon"): just say it, the agent updates the files.

## Output
`profile/*` (status `draft`), `config.toml`, `strategy/playbook.md` (if tuned), `strategy/watchlist.md`,
`strategy/offer-checklist.md`, `applications/tracker.md` (existing processes), `log/setup.md` (progress),
`log/inbox.md` (Profile backlog, Later), `log/decisions.md`, `log/runs/YYYY-MM-DD.md`, commits pushed.
