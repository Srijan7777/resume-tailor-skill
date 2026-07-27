# resume-tailor

An end-to-end job-application agent skill for [Claude Code](https://claude.com/claude-code).

Give it a job posting. It reads the JD, scores your resume against it, writes a tailored
one-page PDF, tells you honestly whether the role is worth your evening, and prepares a
personalised outreach email as a **Gmail draft**.

```
JD URL  →  keyword extraction  →  score vs. evidence ledger  →  tailored resume.pdf
                                            ↓
                                       gap report + verdict
                                            ↓
                                    Gmail draft (never sent)
```

## Why it is different

Most resume generators happily invent experience. This one cannot.

Every claim on the generated resume must trace to a row in **`profile.md`**, your
evidence ledger — a table of what you have actually done and how deeply. If a JD keyword
has no backing there, it goes in the **gap report**, never into the document. There is an
explicit "not-my-area" list of hard stops that reframing may never reach into.

The result is a resume you can defend for ten minutes with a hostile interviewer, and an
honest match score — including "Skip, this isn't worth applying to", which is often the
most valuable output.

## What it enforces

- **One page.** `scripts/build.py` reads the real page count from the LaTeX log and exits
  non-zero if it spills. There is a documented tightening ladder to climb.
- **One format.** A single ATS-friendly LaTeX template. No multi-column layouts, no
  graphics, no text boxes — the things that break resume parsers.
- **Never fabricate.** See above. No exceptions, including when asked directly.
- **Draft only.** The Gmail scope is `gmail.compose`, which Google restricts to creating
  drafts. The pipeline *cannot* send mail, by design and by scope.
- **Honest scoring.** A low score is a feature. It tells you where not to spend your time.

## Setup

1. **Install the skill** into your Claude Code skills directory:

   ```bash
   git clone https://github.com/<you>/resume-tailor-skill ~/.claude/skills/resume-tailor
   ```

2. **Create your resume and ledger** from the templates:

   ```bash
   cd ~/.claude/skills/resume-tailor
   cp templates/master.example.tex master.tex
   cp templates/profile.example.md profile.md
   ```

   Fill both in. `master.tex` is your real resume; `profile.md` is the evidence behind it.
   Both are gitignored so your data never gets committed.

3. **Install LaTeX** (any distribution providing `pdflatex` — TeX Live, MiKTeX, MacTeX).

4. **Optional — Gmail drafts.** Follow [`SETUP.md`](SETUP.md) to create an OAuth client
   and place `credentials.json` at the skill root, then:

   ```bash
   python scripts/gmail_auth.py
   ```

   Skip this entirely if you only want tailored resumes.

## Usage

In Claude Code:

```
tailor my resume for https://example.com/jobs/12345
```

You get:

| Output | What it is |
|---|---|
| `out/<company>-<role>/resume.pdf` | The tailored one-page resume |
| `out/<company>-<role>/resume.tex` | Its source, so you can tweak and recompile |
| `out/<company>-<role>/gap-report.md` | Match score, what was reframed, what is missing, and a verdict |

Other things it understands: *"how well do I match this role"*, *"make a resume for
<company>"*, *"score this JD"*, *"add Kafka to my ledger as working"*.

## Scripts

| Script | Purpose |
|---|---|
| `build.py` | Compile LaTeX and enforce the one-page rule (exit `2` = spilled) |
| `find_hr.py` | Look up HR contacts for a company in your own contacts sheet |
| `make_drafts.py` | Turn written email specs into Gmail drafts (never sends) |
| `flag_bad.py` | Record a bounced address so it is never drafted again |
| `new_contacts_template.py` | Generate an empty contacts spreadsheet |

## What is *not* in this repo

By design, no personal data ships here: no resume, no evidence ledger, no contact
spreadsheets, no OAuth credentials or tokens, no generated applications. The `.gitignore`
keeps them out. Bring your own.

## License

MIT
