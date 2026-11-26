---
name: mock-interview
description: Run an interactive mock interview with feedback - behavioural (STAR, using the candidate's real stories), system design (backend/platform/AI-infra), or a coding warm-up in the candidate's interview language - and log results to profile/interview-practice.md. Use when the candidate asks for practice, before scheduled interviews, or from /today suggestions. Interactive only.
---

# Mock interview

Interactive: ask one question at a time and wait for the answer. In headless mode, don't run — suggest it in `/today`.

## Read first
- `profile/interview-practice.md` (what's weak/due), `profile/stories.md`, `profile/achievements.md`
- If tied to a real interview: the job file, `companies/<slug>.md`, `applications/<job-id>/interview-prep-*.md`

## Modes
### Behavioural (20–30 min)
- 3–4 questions matching the target company/level, prioritising the story **gaps** in `stories.md`
  (mentoring, hard feedback, conflict, incident, deadline pressure) and "why are you looking / why leave".
- After each answer: score 1–5 on structure (STAR), specificity (numbers, own role vs team), relevance, length;
  give the one most useful fix; suggest a tighter version **using only facts the candidate said or `profile/` holds**.
- If a new real story emerges, save it to `stories.md` immediately (marked "from mock interview YYYY-MM-DD").
- Watch for: claiming team results as own, internal codenames leaking, anything under `stories.md` → Sensitive.

### System design (45 min)
- Topics: follow the **general curriculum** in `prep/system-design-group.md` (building blocks + classic problems,
  in order; standard interview topics, not tailored to the candidate's own experience). Pick the next problem not
  yet logged in `interview-practice.md`. Company-specific topics only when `/prep` for a scheduled interview asks
  for them.
- Flow: clarify requirements → estimates → API → data model → high-level design → deep dive (2 areas) →
  bottlenecks/failure modes → trade-offs. Interrupt like a real interviewer; push on numbers.
- Feedback: rubric (requirements, estimation, design, depth, trade-offs, communication) 1–5 each + top 3 fixes.

### Coding warm-up (30–40 min)
- Language: `config.toml` [candidate] coding_language (or `preferences.md`).
- Follow the practice rules in `interview-practice.md` (unseen Medium, no theme reveal, hints after ~15 min).

## Output
- Append a row to the right log in `profile/interview-practice.md` (Behavioural / System design / Coding) with
  date, topic, scores, key fixes, next topic. Commit (`practice: <mode> <topic>`).
