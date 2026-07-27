#!/usr/bin/env python3
"""Look up HR contacts for a company in outreach/hr_contacts.xlsx.

Called during a tailoring run: once a resume is built for <Company>, this finds
whoever in the sheet works there so a draft can be prepared for them.

Usage:
    python scripts/find_hr.py "Deloitte"      # find contacts for one company
    python scripts/find_hr.py --list          # every company in the sheet
    python scripts/find_hr.py --audit         # data-quality problems

Output is JSON on stdout (one object) so the caller can consume it directly.

Matching is deliberately forgiving: case-insensitive, whitespace/punctuation
normalized, known aliases applied, and substring matching both ways so
"Deloitte Consulting" finds "Deloitte". Emails are cleaned of stray trailing
commas found in the source sheet.
"""

import json
import re
import sys
from pathlib import Path

from openpyxl import load_workbook

SKILL_ROOT = Path(__file__).resolve().parent.parent
SHEET = SKILL_ROOT / "outreach" / "hr_contacts.xlsx"

# Source-sheet spellings that are really the same employer, or plain typos.
ALIASES = {
    "rajorpay": "razorpay",
    "tata 1 mg": "tata 1mg",
    "capegemini": "capgemini",
    "transorg union": "transorg",
}

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")


def norm(s: str) -> str:
    """Lowercase, strip punctuation/extra spaces, apply aliases."""
    s = (s or "").strip().lower()
    s = re.sub(r"[.\-_,]+", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    # drop common corporate suffixes so "Foo Technologies" matches "Foo"
    s = re.sub(r"\b(pvt|private|ltd|limited|inc|llp|llc|technologies|technology|"
               r"consulting|services|solutions|india)\b", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    return ALIASES.get(s, s)


def clean_email(e: str) -> str:
    return (e or "").strip().strip(",;").strip()


def load_rows() -> list:
    if not SHEET.exists():
        print(json.dumps({"error": f"missing sheet: {SHEET}"}))
        sys.exit(1)
    ws = load_workbook(SHEET, data_only=True).active
    rows = []
    for i, r in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
        email = clean_email(str(r[0]) if r[0] else "")
        company = (str(r[1]).strip() if r[1] else "")
        name = (str(r[2]).strip() if r[2] else "")
        if not email:
            continue
        rows.append({
            "row": i, "email": email, "company": company, "hr_name": name,
            "company_norm": norm(company), "valid_email": bool(EMAIL_RE.match(email)),
        })
    return rows


def find(company: str, rows: list) -> list:
    target = norm(company)
    if not target:
        return []
    exact = [r for r in rows if r["company_norm"] == target]
    if exact:
        return exact
    # substring either direction, so "Deloitte Consulting" <-> "Deloitte"
    return [r for r in rows
            if r["company_norm"] and (target in r["company_norm"] or r["company_norm"] in target)]


def main() -> int:
    rows = load_rows()

    if "--list" in sys.argv:
        comps = sorted({r["company"] for r in rows if r["company"]}, key=str.lower)
        print(json.dumps({"total_contacts": len(rows), "companies": comps}, indent=2))
        return 0

    if "--audit" in sys.argv:
        bad = [r for r in rows if not r["valid_email"]]
        seen, dupes = {}, []
        for r in rows:
            k = r["email"].lower()
            if k in seen:
                dupes.append({"email": r["email"], "rows": [seen[k], r["row"]]})
            else:
                seen[k] = r["row"]
        print(json.dumps({
            "total": len(rows),
            "malformed_emails": [{"row": r["row"], "email": r["email"]} for r in bad],
            "duplicate_emails": dupes,
        }, indent=2))
        return 0

    if len(sys.argv) < 2:
        print(json.dumps({"error": "usage: find_hr.py \"<Company>\" | --list | --audit"}))
        return 1

    company = sys.argv[1]
    hits = find(company, rows)
    print(json.dumps({
        "query": company,
        "found": len(hits),
        "contacts": [
            {"hr_name": h["hr_name"], "email": h["email"],
             "company": h["company"], "valid_email": h["valid_email"]}
            for h in hits
        ],
    }, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
