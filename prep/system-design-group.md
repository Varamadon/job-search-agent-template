# System design — group prep with colleagues

For practice alone (with the `mock-interview` skill) or with colleagues who are also job-hunting. The curriculum is
general, not tailored to anyone's experience. Print it or share the relevant packet; it contains no private data.

## Format (proposed): rotating triads, 75 min
Three roles, rotate each session so everyone is candidate once a week:
- **Candidate** — designs out loud, drives the whiteboard (Excalidraw/Miro or paper).
- **Interviewer** — uses the packet below: reads the prompt, answers clarifying questions from the packet,
  pushes with the follow-ups at the given minute marks, keeps time.
- **Observer** — scores with the rubric, notes exact moments ("at 12 min you skipped estimation").

| Time | What |
|---|---|
| 0–45 | Interview (interviewer follows the packet timing) |
| 45–60 | Feedback: observer first (rubric), then interviewer, then candidate's self-assessment |
| 60–75 | "Replay": candidate re-does the weakest 5 minutes |

Two people? Drop the observer; the interviewer scores. Four or more? Two parallel pairs, swap packets.

### Other things to do together
- **Deep-dive swap:** each person presents a system they really built (10 min); the others grill it like a
  hiring manager ("why NATS?", "what breaks at 10×?", "what would you do differently?"). This is the most
  common senior interview round, and practising on real systems makes your stories sharper.
  Keep internal codenames and confidential numbers inside the room.
- **Behavioural round-robin:** 3 questions each, 3 minutes per answer, timed; others give one fix each.
- **Lead and referral swap:** share companies and contacts; agree not to undercut each other on the same opening
  (coordinate who applies where first, or apply together if the team hires several).
- **Coding pairs:** one LeetCode Medium each in Java/Python, 30 min, explaining aloud; the other only gives hints after 15 min.

## Curriculum — general interview coverage (not tailored to anyone's experience)
Goal: pass standard system-design rounds at senior backend/platform level. Order = roughly how often a topic
comes up and how much it teaches. Two sessions a week for ~6 weeks covers the core; the rest is buffer.

### A. Building blocks — know these cold (review together, 15 min warm-up per session)
| # | Topic | Be able to explain |
|---|---|---|
| 1 | Back-of-envelope estimation | QPS, storage/yr, bandwidth; powers of 2; latency numbers |
| 2 | API design | REST vs gRPC, pagination, idempotency keys, versioning |
| 3 | Load balancing | L4 vs L7, algorithms, health checks, sticky sessions |
| 4 | Caching | cache-aside / write-through / write-back, TTL, eviction, stampede, invalidation |
| 5 | CDN & blob storage | static vs dynamic content, pre-signed URLs, chunked upload |
| 6 | Databases | SQL vs NoSQL choice, indexes, transactions, isolation levels |
| 7 | Replication | leader/follower, multi-leader, quorum, read-your-writes |
| 8 | Partitioning | hash vs range, consistent hashing, hot keys, resharding |
| 9 | Consistency | CAP/PACELC, eventual vs strong, conflict resolution |
| 10 | Messaging | queues vs logs (SQS vs Kafka), ordering, at-least-once, DLQ, backpressure |
| 11 | Idempotency & exactly-once illusions | dedup keys, outbox pattern, sagas |
| 12 | IDs & time | Snowflake IDs, clock skew, leases |
| 13 | Search & indexing | inverted index, Elasticsearch basics, autocomplete tries |
| 14 | Observability & reliability | SLIs/SLOs, retries with jitter, circuit breakers, graceful degradation |

### B. Classic problems (do in this order)
| Wk | # | Problem | Main lessons | Packet |
|---|---|---|---|---|
| 1 | 1 | URL shortener | estimation, key generation, caching, read-heavy scaling | ✅ Packet 4 |
| 1 | 2 | Rate limiter | algorithms, distributed counters, fail-open | ✅ Packet 2 |
| 2 | 3 | News feed / timeline | fan-out on write vs read, ranking, celebrity problem | to generate |
| 2 | 4 | Chat / messaging (WhatsApp) | WebSockets, presence, ordering, offline delivery | to generate |
| 3 | 5 | Notification system | multi-channel, retries, templating, user prefs, dedup | to generate |
| 3 | 6 | Distributed key-value store / cache | partitioning, replication, quorum, gossip | to generate |
| 4 | 7 | Web crawler | politeness, URL frontier, dedup, distributed workers | to generate |
| 4 | 8 | Search autocomplete / typeahead | tries, top-K, data pipeline, caching | to generate |
| 5 | 9 | File storage & sync (Dropbox/Drive) | chunking, metadata vs blob, sync conflicts | to generate |
| 5 | 10 | Ticket/hotel booking | inventory, double-booking, locks vs optimistic concurrency, payments | to generate |
| 6 | 11 | Video streaming (YouTube) | upload pipeline, transcoding, CDN, adaptive bitrate | to generate |
| 6 | 12 | Ride sharing / proximity (Uber/Yelp) | geo-indexing (geohash/quadtree), matching, location updates | to generate |
| + | 13 | Distributed job queue / scheduler | leases, retries, cron, fairness | ✅ Packet 1 |
| + | 14 | Metrics / monitoring | time series, high write rate, rollups, alerting | ✅ Packet 3 |
| + | 15 | Payment system | ledger, idempotency, reconciliation, exactly-once money movement | to generate |
| + | 16 | Leaderboard / top-K trending | sorted sets, stream processing, approximation (count-min) | to generate |
| + | 17 | Distributed message queue (Kafka-like) | log segments, partitions, consumer groups, retention | to generate |
| + | 18 | Collaborative editor (Google Docs) | OT/CRDT, presence — less common, nice to know | to generate |

