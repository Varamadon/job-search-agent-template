---
last_updated:
status: default   # default (as shipped) → tuned (the candidate changed it)
---
# Job-search playbook

How the search is run, as opposed to who the candidate is (`profile/`). The agent reads this before planning
work, `/daily-search`, `/today`, `/status` and the weekly review. Everything here is a **default that works
for most searches**: change any rule, and the agent follows the file. Numbers the scripts need (targets, dates,
pace, weights) are in `config.toml`; this file explains them.

## 1. Goal and timeline
- **Goal:** a signed offer the candidate wants, from an employer that can legally employ them where they want to
  work (see `profile/preferences.md` → Work authorisation).
- **Deadline:** `config.toml` [search] `offer_target` (empty = no deadline). Hiring processes take ~3–8 weeks, so to
  have an offer by date X, the pipeline must be full ~6–10 weeks before X. Holidays (late December, August in parts
  of Europe) slow everyone down.
- **Phases** (adjust to the deadline):
  1. Fill the pipeline: applications + practice + early interviews.
  2. Interview season: most time goes to prep and interviews; applications only to keep stage targets.
  3. Close: final rounds, negotiate, compare offers (`offer-compare`).

## 2. Pipeline targets — by stage, not by applications sent
Count **live processes per stage** in `applications/tracker.md` (`stage` column). Applications are a lever used
only when a stage is under target. Targets: `config.toml` [targets].

| Stage | Meaning | Default target |
|---|---|---|
| `screen` | recruiter / HR call scheduled or done, awaiting next step | ≥ 5 live |
| `technical` | any technical / coding / system-design / hiring-manager round | ≥ 3 live |
| `final` | onsite / final loop / team-fit / reference stage | ≥ 1–2 live |
| `offer` | offer received | — |

- **Lever rule:** if `screen` < target, add applications from the queue. Typical conversion: ~5–10 cold applications
  per first contact; recruiter-led and referred processes convert far better. The dashboard measures your real rates.
- `applied` (no contact yet) is not counted toward targets.
- Re-plan if: < 2 new screens in a week (→ fix CV, targeting or channels), or < 1 technical pass in 3 (→ more prep).

## 3. Discovery and channels — company-first
**Find relevant companies first, then openings and contacts there.** The watchlist (`strategy/watchlist.md`) is
the centre; jobs come mostly from the watchlist's job boards.
1. **Company discovery** → watchlist, with tier and hiring route (`discover-companies` skill; discovery sources in
   `sources/sources.md`).
2. **Openings at watchlist companies** → `scripts/ats_scan.py` (public Greenhouse / Lever / Ashby boards) + careers pages.
3. **Referrals / network — always use, for any tier.** Before applying, check for an ex-colleague or 2nd-degree
   contact; the agent drafts the ask (`outreach`).
4. **Recruiters** — inbound (answer fast, screen early) and outreach to recruiters at watchlist companies (drafts).
5. **Web search** for postings (`sources/web-search.md`) — catches companies not yet on the watchlist.

## 3a. Tiers and order — practice first
- **Tier A (top):** best matches / dream companies. Apply after ~2 technical rounds elsewhere (warmed up), but no
  later than `config.toml` [search] `top_tier_start` if set. Cooldowns (often 3–12 months) make a failed A-tier
  attempt expensive: another reason to practise first.
- **Tier B (good):** solid matches. Start here; the lower end of B is the warm-up.
- **Tier C:** interest too low. Not added to the watchlist (change this if you want a practice tier below B).
- Tier is set per company in the watchlist (copied to the tracker), proposed by the agent with a trailing `?`,
  confirmed by the candidate.
- **How to set a tier.** Two main axes: **want** (how much the candidate wants it; what drives it is in
  `preferences.md` → "What drives want") × **fit** (skills, level, experience). Then stability, location / hiring
  route, employer brand, pay, growth. A company is tier A if it *should* have great jobs for the candidate, even if
  no matching opening is visible yet.
- **Priority score within a tier:** each watchlist company gets want / fit / loc / stab (1–5);
  priority = weighted sum (weights: `config.toml` [watchlist], default 3·want + 2·fit + 2·loc + stab, range 8–40).
  Tier stays the bucket and the candidate's call; the score orders companies inside it. A score that disagrees with
  the tier is a hint to revisit the tier, not an override. Maintained with `scripts/watchlist_score.py`.
