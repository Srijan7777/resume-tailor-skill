#!/usr/bin/env python3
"""Turn per-contact draft specs into Gmail drafts. Never sends.

Pipeline:
    contacts.xlsx  --(model writes)-->  outreach/drafts/<slug>.json  --(this)-->  Gmail drafts

Each JSON draft spec:
    {
      "to":         "amit@example.com",
      "name":       "Amit",
      "company":    "Stripe",
      "role":       "Backend Engineer",
      "relationship": "known" | "cold",
      "subject":    "...",
      "body":       "...plain text...",
      "attachment": "out/stripe-backend-engineer/resume.pdf"   # optional, relative to skill root
    }

Guardrails (all enforced here, not optional):
  * Creates DRAFTS ONLY. Scope is gmail.compose; sending is impossible with this token.
  * Dedup: a (email, company) already in tracker.csv is skipped.
  * Cold contacts are created but logged with [COLD] so you send them one at a time.
  * Aborts if a run would create more than MAX_PER_RUN drafts, unless --force.

Usage:
    python scripts/make_drafts.py                 # process outreach/drafts/*.json
    python scripts/make_drafts.py --dry-run       # show what it WOULD do, touch nothing
    python scripts/make_drafts.py --force         # bypass the volume cap
"""

import base64
import csv
import json
import sys
from datetime import datetime, timezone
from email.message import EmailMessage
from pathlib import Path

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/gmail.compose"]
SKILL_ROOT = Path(__file__).resolve().parent.parent
TOKEN = SKILL_ROOT / "token.json"
DRAFTS_DIR = SKILL_ROOT / "outreach" / "drafts"
TRACKER = SKILL_ROOT / "outreach" / "tracker.csv"
BAD_EMAILS = SKILL_ROOT / "outreach" / "bad_emails.csv"

MAX_PER_RUN = 20  # deliverability guardrail; --force to override
TRACKER_FIELDS = ["name", "email", "company", "role", "relationship",
                  "draft_created_at", "sent", "replied"]


def die(msg: str) -> "None":
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(1)


def load_creds() -> Credentials:
    if not TOKEN.exists():
        die(f"{TOKEN.name} missing. Run: python scripts/gmail_auth.py")
    creds = Credentials.from_authorized_user_file(str(TOKEN), SCOPES)
    if not creds or not creds.valid:
        die("token invalid/expired. Re-run: python scripts/gmail_auth.py")
    return creds


def load_suppressed() -> dict:
    """email_lower -> reason, for addresses known dead (bounced etc.)."""
    out = {}
    if BAD_EMAILS.exists():
        with BAD_EMAILS.open(encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                out[r["email"].strip().lower()] = r.get("reason", "suppressed")
    return out


def load_tracker() -> set:
    """Return set of (email_lower, company_lower) already drafted."""
    seen = set()
    if TRACKER.exists():
        with TRACKER.open(encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                seen.add((row.get("email", "").strip().lower(),
                          row.get("company", "").strip().lower()))
    return seen


def append_tracker(rows: list) -> None:
    TRACKER.parent.mkdir(parents=True, exist_ok=True)
    new_file = not TRACKER.exists()
    with TRACKER.open("a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=TRACKER_FIELDS)
        if new_file:
            w.writeheader()
        for r in rows:
            w.writerow(r)


def load_specs() -> list:
    if not DRAFTS_DIR.exists():
        die(f"no drafts dir at {DRAFTS_DIR}. The model writes specs there first.")
    specs = []
    for p in sorted(DRAFTS_DIR.glob("*.json")):
        try:
            specs.append((p, json.loads(p.read_text(encoding="utf-8"))))
        except json.JSONDecodeError as e:
            die(f"bad JSON in {p.name}: {e}")
    if not specs:
        die(f"no *.json specs in {DRAFTS_DIR}")
    return specs


def validate(spec: dict, src: Path) -> None:
    for field in ("to", "subject", "body", "company"):
        if not spec.get(field):
            die(f"{src.name}: missing required field '{field}'")
    rel = spec.get("relationship", "cold")
    if rel not in ("known", "cold"):
        die(f"{src.name}: relationship must be 'known' or 'cold', got {rel!r}")
    att = spec.get("attachment")
    if att and not (SKILL_ROOT / att).is_file():
        die(f"{src.name}: attachment not found: {att} "
            f"(tailor the resume for this company first)")


def build_message(spec: dict) -> dict:
    msg = EmailMessage()
    msg["To"] = spec["to"]
    msg["Subject"] = spec["subject"]
    msg.set_content(spec["body"])

    att = spec.get("attachment")
    if att:
        data = (SKILL_ROOT / att).read_bytes()
        fname = f"Your_Name_{spec['company'].replace(' ', '_')}.pdf"
        msg.add_attachment(data, maintype="application", subtype="pdf", filename=fname)

    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
    return {"message": {"raw": raw}}


def main() -> int:
    dry = "--dry-run" in sys.argv
    force = "--force" in sys.argv

    specs = load_specs()
    seen = load_tracker()
    suppressed = load_suppressed()

    queued, skipped = [], []
    for src, spec in specs:
        validate(spec, src)
        email_l = spec["to"].strip().lower()
        if email_l in suppressed:
            skipped.append((src, spec, f"SUPPRESSED: {suppressed[email_l]}"))
            continue
        key = (email_l, spec["company"].strip().lower())
        if key in seen:
            skipped.append((src, spec, "already in tracker"))
            continue
        queued.append((src, spec))
        seen.add(key)  # dedup within this run too

    print(f"specs: {len(specs)}   to-create: {len(queued)}   skipped: {len(skipped)}")
    for src, spec, why in skipped:
        print(f"  skip  {spec.get('to','?'):<32} {why}")

    if len(queued) > MAX_PER_RUN and not force:
        die(f"{len(queued)} drafts exceeds the {MAX_PER_RUN}/run deliverability cap. "
            f"Split the batch, or pass --force if you're sure.")

    cold = [s for _, s in queued if s.get("relationship", "cold") == "cold"]
    if cold:
        print(f"\n  {len(cold)} COLD contact(s) in this batch. They will be drafted, "
              f"but SEND THEM ONE AT A TIME, deliberately:")
        for s in cold:
            print(f"    [COLD] {s['to']}  ({s['company']})")

    if dry:
        print("\n--dry-run: nothing created.")
        for _, spec in queued:
            tag = "[COLD]" if spec.get("relationship") == "cold" else "[warm]"
            att = "with PDF" if spec.get("attachment") else "NO ATTACHMENT"
            print(f"  would draft {tag} -> {spec['to']:<32} {spec['company']:<16} {att}")
        return 0

    creds = load_creds()
    service = build("gmail", "v1", credentials=creds)

    created_rows, made = [], 0
    for src, spec in queued:
        body = build_message(spec)
        draft = service.users().drafts().create(userId="me", body=body).execute()
        made += 1
        tag = "[COLD]" if spec.get("relationship") == "cold" else "[warm]"
        print(f"  draft {tag} id={draft['id']}  ->  {spec['to']}  ({spec['company']})")
        created_rows.append({
            "name": spec.get("name", ""),
            "email": spec["to"],
            "company": spec["company"],
            "role": spec.get("role", ""),
            "relationship": spec.get("relationship", "cold"),
            "draft_created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "sent": "",
            "replied": "",
        })

    append_tracker(created_rows)
    print(f"\ncreated {made} Gmail draft(s). Open Gmail -> Drafts, review, and send.")
    print("NOTHING was sent. tracker.csv updated.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
