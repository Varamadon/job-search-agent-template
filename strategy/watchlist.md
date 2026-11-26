# Company watchlist

> Company-first search: relevant companies first, then openings and contacts (`strategy/playbook.md` §3).
> `scripts/ats_scan.py` reads the `ats` + `board` columns (exact values below) to scan job boards.
> **tier**: A top · B good (see playbook §3a). Agent proposes, candidate confirms. A trailing `?` (e.g. `A?`) =
> agent's proposal, not yet confirmed.
> **route** — can this company employ the candidate where they live (`config.toml` [candidate] home)?
> `local` (entity/office in the candidate's country) · `eor` (hires there via an Employer of Record such as Deel /
> Remote / Oyster) · `listed` (postings list the candidate's country, route unknown) · `relocation` (would need a
> move) · `unknown`. Evidence only; `unknown` is fine.
> **ats**: `greenhouse` | `greenhouse-eu` | `lever` | `lever-eu` | `ashby` | `other` · **board**: the board slug from the
> job-board URL (`job-boards.greenhouse.io/<board>`, `jobs.lever.co/<board>`, `jobs.ashbyhq.com/<board>`);
> for `other`, the careers-page domain/path.
> **source**: where the company came from — `candidate`, `startups.gallery`, `web search: …`, `agent knowledge`, `pipeline`.
> **want / fit / loc / stab** (1–5) and **priority** = weighted sum (`config.toml` [watchlist]): orders companies
> *within* a tier. Leave `loc` empty to derive it from `route`. Agent scores, candidate corrects.
> After editing scores or adding rows, run `python3 -I scripts/watchlist_score.py` (recomputes priority, sorts the table).
> **website**: company homepage domain, so names are unambiguous.
> **status**: `watch` · `applied` · `in-process` · `deferred` · `cooldown until YYYY-MM-DD` (playbook §4) · `dropped (reason)`.

## Apply next
Practice first: a few B and A companies at a time, **bottom-up within each tier** (playbook §3a).
The dashboard's "Next to apply" shows the picks below that are still untouched, then refills by the same rule.
Skipped by the refill: unconfirmed tiers (`?`), "no openings" rows and the **Later** list.
<!-- - Company (B) — why now
Later: Dream Co — apply once warmed up -->

| company | tier | route | ats | board | why / fit | contacts / referral | status | last_checked | source | want | fit | loc | stab | priority | website |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
