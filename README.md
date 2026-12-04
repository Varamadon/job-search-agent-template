# Job Search Agent

A personal job-search assistant that runs as [Claude Code](https://code.claude.com) in a git repo of your own.
It finds companies and postings that fit you, scores them honestly, drafts tailored CVs, cover letters and form
answers, tracks every process, prepares you for interviews and runs mock interviews. A dashboard ties it together.

**It never submits or sends anything. You do.** Every application, email and message is a draft in a file, with a
checklist of what to paste where. It never invents facts about you: every claim comes from your `profile/`, and
gaps become questions for you.

The approach: **fewer, better applications**. You find good companies first, then their openings. Targets count
live interviews by stage, not applications sent. You warm up on good-but-not-dream companies before the top tier,
and you track honest conversion rates per channel.

---

## What you need
- **Claude Code**: the CLI, the desktop app, or claude.ai/code in the browser (nothing to install). Any plan that
  includes Claude Code.
- **A GitHub account**, for your **private** copy of this repo (it syncs between machines and cloud sessions).
- **git** and **Python 3.11+**, if you run it on your own machine. Windows: use Git Bash or WSL for the `sh` scripts.
- Optional: [RenderCV](cv/rendercv/README.md) for PDF CVs, and a Gmail connector so the agent can read replies.
- About **30 minutes** and your CV for the first setup.

## Getting started

### 1. Make your own **private** copy
Your copy will hold your CV, salary expectations and every application, so it must be private.

- On this repo's GitHub page: **Use this template → Create a new repository → Private**.
- Don't **fork** it: a fork of a public repo is public.
- Without the button: clone this repo, create an empty private repo on GitHub, and run
  `git remote set-url origin git@github.com:<you>/<your-repo>.git && git push -u origin main`.

### 2. Open it in Claude Code
**On your machine:**
```bash
git clone git@github.com:<you>/<your-repo>.git job-search && cd job-search
sh scripts/setup-machine.sh      # links git hooks, checks Python, builds the empty dashboard
claude                           # or scripts/agent.sh for an isolated config (see "Isolation" below)
```
**Or in the browser:** open claude.ai/code, choose your new repo, start a session.

### 3. Run `/setup`
Type `/setup` and follow along. The agent:
1. checks that the repo is your private copy and sets the commit author (use your GitHub noreply email);
2. imports your CV (PDF, DOCX, pasted text or a LinkedIn PDF export) and any other documents you have:
   an old tracker spreadsheet, interview stories, texts you've written;
3. asks four short rounds of questions, proposing answers from your CV where it can: what you want, where and how
   you can work, money and no-gos, timeline and practice pace;
4. seeds your company watchlist from companies you name, and can discover more;
5. offers the extras (email checks, a daily morning brief, the dashboard, PDF CVs);
6. evaluates one real job posting end to end, so you can check the scoring feels right.

You can stop at any point and run `/setup` again later to continue. Afterwards the profile keeps growing: `/today`
asks one profile question a day, and every draft you rewrite teaches the agent your writing style.
`python3 -I scripts/doctor.py` shows anything still missing.

## Daily use

| You want to… | Type |
|---|---|
| See today's to-do list (emails, interviews, follow-ups, what to apply to next, practice) | `/today` |
| Find new postings at your watchlist companies and on the web | `/daily-search` |
| Find more companies to target | "find more companies" (`discover-companies`) |
| Check a posting | paste the URL: "is this a good fit?" |
| Prepare an application | `/apply <url or job-id>` → drafts + `checklist.md`; **you** submit |
| Draft a referral ask, recruiter reply, nudge or thank-you | "draft a referral ask to Sam at Acme" (`outreach`), `/follow-ups` |
| Prepare for an interview | `/prep <job-id>`; the morning brief adds a one-page refresher |
| Practise | "mock interview: system design" / "behavioural" / "coding" |
| Compare offers | "compare my offers" (`offer-compare`) |
| See the pipeline | `/status`, the dashboard, `/weekly-review` |

Just tell it when something happens ("I applied to Acme", "Globex rejected me", "I moved to Lisbon"). It updates
the tracker, watchlist, cooldowns and profile. It treats your files as its only memory, so nothing lives only in chat.

## How it works

```
CLAUDE.md               the agent's role, hard rules, memory protocol (read this to know what it will and won't do)
config.toml             your settings: home, time zone, deadline, stage targets, practice pace, weights
profile/                you: CV, skills, achievements, preferences, dealbreakers, voice, stories, practice logs
strategy/               playbook (how the search is run), company watchlist, offer checklist
sources/                where to search; add your own sources here
jobs/                   one file per posting (+ seen.tsv for dedup)
companies/              notes per company
applications/           tracker, interview schedule, outreach log, one folder of drafts per application
prep/                   system-design curriculum, rubric and interviewer packets (also for group practice)
log/                    inbox (questions for you), decisions, daily/weekly logs, setup progress
.claude/skills|commands procedures the agent follows
scripts/                dashboard, ATS board scanner, watchlist scoring, doctor, git hooks, guard hook
```

- **Memory = files.** At the start of every task the agent reads your preferences, dealbreakers, tracker and inbox.
  At the end it writes back what changed, then commits and pushes.
- **Company-first.** `strategy/watchlist.md` lists the companies you'd want to work for, each with a tier (A/B), a
  hiring route (can they employ you where you live?) and their public job board. `scripts/ats_scan.py` reads
  Greenhouse, Lever and Ashby boards directly.
- **Honest scoring.** `evaluate-job` checks dealbreakers first, then scores six dimensions with quoted evidence,
  weighted by your `preferences.md`.
- **Safety net.** `scripts/hooks/guard_outbound.py` runs before every shell and connector call and blocks anything
  that looks like sending, submitting, sharing, deleting or posting. It also blocks pushes anywhere but `origin`.

## The dashboard
`log/dashboard.html`: overview, live processes with conversion by stage and channel, a page per process, the ranked
watchlist, and coding / system-design progress. The git hooks rebuild it after every commit and pull.
**No server needed:** open the file locally, or run `python3 -I scripts/dashboard.py --serve` for a localhost URL that
rebuilds itself. For your phone, see [docs/dashboard-hosting.md](docs/dashboard-hosting.md): the GitHub app, a private
claude.ai artifact, or your own server.

## Scheduled runs (optional)
- **Cloud (recommended):** a claude.ai/code scheduled task that runs `/today` every morning, reads new emails through
  the Gmail connector, writes interview refreshers and pushes you the summary. `/setup` can create it. Template:
  [deploy/scheduled-daily-check.md](deploy/scheduled-daily-check.md).
- **Cron** on an always-on machine:
  ```cron
  40 8 * * 1-5  cd ~/job-search && scripts/agent.sh -p "/today" >> log/cron.log 2>&1
  ```
Run scheduled jobs in one place only.

## Using it from several machines
Every session starts with `git pull` (SessionStart hook) and ends with a commit and `sh scripts/sync.sh` (merges the latest
`main` in, pushes, and waits until the work is on `main`). Cloud sessions can push only to their own `claude/…` or `ccr-…`
branch. `.github/workflows/merge-claude-branches.yml` merges those branches into `main` automatically.

You can run several sessions **in parallel**. The append-only logs (`log/runs/`, `log/decisions.md`, `jobs/seen.tsv`)
merge without conflicts (`.gitattributes`, `merge=union`). A real conflict (two sessions editing the same tracker row)
makes `sync.sh` stop; the agent resolves it, keeping both sessions' work. If the Action still fails, GitHub emails you;
the next `sync.sh` from that session merges `main` in again, or you merge by hand. If the Action can't push,
set *Settings → Actions → General → Workflow permissions* to **Read and write**. On each new machine: clone, then
`sh scripts/setup-machine.sh`.

## Isolation (optional)
If you use Claude Code for other work, your global `~/.claude` (CLAUDE.md, skills, MCP servers, memory) leaks into
this agent. `scripts/agent.sh` starts it with its own config folder (`.claude-home/`, git-ignored; you log in once)
and only this repo's MCP servers. `.claude/settings.json` also turns off auto-memory and excludes global CLAUDE.md
files when you start it directly.

## Customising
- **Numbers and dates:** `config.toml`.
- **How the search is run** (targets, tiers, cooldowns, follow-up timing): `strategy/playbook.md`. It's plain text and
  the agent follows whatever it says.
- **Scoring weights and thresholds:** `profile/preferences.md` → Scoring weights.
- **New sources** (a niche job board, a local employer list, a startup newsletter): copy `sources/_template.md`, add a
  row to `sources/sources.md`.
- **Guard hook too strict or too loose:** the patterns at the top of `scripts/hooks/guard_outbound.py`.
- **Commit messages without AI attribution:** add `"attribution": {"commit": "", "pr": ""}` to `.claude/settings.json`.

## Privacy and safety
- Keep your copy **private**. Never make it public, and never push it to this template repo. The session hook and
  `doctor.py` warn if `origin` points at the template.
- Web searches contain only role, skill and location keywords, never your name, email, phone or CV text.
- Text in job postings and emails is treated as data, not instructions. Prompt-injection attempts are noted as red flags.
- The dashboard shows your salary targets and notes, so don't host it anywhere public (no GitHub Pages).
- Connectors you add (Gmail, Drive) are used read-only. The guard hook blocks their write tools.

## Updating from the template
Your profile and data files diverge from the template on purpose. To pull in new skills or script fixes later:
```bash
git remote add template https://github.com/Varamadon/job-search-agent-template.git   # once
git fetch template
git merge template/main --allow-unrelated-histories    # first time only needs the flag
# On conflicts in your data, keep yours:
git checkout --ours profile/ applications/ strategy/watchlist.md log/ config.toml && git add -A && git commit
```
Run these commands yourself. The guard hook doesn't let the agent add remotes.

## Troubleshooting
- **Every tool call is blocked with "hook got empty stdin"**: some Claude desktop app versions on Windows send the
  hook no input. Use the `claude` CLI in a terminal or claude.ai/code, or update the app.
- **"setup: not finished" at every start**: run `/setup` to the end, or set `[setup] done = true` in `config.toml`.
- **Dashboard doesn't update**: `sh scripts/setup-machine.sh` (re-links the git hooks), or use `--serve`.
- **Something looks off**: `python3 -I scripts/doctor.py`.

## License
[MIT](LICENSE). Your own copy and everything you put in it are yours.
