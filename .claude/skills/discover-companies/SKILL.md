---
name: discover-companies
description: Company-first discovery - find companies that match the candidate's target roles and interests and add them to strategy/watchlist.md with tier, hiring route (can they employ the candidate where they live), job-board slug and the source each came from. Works through the candidate's suggestions and the discovery sources in sources/sources.md first, then web search. Use whenever the candidate asks to find, add or expand companies / the watchlist, weekly, or when the queue is thin. Finds companies only - not job openings.
---

# Discover companies

The output of this skill is **companies**, not jobs. The watchlist should be big enough to give options when
processes fail, but **capped** (`config.toml` [watchlist] cap, default 70) at untouched companies (rows with status
`watch`, no application yet; companies applied to, in process with or in cooldown with don't count). Past that it
stops being a shortlist and becomes noise. So each run *refines* the list rather than only growing it: a strong new
find replaces the weakest existing one.

## The cap: how to make room
When adding would take the untouched list past the cap, drop the lowest-priority rows instead of skipping good finds:
- **Never drop**: companies with a live process or application (`in-process`, `applied`, `deferred`), tiers the
  candidate confirmed (no `?`), companies the candidate suggested, rows in `cooldown`.
- **Tier C isn't added** (playbook §3a). If a find would only be C, list it under Not added.
- **Drop first**: agent-proposed `B?` with route `relocation`/`unknown` and weak fit. Compare like with like: a new
  company only replaces one with a clearly lower `priority` score.
- Dropping = set status to `dropped (cap YYYY-MM-DD: <reason>)`; don't delete the row — it keeps the dedup history so
  the company isn't rediscovered next run.
- List every drop in the run log and summary, so the candidate can veto it.
- If nothing new beats the weakest row, add nothing. That's a fine outcome for a refinement run.

## Read first
- `strategy/watchlist.md` (dedup, column format), `strategy/playbook.md` §3 and §3a (tiers)
- `profile/preferences.md` (target roles, "What drives want", location, work authorisation), `profile/dealbreakers.md`
- `config.toml` [candidate] home, `log/decisions.md`
- `log/inbox.md` — companies the candidate suggested go in first, whatever the source
- `sources/sources.md` → rows marked `yes (discovery)`, and each one's source file

## Sources, in priority order
1. **Candidate's suggestions** — companies named in the request or in `log/inbox.md`. Add them all (unless a
   dealbreaker applies; then say why).
2. **Discovery sources** enabled in `sources/sources.md`, in table order (e.g. startups.gallery). They surface
   smaller, well-funded companies the agent wouldn't think of from memory — the part of the list that's hardest to
   build any other way. Some need connectors (e.g. a Drive sheet): load deferred tools with ToolSearch before
   deciding they're unavailable.
3. **Local employers** — web search for product companies with engineering where the candidate lives
   (`config.toml` [candidate] home), if local jobs are wanted (`preferences.md` → Location).
4. **Web search** — companies in the candidate's target domains hiring in the candidate's region / remote.
5. **Agent's own knowledge** — allowed last, to fill obvious gaps (well-known leaders in the domain).
   Label these honestly as `agent knowledge`.

Finish sources 1–2 before moving to 3–5. If you can't use one (tool missing, site down, ran out of time), that's
acceptable — but say so explicitly in the run log and the summary, with the reason. A silent skip hides from the
candidate that their sources weren't checked. Starting from your own knowledge produces a list of famous names only.

## For each company
- **Fit**: does it hire for the target roles in `preferences.md`, at the candidate's level?
- **Route** from evidence only (playbook, watchlist legend): office/entity in the candidate's country, the country in
  job locations, EOR mentions (Deel, Remote.com, Oyster) → `local` / `eor` / `listed` / `relocation` / `unknown`.
  `unknown` is fine. If the candidate needs no permit for a region (e.g. an EU citizen in the EU), "remote <region>"
  postings count as `listed`.
- **ATS + board slug** (`greenhouse` / `greenhouse-eu` / `lever` / `lever-eu` / `ashby` / `other`) — checking that the
  board exists is fine; it's what lets the candidate and scripts find openings later. Don't list or evaluate the
  openings themselves.
- **Tier proposal** with a trailing `?` (`A?` / `B?`; C means don't add), using §3a: want × fit, then route,
  stability, brand.
- **Website**: the company's homepage domain in the `website` column (open it to confirm it's the right company).
- **Scores**: `want`, `fit`, `stab` 1–5 (leave `loc` empty, it's derived from the route); then run
  `python3 -I scripts/watchlist_score.py` so the priority is computed and the table re-sorted.
- **Source**: where you found it — `candidate`, `startups.gallery`, `<source name>`, `web search: <short query or site>`,
  `agent knowledge`. If several, name the first one.

## Skip (don't add)
Dealbreaker industries; agencies/outsourcing shops and recruiter posts with no client named (unless the candidate
asks); the candidate's current employer; companies in cooldown (note the cooldown instead); duplicates of existing
rows (dedup by company name, including renames). Record skipped companies with the reason — the candidate may disagree.

## Write
1. Append rows to `strategy/watchlist.md`: status `watch`, `last_checked` today, `source` filled in,
   `why / fit` one line saying why it's on the list.
2. Append to `log/runs/YYYY-MM-DD.md`:
   - **Sources checked** — one line per source: used (how many companies it gave) or skipped (why).
   - **Companies added** — a table: `company | tier? | route | source | why`.
   - **Not added** — company and reason.
   - **Dropped for the cap** — company, old tier, what replaced it and why. End with the untouched count (≤ cap).
3. Add one batch question to `log/inbox.md`: "Confirm tiers for: …" (plus any skipped source the candidate could unblock).
4. Commit: `discover: +N companies (<sources used>)`.

## Summary to the candidate
Same structure as the run log, shortened: sources checked/skipped, the added companies grouped by source with tier
and one-line reason, what was not added and why, what was dropped for the cap, and the untouched count. No job openings.