- **Apply-next ladder:** work on a few companies per tier at a time (`config.toml` [watchlist] apply_next, default
  3 B + 2 A), **bottom-up within each tier** (lowest priority first, so early failures cost least). Current picks:
  `strategy/watchlist.md` → "Apply next" (the dashboard's "Next to apply" follows it and refills by the same rule).

## 4. Rules
- **Quality bar:** apply only if score ≥ 55, or the candidate asks. Score ≥ 75 → tailored CV (+ letter if the
  candidate's preferences say so).
- **Ask early, in the first recruiter call:** Can you employ me where I live (entity / EOR / sponsorship)? Level?
  Salary band? Interview process & timeline? On-call? Remote policy?
- **Check email first:** when the candidate mentions an application or interview without details, look it up in
  email (if read-only email tools are available; confirmation emails name the role) before asking.
- **Follow-ups:** after applying — no chase for 10 working days, then one polite nudge if a contact exists.
  After an interview — thank-you note within 24 h (draft only). Silence after a stage — nudge after 5 working days.
- **Rejections are recorded right away:** a rejection email → the agent sets `rejected` (date = the email's date).
  **No reaction within 14 days** of applying (no reply, invite or rejection) also counts as a rejection at that
  stage: set `rejected`, note "no response". Reopen if they reply later.
- **Cooldowns after a rejection:** don't apply to the same company again for a while. Length by how far the process got:
  | Furthest stage before rejection | Cooldown |
  |---|---|
  | `applied`, no interview (CV stage) | 1 month |
  | `screen` (recruiter / HR call only) | 3 months |
  | `technical` or `final` | 6 months |
  - If the company states its own cooldown, use theirs instead.
  - Counted from the rejection date. Write `cooldown until YYYY-MM-DD` in the tracker `next_action` and the watchlist `status`.
  - Not a rejection, so no cooldown: position filled or closed, the candidate withdrawing.
- **After a cooldown, prefer someone new:** a company that rejected the candidate goes to the back of the queue,
  except tier A, which returns to normal priority.
- **Don't apply twice** for basically the same role at a company that rejected an earlier application.
- **Parallel processes:** when one company moves to final/offer, tell the others to speed up (candidate sends).
- **Offers:** never accept or decline on the spot; compare with `strategy/offer-checklist.md`.
- **Confidentiality:** never mention anything under `profile/stories.md` → Sensitive in applications or messages.
- **Honesty:** the hard rules in CLAUDE.md apply to all outreach drafts too.

## 5. Preparation tracks
Pace: `config.toml` [practice]. Logs: `profile/interview-practice.md` (the dashboard charts them).
- **Coding:** unseen problems in the candidate's interview language, timed. Goal: ~2 clean blind solves per common
  pattern before tier-A coding rounds. If system-design sessions are behind plan in a week, trade coding time for them.
- **System design:** sessions with `mock-interview`, following the general curriculum in `prep/system-design-group.md`
  (standard interview topics; company-specific topics only before a scheduled interview).
- **Group prep:** if colleagues or friends are searching too — rotating triads, deep-dive swaps (`prep/system-design-group.md`).
- **Behavioural:** 6–8 real stories covering the common questions (`profile/stories.md` → Gaps); mock interviews.
- **Company prep:** `/prep <job-id>` before every scheduled interview; `/today` writes a one-page refresher 2 days before.

## 5a. Daily routine — `/today`
Each morning (manually or as a scheduled task) the agent prepares `log/today/YYYY-MM-DD.md`:
1. New emails (read-only email tools, when available): replies, invites, rejections → tracker updates.
2. Today's interviews first, with the refresher.
3. Pipeline by stage vs targets; stale processes; follow-ups due today.
4. Next applications from the queue (tier order rule), with a referral check.
5. Practice for today: a coding problem, a system-design topic, a story to rehearse.
6. One question from the inbox's Profile backlog (profile deepening).

## 6. Weekly review — `/weekly-review`
`log/weekly/YYYY-Www.md`: funnel numbers vs targets, conversion by channel, stale processes, prep done, watchlist
changes, what worked, and one change for next week.
