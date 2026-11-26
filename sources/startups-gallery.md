# Source: startups-gallery (company discovery)

- **Type:** curated directory of startups + startup job board (https://startups.gallery/)
- **Needs:** WebFetch (public pages, no login). No API/export known — read HTML pages.
- **Frequency:** weekly, via the `discover-companies` skill
- **Use for:** finding **companies** for `strategy/watchlist.md` (company-first). Jobs come later from their boards.

## What's there
- Company entries: name, one-line description, industry tag, funding stage, work type (Remote/Onsite/Hybrid),
  "Based in <city>"; detail pages at `/companies/<slug>`.
- Jobs page `/jobs`: title, company, location, posted date, direct link to the employer's ATS (Ashby/Greenhouse/Lever)
  → gives the `ats` + `board` values for the watchlist.

## How to search
- Industry pages: `/categories/industries/<industry>` (e.g. `ai`, `devtools`, `fintech`) — pick the ones matching
  `profile/preferences.md` → Company interests.
- Work type: `/categories/work-type/remote`. Locations: `/categories/locations/countries/<country>`
  (the candidate's country and the countries they'd relocate to).
- Stage: `/categories/stages/series-a` … `series-e` (later stages are likelier to hire senior people and to have
  entities/EOR in more countries).
- For each candidate company: open `/companies/<slug>` → website + jobs link; identify the ATS board slug.

## How to judge a company (before adding to the watchlist)
- Does it match the target roles and interests in `profile/preferences.md`?
- Can it employ the candidate where they live (office, EOR mentions, location list)? → `route`
- Big enough to hire at the candidate's level?
- Not a dealbreaker (`profile/dealbreakers.md`).

## Notes
<!-- Dated observations: quality, broken URL patterns. -->