Ask the agent: "generate packet for #N" → it adds a packet in the same format below.
Reference books many interviewers draw from: *System Design Interview* vol. 1–2 (Alex Xu), *Designing Data-Intensive
Applications* (Kleppmann) for building blocks.

## Rubric (score 1–5)
| Area | 1 | 3 | 5 |
|---|---|---|---|
| Requirements | jumps into boxes | functional + some non-functional | sharp scope, explicit NFRs, says what's out of scope |
| Estimation | none | rough QPS/storage | numbers that drive design choices |
| High-level design | unclear flow | reasonable components | clean, justified, data flow obvious |
| Deep dive | stays shallow | one area solid | two areas deep, real trade-offs |
| Reliability & scale | ignored | mentions replication/retries | failure modes, backpressure, idempotency, hot spots |
| Communication | monologue/silent | structured | drives, checks in, adapts to hints |

---

## Packet 4 — URL shortener (curriculum #1, week 1)
**Prompt:** "Design a URL-shortening service like bit.ly."
**If asked:** 100M new URLs/month, read:write ≈ 100:1; links never expire by default (optional TTL); custom aliases
allowed; click analytics (count per link per day) nice-to-have; p99 redirect < 50 ms; global users.
**Expected direction:** estimates (~40 writes/s, ~4k reads/s avg, peaks ×5; ~6 TB over 10 years) → API
(`POST /urls`, `GET /{code}` → 301/302) → key generation (base62 of a counter/ID range allocator vs hash+collision
check vs pre-generated key pool) → storage (KV / wide-column, code → long URL) → cache hot codes (Redis, CDN edge)
→ analytics async via a log/queue → abuse protection.
**Push at:** 12 min "how long are codes and why?" (62^7 ≈ 3.5T) · 20 min "two writers get the same code"
(range allocation per server, or unique constraint + retry) · 30 min "one link goes viral" (cache, CDN, hot key)
· 38 min "301 vs 302 and what that does to analytics".
**Strong-answer signals:** numbers drive choices; collision-free ID strategy explained; read path is cache-first;
analytics off the hot path; mentions custom-alias conflicts and malicious-URL checks.

## Packet 1 — Distributed job queue / task scheduler
**Prompt (read aloud):** "Design a system that lets internal teams submit background jobs (e.g. video
transcoding, report generation, ML evaluation runs) to be executed by a pool of workers. Jobs can be scheduled
for later or recurring."

**If asked (clarifications):** 5k teams, ~50M jobs/day, peak 3× average; jobs 1 s – 2 h; at-least-once is OK if
jobs are idempotent; priorities (high/normal/low); per-team quotas; retries with backoff; job status API; cron-like schedules.

**Expected direction:** API (submit/status/cancel) → durable store (DB) + queue (Kafka/SQS/NATS JetStream/Redis
streams) → scheduler for delayed/cron → workers pull with lease/visibility timeout → heartbeats → retries + DLQ
→ results/status store → quotas & fairness per team → autoscaling workers.

**Push at:** 15 min "a worker dies mid-job — what happens?" · 25 min "one team floods the queue" (fairness,
quotas, separate queues) · 32 min "a cron fires twice after failover" (dedup, idempotency keys, leader election)
· 40 min "how do you observe and debug a stuck job?"

**Strong-answer signals:** leases + heartbeats; exactly-once is a myth → idempotency; delayed jobs via time-bucketed
tables or a timer wheel, not polling the whole DB; backpressure; per-priority queues; DLQ with replay.

## Packet 2 — Rate limiter (API gateway)
**Prompt:** "Design a rate limiter for a public API used by 100k customers."
**If asked:** 1M req/s peak globally, 5 regions; limits per API key per endpoint (e.g. 100 req/min, burst 20);
must add < 5 ms; limits change without redeploy; soft limits for paying tiers.
**Expected direction:** algorithms (fixed window, sliding log/window, token bucket) → where it runs (gateway
sidecar) → counter store (Redis cluster, local + sync) → multi-region consistency trade-off → config service → 429 + headers.
**Push at:** 15 min "Redis is down" (fail open/closed, local fallback) · 25 min "global limit across 5 regions"
· 35 min "hot key — one customer is 30% of traffic".
**Strong-answer signals:** token bucket with lazy refill; Lua/atomic ops; approximate global limits with local
budgets; fail-open with alarms for availability.

## Packet 3 — Metrics ingestion & dashboards
**Prompt:** "Design a system that collects metrics from 200k servers and shows dashboards and alerts."
**If asked:** each server sends ~500 series every 10 s; dashboards over last 1 h–1 y; alerts within 1 min;
cardinality explosions happen; 13-month retention.
**Expected direction:** agents → ingestion gateways → buffer (Kafka) → time-series storage (sharded by series,
compression, downsampling/rollups) → query layer with caching → alert evaluator → cardinality limits.
**Push at:** 15 min "estimate storage" · 25 min "someone adds a user_id label" · 35 min "alert evaluation lags during an incident".
**Strong-answer signals:** write ~1M samples/s math; Gorilla-style compression; rollups for long ranges;
per-tenant cardinality caps; alerting path separate from dashboards.

## Log
Record each session in `profile/interview-practice.md` → "System design" (date, topic, scores, top fixes).
