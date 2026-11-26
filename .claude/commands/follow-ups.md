---
description: Find follow-ups that are due (nudges, thank-you notes, status checks) and draft them into files for the candidate to send. Never sends.
---
Find and draft due follow-ups. **Drafts only — the candidate sends everything (CLAUDE.md hard rule 1).**

1. Read the tracker, `strategy/playbook.md` §4 (follow-up timing), job files and `applications/*/` for context,
   and `applications/outreach.md` for earlier messages.
2. Due items: cold application with a known contact and 10+ working days of silence; interview done with no
   thank-you yet (within 24h); stage silence 5+ working days; recruiter conversations with an agreed update date
   (e.g. "update end of November"); applications with no reaction for 14 days → set `rejected` ("no response") with the cooldown (playbook §4).
3. For each, use the `outreach` skill to draft a short message (channel: email or LinkedIn, recipient from the
   tracker/job file, in the candidate's voice — `profile/voice.md`). Save to
   `applications/<job-id>/followup-YYYY-MM-DD.md` and log it in `applications/outreach.md` with status `drafted`.
4. Print a list: who, why, where the draft is. Update tracker `next_action` (e.g. "candidate: send nudge draft").
   Commit (`follow-ups: N drafted`).

Extra instructions: $ARGUMENTS
