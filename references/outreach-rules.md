# Outreach Rules

How the model writes referral / cold emails before `make_drafts.py` turns them into
Gmail drafts. The mechanics live in the script; the **judgment lives here**.

## The boundary (repeat of SKILL.md rule)

Drafts only. The pipeline never sends. Every email lands in your Gmail drafts; he
reviews and sends. Never suggest a way to auto-send — that's the whole point.

## Warm vs cold — decide from the `relationship` column

### `known` (warm) — someone you has actually interacted with
- Open with the real connection ("we overlapped at PrevCo", "thanks for the pointer on X").
- Ask directly for the referral. Warm contacts expect directness; don't over-explain.
- 4–6 sentences. One clear ask.

### `cold` — a stranger
- **Lead with them, not with you.** One specific, true reason you're writing *this*
  person (their talk, their team's work, a shared background) — pulled from `notes`.
  If `notes` is empty and nothing specific is known, the email will read generic —
  flag that in the run summary rather than faking specificity.
- Make the ask small and low-cost: "would you be open to a referral, or pointing me to
  the right person?" — not "please refer me."
- Short. 3–5 sentences. A long cold email is a deleted cold email.
- These get the `[COLD]` tag and are sent one at a time, never in a burst.

## Every email, warm or cold

- **Subject: specific, no clickbait.** `Referral for <Role> at <Company> — <name>` beats
  "Quick question". Name the role; recruiters and busy engineers triage by subject.
- **Plain text.** No HTML, no images, no tracking pixels, no "Sent from my automation".
  One PDF attachment (the tailored resume) is the only attachment.
- **One ask, one link.** The job URL if present. Never multiple links — multi-link cold
  mail trips spam filters.
- **Truthful.** The email may only claim what the tailored resume (and `profile.md`)
  supports. No inflated titles, no invented mutual friends.
- **Sign consistently:** name, phone (+00-0000000000), and the LinkedIn/GitHub the resume
  already shows. No new contact surface.
- **~120 words max** for the body. Respect the reader's time; it also reads as human.

## Anti-spam / deliverability (why the caps exist)

- The script caps a run at 20 drafts. Personal Gmail throttles bursts and a big same-shape
  batch degrades deliverability for *all* your mail, including warm threads. Keep batches
  small and spaced.
- Never reuse identical body text across many recipients — near-duplicate bulk mail is the
  single strongest spam signal. Each `known` email is individually written; cold emails
  share structure but must differ in the specific opening line.
- If a company has no tailored resume yet, the draft is refused (no attachment) — tailor
  first, then draft. A referral email without the matching resume is wasted.

## What the model produces per contact

One file at `outreach/drafts/<slug>.json`:

```json
{
  "to": "amit@example.com",
  "name": "Amit",
  "company": "Stripe",
  "role": "Backend Engineer",
  "relationship": "known",
  "subject": "Referral for Backend Engineer at Stripe — you",
  "body": "Hi Amit,\n\n...",
  "attachment": "out/stripe-backend-engineer/resume.pdf"
}
```

`<slug>` = `<firstname>-<company>` lowercased, e.g. `amit-stripe`. The `attachment` path
is relative to the skill root and must point at a resume Stage 1 already produced.

## Voice

your register: direct, technical, no fluff, no LinkedIn-influencer tone. Short
sentences. No "I hope this email finds you well." No "I am reaching out to express my
keen interest." Write like a competent engineer emailing another engineer.
