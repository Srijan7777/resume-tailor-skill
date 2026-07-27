#!/usr/bin/env python3
"""Suppression list for dead / bounced email addresses.

Level-3 (mailbox exists?) can't be checked without sending. So when an address
bounces — or you otherwise learn it's dead — record it here and the pipeline will
never draft to it again.

Usage:
    python scripts/flag_bad.py "someone@example.com" "mailbox not found (bounced)"
    python scripts/flag_bad.py --list
    python scripts/flag_bad.py --check "someone@corp.com"

Stored in outreach/bad_emails.csv (email, reason, flagged_at). make_drafts.py reads
it and skips any match, alongside the tracker dedup.
"""

import csv
import sys
from datetime import datetime, timezone
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
BAD = SKILL_ROOT / "outreach" / "bad_emails.csv"
FIELDS = ["email", "reason", "flagged_at"]


def load() -> dict:
    out = {}
    if BAD.exists():
        with BAD.open(encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                out[r["email"].strip().lower()] = r
    return out


def add(email: str, reason: str) -> int:
    email = email.strip().strip(",;").strip()
    if not email or "@" not in email:
        print(f"error: not an email: {email!r}", file=sys.stderr)
        return 1
    existing = load()
    key = email.lower()
    if key in existing:
        print(f"already flagged: {email}  ({existing[key]['reason']})")
        return 0
    BAD.parent.mkdir(parents=True, exist_ok=True)
    new_file = not BAD.exists()
    with BAD.open("a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new_file:
            w.writeheader()
        w.writerow({"email": email, "reason": reason or "bounced",
                    "flagged_at": datetime.now(timezone.utc).isoformat(timespec="seconds")})
    print(f"flagged: {email}  -> {reason or 'bounced'}")
    print("This address will never be drafted again.")
    return 0


def main() -> int:
    if "--list" in sys.argv:
        rows = load()
        if not rows:
            print("suppression list is empty")
            return 0
        print(f"{len(rows)} suppressed address(es):")
        for r in rows.values():
            print(f"  {r['email']:<40} {r['reason']:<30} {r['flagged_at']}")
        return 0

    if "--check" in sys.argv:
        i = sys.argv.index("--check")
        email = sys.argv[i + 1] if i + 1 < len(sys.argv) else ""
        hit = load().get(email.strip().lower())
        print(f"SUPPRESSED: {hit['reason']}" if hit else "not on the list")
        return 0

    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    return add(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "")


if __name__ == "__main__":
    sys.exit(main())
