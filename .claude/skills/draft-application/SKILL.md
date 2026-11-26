---
name: draft-application
description: Prepare a complete application package for one job (tailored CV, cover letter, form answers, submission checklist) for the candidate to review and submit themself. Use for /apply or "prepare my application for X".
---

# Draft an application

**You prepare; the candidate submits.** Never fill in or submit the real application form,
never send emails, never create an account on the job site (CLAUDE.md hard rule 1).

## Read first
- Everything in `profile/`
- `jobs/<job-id>.md`; `companies/<company-slug>.md`; `applications/tracker.md`; `log/inbox.md`

## Steps
1. If there is no job file yet, create it and run `evaluate-job`. If the verdict is
   `weak` or a dealbreaker, stop and tell the candidate why before drafting (in headless
   mode: skip drafting, note it in the inbox).
2. Create `applications/<job-id>/` and set status `drafting` (job file + tracker).
3. Run `tailor-cv` → `cv.md`, `cv-notes.md`.
4. Run `cover-letter` → `cover-letter.md` (skip only if the posting says no letter).
5. **Form answers** → `answers.md`. Read the posting / apply page (read-only) for the
   questions. For each: the question verbatim, the draft answer, character limit if any.
   Standard ones too: salary expectation (from `preferences.md`), notice period, work
   authorisation, relocation, "why us", "how did you hear". Facts from `profile/` only;
   unknowns as `[[TODO: …]]`.
6. **Checklist** → `checklist.md`: apply URL, what to upload (which file), fields to paste
   (pointing to `answers.md`), deadline, anything the candidate must decide, all TODOs.
7. Self-review the package against the posting: every requirement addressed or
   consciously skipped; no invented facts; consistent dates and titles across files.
8. Set status `ready` only if no blocking TODOs remain; otherwise stay `drafting` and
   list the blockers in `log/inbox.md`.

## Output
`applications/<job-id>/`: `cv.md`, `cv-notes.md`, `cover-letter.md`, `answers.md`,
`checklist.md`, `notes.md`. Tracker row updated. Short summary to the candidate with the
path to `checklist.md`.
