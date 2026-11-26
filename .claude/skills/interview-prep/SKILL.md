---
name: interview-prep
description: Prepare the candidate for an interview at a specific company - company research, likely questions, answer outlines from their own stories, questions to ask. Use for /prep or when an interview is scheduled.
---

# Interview prep

## Read first
- `jobs/<job-id>.md`, `applications/<job-id>/` (what was actually sent!)
- `companies/<company-slug>.md`
- `profile/achievements.md`, `profile/stories.md`, `profile/cv.md`, `profile/preferences.md`
- `applications/<job-id>/interviews.md` if earlier rounds happened
- `applications/interviews.md` (schedule: date, time, who, format)

## Steps
1. Ask (or read from the tracker/inbox) the interview stage, format, interviewers and date.
   In headless mode, prepare a generic first-round pack.
2. **Company brief** (update `companies/<slug>.md`): product, business model, size, funding /
   financials, recent news (last 6 months), tech stack / ways of working, culture signals,
   Glassdoor-style concerns. Cite sources with dates.
3. **Likely questions**: 10–15, mixed: role-specific/technical from the posting, behavioural,
   motivation ("why us", "why leave"), and the candidate's weak spots (gaps from the evaluation).
4. **Answer outlines**: for each, pick a story from `stories.md` / `achievements.md`
   (STAR bullets, not scripts). No invented stories — if none fits, flag it and add a question to `log/inbox.md`.
5. **Questions to ask them**: 5–8, specific to this company and stage.
6. **Logistics & reminders**: salary expectations and how to phrase them, things not to
   say, what was claimed in the application (keep consistent).

## Output
- `applications/<job-id>/interview-prep-<stage>.md`
- **Schedule:** every interview round the agent learns about (email invite, candidate in chat) gets a row in
  `applications/interviews.md` (date, local time, company, job_id, stage, round, with, format, status).
- **Refresher** `applications/<job-id>/refresher-<YYYY-MM-DD>.md` — one page the candidate reads the morning of the
  interview. Written by `/today` ~2 days before (or by `/prep`), refreshed if new info arrives. Frontmatter
  `date`, `time`, `stage`, `round`. Sections, short bullets only:
  1. **Logistics** — time (candidate's local time), format, where the link is, what to have ready, length.
  2. **Who** — interviewers and what's known about them (public info only, with source).
  3. **Company in 30 seconds** — product, size, recent news (dated), why you're interested (from your own words).
  4. **So far** — earlier rounds from `interviews.md`: what they asked, where you struggled, what they said next.
  5. **Keep consistent** — what you already told them / sent: salary figure, notice period, location, CV claims.
  6. **Likely questions → story** — 5–8 questions, each mapped to a story from `stories.md` / `achievements.md`.
  7. **Ask them** — 3–5 questions for this round.
  8. **Watch out** — weak spots, things not to say, red flags to probe.
  Facts only from `profile/`, the application folder, `companies/` and cited sources; gaps as `[[TODO: …]]`.
  Also add the refresher path to the schedule row and link it from the company file's "Our history" section.
- **After the interview**, when the candidate tells you how it went (rough notes or chat), write them into
  `applications/<job-id>/interviews.md` (template `applications/_interviews-template.md`), set the schedule row to
  `done`, update the tracker (`stage`, `next_action`), and put lasting learnings about the company (people, process,
  culture, stack) into `companies/<slug>.md` → "Our history with them". Suggest a thank-you note (`outreach`).
