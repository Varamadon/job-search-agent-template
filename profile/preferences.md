---
status: template
last_updated:
---
# Preferences

> What you're looking for. The agent searches, scores and drafts from this file. Numbers and dates for the
> scripts (offer deadline, stage targets, practice pace) live in `config.toml`.

## Target roles
<!-- In priority order, with level. e.g.
1. Senior Backend Engineer (Python/Go; distributed systems)
2. Platform Engineer (Kubernetes, CI/CD)
- Level: Senior; Staff where the scope fits. Not: mid-level.
- Long-term direction: e.g. team lead / staff IC / founding engineer
-->

## What drives "want"
<!-- The one or two things that make a job exciting for you (domain, product, tech, mission, team).
Used for the watchlist `want` score and the "Growth / interest" dimension. -->

## Search keywords
- Positive:
- Weak fit (deprioritise):

## Location & work mode
<!-- Where you live, what you accept: remote / hybrid (how many days) / on-site / relocation (where to, where not).
Priority ladder if you have one, e.g. "local company > remote with my country eligible > relocation". -->

## Work authorisation
<!-- Citizenship / permits: where you can work without sponsorship, where you'd need a visa. Anything tied to an employer.
This decides the watchlist `route` column: can this company legally employ you where you live (local entity, EOR),
or would it mean relocation? -->

## Compensation
- Target: <!-- e.g. 90–110k EUR gross/year -->
- Walk-away: <!-- below this you won't move -->
- Employee vs contractor:
- Equity, bonus, other:

## Company
- Interests: <!-- industries, stages, sizes -->
- Hard no: <!-- also list in dealbreakers.md -->

## Role content
- More of:
- Less of:
- Coding interviews in: <!-- language -->

## Search visibility
<!-- Is the search public (OK to use work contacts) or confidential (current employer must not know)? -->

## Why I'm looking
<!-- Honest version (stays here) and interview version (stories.md). -->

## Availability
- Notice period:
- Earliest start:
- Timeline / deadline: <!-- also config.toml [search] offer_target -->

## Application preferences
- CV: length, language, photo yes/no, RenderCV design (`cv/rendercv/designs/`)
- Cover letter: always / only when asked / never
- Languages for applications:

## Scoring weights
> Used by `evaluate-job`. Weights sum to 100. /setup proposes them from your answers.

| Dimension | Weight |
|---|---|
| Role fit | 20 |
| Skills match | 20 |
| Compensation | 15 |
| Location / remote | 20 |
| Company | 10 |
| Growth / interest | 15 |

Thresholds: strong ≥ 75 · maybe 55–74 · weak < 55
