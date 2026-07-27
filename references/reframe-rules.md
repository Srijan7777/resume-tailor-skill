# Reframe Rules

How to move a bullet's *vocabulary* toward a JD without moving its *facts*.

## The one test

> Could you defend this sentence for ten minutes with a hostile interviewer,
> using only work he actually did?

Yes → ship it. No → gap report.

---

## The adjacency limit

Reframing is a **translation**, not a substitution. Same underlying work, the JD's words.

### Allowed — same thing, different dialect

| Ledger fact | JD says | Reframe |
|---|---|---|
| FlagshipProduct feed delivers events to all recipients | "event-driven architecture" | "event-driven fan-out to all recipients in a tenant workspace" |
| Webhook handler, idempotent, at-least-once | "message processing", "data pipelines" | "idempotent at-least-once ingestion pipeline" |
| JVM heap/thread profiling, p95 under load | "performance engineering", "low latency" | "latency-critical hot paths profiled and tuned to hold p95 under peak" |
| Multi-tenant workspaces, 10K+ employees | "large-scale B2B SaaS" | "large-scale multi-tenant enterprise SaaS" |
| Kibana traces → auto P1 Jira tickets | "observability", "incident response" | "observability-driven automated incident triage" |
| ContextRouter token reduction | "context engineering", "LLM infrastructure" | already aligned — surface it higher |
| Strategy/Factory for extension points | "extensible architecture", "SOLID" | "extension points designed for modular growth" |
| Selenium E2E replacing manual QA | "test automation", "quality engineering" | "automated end-to-end regression coverage" |

### Forbidden — different thing wearing a costume

| Ledger fact | JD says | Verdict |
|---|---|---|
| RabbitMQ / in-app events | Kafka | **GAP.** Never name a product he hasn't run. |
| Calls the Claude API | "ML engineering", "trained models" | **GAP.** API consumption ≠ model work. |
| PostgreSQL indexing | "data engineering", "Spark" | **GAP.** Different discipline. |
| Docker/K8s rollouts | "Terraform", "IaC ownership" | **GAP.** |
| ECE degree | "embedded", "firmware" | **GAP.** A degree is not experience. |
| SideProjectA prompt-injection work | "application security engineer" | **GAP.** Narrow, in-progress, side project. |

Product names, version numbers, and named certifications are **never** reframable —
they're checkable facts, not vocabulary.

### Depth honesty

A `touched` skill can appear in the skills list but must never anchor a bullet's main
claim. Don't write "built X in Redis" off a `touched` Redis row.

---

## Keyword placement, in priority order

An ATS and a human read different things. Serve both, in this order:

1. **Skills section** — cheapest, highest-yield. Match the JD's *exact* spelling.
   `PostgreSQL` ≠ `Postgres`. `CI/CD` ≠ `CICD`. `Node.js` ≠ `NodeJS`. `K8s` ≠ `Kubernetes`
   — if the JD uses one, use that one; include both forms only when the JD does.
   Reorder categories so the JD's stack sits first. Never pad with unbacked entries.
2. **Summary** — three sentences, rewritten per JD. Highest human-attention real estate
   on the page. Name the target role and the two or three JD themes he genuinely matches.
3. **Bullet reordering** — within each role, the most JD-relevant bullet goes first.
   Order changes are free; they cost nothing and shift a recruiter's six-second scan.
4. **Bullet rewording** — translate per the table above.
5. **Project selection** — lead with whichever of SideProjectB / SideProjectA is closer to the JD.

## Things that must never change

- Company names, titles, dates, location, education
- Metrics and numbers (60%, 70%, 10K+, 100K+, 1000+ req/min, 35%, 40%)
- The fact of what each system did

Numbers are the most checkable thing on the page. Inflating one is the fastest way to
lose an offer at reference check.

---

## Tightening ladder (one-page overflow)

`build.py` exits `2` when the PDF spills. Climb this ladder **in order**, recompiling
after each step. Never skip ahead to spacing hacks — losing readability to keep a
low-relevance bullet is a bad trade.

1. **Drop the least JD-relevant bullet.** Rank every bullet against the JD; cut from the
   bottom. PrevCo bullets go before CurrentCo bullets at equal relevance — older role, less
   weight. Floor: CurrentCo keeps ≥ 4 bullets, PrevCo keeps ≥ 3.
2. **Drop the less relevant project.** Two projects → one. Often the single biggest win.
3. **Compress wording.** Cut hedges and filler; merge two thin bullets into one. Target
   bullets that wrap to a new line by only two or three words — killing the wrap saves a
   full line.
4. **Trim the summary** from three sentences to two.
5. **Micro-spacing, within these floors** (below them the page reads cramped and ATS
   parsing degrades):
   - `itemsep` ≥ `1pt` (default `2pt`)
   - `topsep` ≥ `2pt` (default `3pt`)
   - margins: `\addtolength{\textwidth}` ≤ `1.3in` (default `1.2in`)
   - **never** shrink the base font below `10pt`

Never solve overflow by deleting a whole role or the education section.

## Underflow

If the page is meaningfully short (roughly less than 85% full), that's wasted space, not
a win. Restore the highest-relevance bullet cut earlier, or expand the top bullet with a
real detail from the ledger. Never pad with filler.

---

## Format lock

`master.tex` is the only format. Preserve exactly:

- The preamble, all `\resume*` macros, `\pdfgentounicode=1`
- Section order: Summary → Experience → Projects → Technical Skills → Education
- Single column, no tables for layout, no graphics, no icons, no color

ATS parsers break on multi-column layouts, text boxes, and header/footer content. This
template is deliberately boring. Keep it boring.

Tailored output goes to `out/<company>-<role>/resume.tex` — **`master.tex` is never
overwritten by a tailoring run.** It changes only when your actual experience changes.
