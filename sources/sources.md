# Sources

> **This is where sources plug in.** The `search-jobs` skill reads this table and follows each enabled job
> source's file; `discover-companies` uses the discovery sources. To add one: copy `_template.md` to `<name>.md`
> and add a row here. Strategy is **company-first** (`strategy/playbook.md` §3): discovery sources feed the
> watchlist; job sources feed `jobs/`.

Per-run limit and max posting age: `config.toml` [search] (defaults: 15 new jobs evaluated per run, postings ≤ 30 days old).

| name | enabled | file | needs | notes |
|---|---|---|---|---|
| watchlist-boards | yes | [../strategy/watchlist.md](../strategy/watchlist.md) | `python3 -I scripts/ats_scan.py` | **main job source**: public job boards of watchlist companies |
| web-search | yes | [web-search.md](web-search.md) | WebSearch, WebFetch | job postings from the open web |
| startups-gallery | yes (discovery) | [startups-gallery.md](startups-gallery.md) | WebFetch | finds companies → watchlist, via `discover-companies` |
| gmail | no | — | read-only email connector | inbound recruiter messages, ATS replies; used by `/today` when the connector is on (see `docs/google-integration.md`) |

<!-- Ideas for your own sources (copy _template.md):
- a country/city tech-employer list (e.g. "<city> tech companies") as a discovery source
- a newsletter or curated spreadsheet of startups hiring (Drive connector) as a discovery source
- a niche job board for your field (read with WebFetch)
- your own old leads spreadsheet, exported to CSV in profile/raw/ (one-off import) -->
