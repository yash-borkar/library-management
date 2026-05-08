#!/usr/bin/env python3
"""
Generate project.pdf from docs/project-report.md using fpdf2 (ASCII-safe output).
Run from repo root: python3 scripts/generate_project_pdf.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from fpdf import FPDF

ROOT = Path(__file__).resolve().parents[1]
MD_PATH = ROOT / "docs" / "project-report.md"
OUT_PATH = ROOT / "project.pdf"


def sanitize(text: str) -> str:
    text = text.replace("\u2014", "-").replace("\u2013", "-")
    text = text.replace("\u2192", "->").replace("\u201c", '"').replace("\u201d", '"')
    return text.encode("latin-1", "replace").decode("latin-1")


class ReportPDF(FPDF):
    def __init__(self) -> None:
        super().__init__()
        self.set_auto_page_break(auto=True, margin=18)

    def footer(self) -> None:
        self.set_y(-15)
        self.set_font("Helvetica", "I", 9)
        self.cell(0, 10, sanitize(f"Page {self.page_no()}"), align="C")


def main() -> int:
    if not MD_PATH.is_file():
        print(f"Missing {MD_PATH}", file=sys.stderr)
        return 1

    raw = MD_PATH.read_text(encoding="utf-8")
    pdf = ReportPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", size=11)

    for line in raw.splitlines():
        line = line.rstrip()
        pdf.set_x(pdf.l_margin)
        if not line:
            pdf.ln(4)
            continue
        if line.startswith("# "):
            pdf.set_font("Helvetica", "B", 16)
            pdf.multi_cell(pdf.epw, 10, sanitize(line[2:]))
            pdf.ln(3)
            pdf.set_font("Helvetica", size=11)
            continue
        if line.startswith("## "):
            pdf.ln(2)
            pdf.set_font("Helvetica", "B", 13)
            pdf.multi_cell(pdf.epw, 8, sanitize(line[3:]))
            pdf.ln(2)
            pdf.set_font("Helvetica", size=11)
            continue
        if line.startswith("### "):
            pdf.set_font("Helvetica", "B", 11)
            pdf.multi_cell(pdf.epw, 7, sanitize(line[4:]))
            pdf.ln(1)
            pdf.set_font("Helvetica", size=11)
            continue
        if line.startswith("| ") and "|" in line[2:]:
            pdf.set_font("Helvetica", size=9)
            pdf.multi_cell(pdf.epw, 5, sanitize(line))
            pdf.set_font("Helvetica", size=11)
            continue
        if line.startswith("- **"):
            inner = re.sub(r"\*\*([^*]+)\*\*", r"\1", line.lstrip("- "))
            pdf.multi_cell(pdf.epw, 6, sanitize("- " + inner))
            continue
        if line.startswith("- "):
            pdf.multi_cell(pdf.epw, 6, sanitize(line))
            continue
        if line.startswith("**Document purpose:**"):
            pdf.set_font("Helvetica", "I", 11)
            pdf.multi_cell(pdf.epw, 6, sanitize(line.replace("**", "")))
            pdf.set_font("Helvetica", size=11)
            continue
        line = re.sub(r"\*\*([^*]+)\*\*", r"\1", line)
        line = re.sub(r"`([^`]+)`", r"\1", line)
        pdf.multi_cell(pdf.epw, 6, sanitize(line))

    pdf.output(OUT_PATH)
    print(f"Wrote {OUT_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
