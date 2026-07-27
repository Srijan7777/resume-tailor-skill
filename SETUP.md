# Gmail API setup — one time, ~15 minutes

This lets the pipeline create **drafts** in your Gmail. It uses the `gmail.compose`
scope, which can create/read/delete drafts and **cannot send mail** — that's enforced by
Google, not just by our code. You review and send every email yourself.

Do this once. After that, `make_drafts.py` just works.

## 1. Create a Google Cloud project

1. Go to https://console.cloud.google.com/ (sign in as you@example.com).
2. Top bar → project dropdown → **New Project**. Name it `resume-outreach`. Create.
3. Make sure that project is selected in the top bar.

## 2. Enable the Gmail API

1. Search bar → "Gmail API" → **Enable**.

## 3. Configure the OAuth consent screen

1. Left menu → **APIs & Services → OAuth consent screen**.
2. User type: **External** → Create.
3. App name `resume-outreach`, your email for support + developer contact. Save & continue.
4. **Scopes** step: Add `.../auth/gmail.compose` (search "compose"). Save & continue.
5. **Test users** step: add your own email (you@example.com). Save & continue.
   - Leaving the app in "testing" is fine — you're the only user. No Google review needed.

## 4. Create an OAuth client (desktop)

1. Left menu → **APIs & Services → Credentials**.
2. **Create Credentials → OAuth client ID**.
3. Application type: **Desktop app**. Name `resume-outreach-desktop`. Create.
4. **Download JSON.** Rename it to `credentials.json` and put it at the skill root:
   ```
   C:\Users\you\.claude\skills\resume-tailor\credentials.json
   ```

## 5. Authorize

```bash
cd "~/.claude/skills/resume-tailor"
python scripts/gmail_auth.py
```

A browser opens → pick your account → "Google hasn't verified this app" → **Continue**
(it's your own app) → allow **compose** access. On success a `token.json` appears at the
skill root and the script prints `authenticated as: ...`.

Verify any time with:
```bash
python scripts/gmail_auth.py --check
```

## Security notes

- `credentials.json` and `token.json` are **gitignored** and stay on this machine only.
- The token grants draft access to your account. If you ever want to revoke it:
  https://myaccount.google.com/permissions → remove `resume-outreach`. Then delete
  `token.json`.
- Never commit either file or paste their contents anywhere.

## If setup isn't possible

If you can't create a Cloud project (org policy, etc.), tell me — we fall back to the
"review folder" mode: the pipeline writes each email as a `.txt` + the matched PDF into a
folder and you paste them into Gmail. No API, more manual clicks.
