#!/usr/bin/env python3
"""Compile a resume .tex and enforce the one-page rule.

Usage:
    python build.py path/to/resume.tex

Exit codes:
    0  compiled cleanly, exactly 1 page
    2  compiled but spilled past 1 page  -> caller MUST tighten and rerun
    3  LaTeX compile error
    4  bad usage / file not found

Prints a short machine-readable summary on the last line:
    RESULT pages=<n> status=<ok|overflow|error>
"""

import re
import shutil
import subprocess
import sys
from pathlib import Path

TEX_ENGINE = "pdflatex"


def find_engine() -> str:
    engine = shutil.which(TEX_ENGINE)
    if not engine:
        print(f"error: {TEX_ENGINE} not found on PATH", file=sys.stderr)
        sys.exit(4)
    return engine


def compile_tex(tex_path: Path) -> subprocess.CompletedProcess:
    """Run pdflatex in the .tex file's own directory so \\input resolves."""
    return subprocess.run(
        [
            find_engine(),
            "-interaction=nonstopmode",
            "-halt-on-error",
            "-file-line-error",
            tex_path.name,
        ],
        cwd=tex_path.parent,
        capture_output=True,
        text=True,
        errors="replace",
    )


def page_count(log_text: str):
    """pdflatex writes 'Output written on x.pdf (N pages, ...)'."""
    m = re.search(r"Output written on .*?\((\d+) pages?", log_text)
    return int(m.group(1)) if m else None


def latex_errors(log_text: str, limit: int = 15):
    lines = [ln for ln in log_text.splitlines() if ln.startswith("!") or ":" in ln[:60] and "Error" in ln]
    return lines[:limit]


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 4

    tex_path = Path(sys.argv[1]).resolve()
    if not tex_path.is_file():
        print(f"error: no such file: {tex_path}", file=sys.stderr)
        return 4

    proc = compile_tex(tex_path)

    log_path = tex_path.with_suffix(".log")
    log_text = log_path.read_text(encoding="utf-8", errors="replace") if log_path.exists() else proc.stdout

    pdf_path = tex_path.with_suffix(".pdf")
    if proc.returncode != 0 or not pdf_path.exists():
        print("LaTeX compile FAILED. First errors:\n")
        for ln in latex_errors(log_text):
            print("   ", ln)
        print(f"\n   full log: {log_path}")
        print("RESULT pages=0 status=error")
        return 3

    pages = page_count(log_text)
    if pages is None:
        print("warning: could not read page count from log; treating as failure")
        print("RESULT pages=0 status=error")
        return 3

    print(f"compiled -> {pdf_path}")
    print(f"pages: {pages}")

    if pages > 1:
        print()
        print("=" * 62)
        print(f"  ONE-PAGE RULE VIOLATED - resume is {pages} pages.")
        print("  Cut content by JD relevance (see references/reframe-rules.md,")
        print("  'Tightening ladder') and recompile. Do NOT ship this PDF.")
        print("=" * 62)
        print(f"RESULT pages={pages} status=overflow")
        return 2

    print("one-page rule: PASS")
    print(f"RESULT pages={pages} status=ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
