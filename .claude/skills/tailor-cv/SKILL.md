---
name: tailor-cv
description: Produce a CV version tailored to one job, using only facts from profile/. Use when preparing an application or when asked to adapt the CV for a posting.
---

# Tailor the CV

## Read first
- `jobs/<job-id>.md` (posting + evaluation: gaps and angles)
- `profile/cv.md` (source of truth), `profile/skills.md`, `profile/achievements.md`
- `profile/preferences.md` (CV format preferences: length, language, photo, etc.)

## Rules
- **Only facts from `profile/`.** You may reorder, select, shorten, rephrase and mirror the
  posting's vocabulary where it honestly describes the same thing. You may not add
  employers, titles, dates, degrees, numbers, tools or skills that aren't in the profile.
- Missing but relevant fact → `[[TODO: ask candidate — …]]` + question in `log/inbox.md`.
- Keep dates, titles and employers identical to `cv.md`.
- Default: 1 page for < 10 years' experience, max 2 pages otherwise (unless preferences say otherwise).

## Steps
1. Extract the posting's top 5–8 requirements and keywords.
2. Map each to evidence in the profile (or mark as gap).
3. Write a 2–3 line summary aimed at this role.
4. Order and select bullets: most relevant first; each bullet = action + scope + result (numbers from `achievements.md`).
5. Skills section: requirements the candidate actually has, using the posting's terms.
6. Self-check: every line traceable to a profile file? any keyword stuffing? any TODOs left?

## Output
- `applications/<job-id>/cv.yaml` — a copy of `cv/rendercv/cv.yaml` (RenderCV 2.8 format) with the
  tailored content. Keep the `cv:` structure, contact block and `settings`; set `current_date` to today.
  Never put internal project codenames in it (see `profile/stories.md` → Sensitive).
  Rendering is optional and only if the venv exists (see `cv/rendercv/README.txt`):
  `rendercv render applications/<job-id>/cv.yaml --design cv/rendercv/designs/<design>.yaml --output-folder applications/<job-id>/build`
  Default design: the one named in `profile/preferences.md` → Application preferences (ask if unset).
- `applications/<job-id>/cv.md` — the same content as readable Markdown (for review and copy-paste).
- `applications/<job-id>/cv-notes.md`: requirement → evidence map, what was cut and why, open TODOs.
