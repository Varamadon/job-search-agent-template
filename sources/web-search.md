# Source: web-search

- **Type:** web search
- **Needs:** WebSearch, WebFetch
- **Frequency:** daily

## How to search
- Build 3–6 queries from `profile/preferences.md` → target roles × locations/remote × key skills,
  e.g. `"senior backend engineer" remote Europe Python`.
- Prefer results on company career pages and ATS hosts (boards.greenhouse.io, jobs.lever.co,
  jobs.ashbyhq.com, *.workable.com, *.recruitee.com, *.personio.de) over aggregators.
- Add the current month/year to bias towards fresh postings; drop results older than the max age.
- Never put the candidate's name or contact details in a query.

## How to extract
- Open the posting with WebFetch. If the page is an aggregator, look for the original
  company/ATS link and use that as `url`.

## Notes
