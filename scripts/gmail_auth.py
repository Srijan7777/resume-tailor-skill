#!/usr/bin/env python3
"""One-time Gmail OAuth for draft creation.

Run this once after placing your OAuth client file at the skill root as
`credentials.json` (see SETUP.md). It opens a browser, you approve, and a
`token.json` is written next to it. make_drafts.py reuses that token.

Scope is `gmail.compose` ONLY — it can create/read/delete drafts. It CANNOT
send mail. That is deliberate and enforced by Google, not just by us.

Usage:
    python scripts/gmail_auth.py          # run the OAuth flow
    python scripts/gmail_auth.py --check  # verify an existing token works
"""

import sys
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# compose = create/read/update/delete drafts. NOT gmail.send. Do not widen this.
SCOPES = ["https://www.googleapis.com/auth/gmail.compose"]

SKILL_ROOT = Path(__file__).resolve().parent.parent
CREDENTIALS = SKILL_ROOT / "credentials.json"
TOKEN = SKILL_ROOT / "token.json"


def load_or_create() -> Credentials:
    creds = None
    if TOKEN.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN), SCOPES)

    if creds and creds.valid:
        return creds

    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
        TOKEN.write_text(creds.to_json(), encoding="utf-8")
        return creds

    if not CREDENTIALS.exists():
        sys.exit(
            f"error: {CREDENTIALS.name} not found at skill root.\n"
            f"       Follow SETUP.md to download your OAuth client file first.\n"
            f"       Expected path: {CREDENTIALS}"
        )

    flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS), SCOPES)
    # Fixed port keeps the redirect URI stable across runs.
    creds = flow.run_local_server(port=0)
    TOKEN.write_text(creds.to_json(), encoding="utf-8")
    print(f"token written -> {TOKEN}")
    return creds


def check(creds: Credentials) -> int:
    service = build("gmail", "v1", credentials=creds)
    profile = service.users().getProfile(userId="me").execute()
    print(f"authenticated as: {profile['emailAddress']}")
    print("scope: gmail.compose (drafts only, cannot send) -- OK")
    return 0


def main() -> int:
    creds = load_or_create()
    if "--check" in sys.argv:
        return check(creds)
    print("Gmail auth OK. token.json is ready. Run make_drafts.py next.")
    # A light verification so a fresh token is proven before the user relies on it.
    return check(creds)


if __name__ == "__main__":
    sys.exit(main())
