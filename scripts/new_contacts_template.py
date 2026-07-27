#!/usr/bin/env python3
"""Write a blank contacts.xlsx the user fills in for outreach.

Usage:
    python scripts/new_contacts_template.py          # writes outreach/contacts.xlsx
    python scripts/new_contacts_template.py --force   # overwrite if it exists
"""

import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.styles import Font, PatternFill

SKILL_ROOT = Path(__file__).resolve().parent.parent
OUT = SKILL_ROOT / "outreach" / "contacts.xlsx"

COLUMNS = [
    ("name", "First name only, used in the greeting. e.g. Amit"),
    ("email", "Recipient email. Required."),
    ("company", "Must match the tailored folder, e.g. 'Stripe' -> out/stripe-*/"),
    ("role", "The role you're targeting there. e.g. Backend Engineer"),
    ("relationship", "'known' (you've interacted) or 'cold' (stranger). Drives tone + send caution."),
    ("job_url", "Optional. The posting link, included in the email."),
    ("notes", "Optional. Anything personal to weave in: mutual contact, a project of theirs, why them."),
]

EXAMPLES = [
    ["Amit", "amit@example.com", "Stripe", "Backend Engineer", "known",
     "https://stripe.com/jobs/123", "We interned together at PrevCo; he's on payments infra now."],
    ["Neha", "neha@example.com", "Razorpay", "SDE 2", "cold",
     "https://razorpay.com/careers/456", "Saw her talk on idempotent payment webhooks."],
]


def main() -> int:
    if OUT.exists() and "--force" not in sys.argv:
        print(f"{OUT} already exists. Pass --force to overwrite.")
        return 1

    OUT.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook()
    ws = wb.active
    ws.title = "contacts"

    header_fill = PatternFill("solid", fgColor="1F2937")
    header_font = Font(bold=True, color="FFFFFF")
    for c, (name, help_text) in enumerate(COLUMNS, start=1):
        cell = ws.cell(row=1, column=c, value=name)
        cell.fill = header_fill
        cell.font = header_font
        cell.comment = Comment(help_text, "resume-tailor")
        ws.column_dimensions[cell.column_letter].width = max(14, len(help_text) // 3)

    note_font = Font(italic=True, color="6B7280")
    for r, row in enumerate(EXAMPLES, start=2):
        for c, val in enumerate(row, start=1):
            ws.cell(row=r, column=c, value=val).font = note_font

    ws.cell(row=len(EXAMPLES) + 3, column=1,
            value="^ delete the two grey example rows before running make_drafts.")

    ws.freeze_panes = "A2"
    wb.save(OUT)
    print(f"wrote template -> {OUT}")
    print("Fill it in (delete the example rows), then the model generates drafts from it.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
