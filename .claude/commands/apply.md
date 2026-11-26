---
description: Prepare a full application package (CV, cover letter, form answers, checklist) for a job. Never submits.
argument-hint: <job-url or job-id>
---
Prepare an application for: $ARGUMENTS

Follow the memory protocol in CLAUDE.md, then run the `draft-application` skill.
If the argument is a URL, check `jobs/seen.tsv` and `jobs/` first — reuse the existing job file if there is one.
You prepare drafts only. Do not submit, send, or fill in the real form.
Finish with the path to `applications/<job-id>/checklist.md` and the list of open TODOs.
