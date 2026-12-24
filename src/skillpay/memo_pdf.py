"""One-page PDF of the memo."""
from __future__ import annotations

import re
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate

INK, GREEN = HexColor("#1d1d1f"), HexColor("#0a7d4f")
BODY = ParagraphStyle("body", fontName="Helvetica", fontSize=10.5, leading=15, textColor=INK, spaceAfter=6)
TITLE = ParagraphStyle("title", parent=BODY, fontName="Helvetica-Bold", fontSize=17, leading=21, spaceAfter=6)
HEAD = ParagraphStyle("head", parent=BODY, fontName="Helvetica-Bold", fontSize=11.5, leading=15, textColor=GREEN, spaceBefore=7, spaceAfter=3)
BULLET = ParagraphStyle("bullet", parent=BODY, leftIndent=12, bulletIndent=2, spaceAfter=3)
HEAD_NOTE = ParagraphStyle("note", parent=BODY, fontSize=9.5, leading=13, spaceBefore=10)
REPO = "github.com/RAHYM203/data-skills-salary-analysis"


def inline(text: str) -> str:
    text = text.replace("&", "&amp;")
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"\[(.+?)\]\((.+?)\)", r"\1", text)
    return re.sub(r"(?<!\*)\*(?!\*)(.+?)\*", r"<i>\1</i>", text)


def build(source: Path, target: Path) -> None:
    story = []
    for paragraph in re.split(r"\n\s*\n", source.read_text(encoding="utf-8").strip()):
        if paragraph.startswith("# "):
            story.append(Paragraph(inline(paragraph[2:]), TITLE))
        elif paragraph.startswith("## "):
            story.append(Paragraph(inline(paragraph[3:]), HEAD))
        elif paragraph.startswith("- "):
            for item in re.split(r"\n(?=- )", paragraph):
                story.append(Paragraph(inline(item[2:].replace("\n", " ")), BULLET, bulletText="\u2022"))
        else:
            story.append(Paragraph(inline(paragraph.replace("\n", " ")), BODY))
    story.append(Paragraph(f'Dashboard, decision guide, pay ranges, data and code: <link href="https://{REPO}"><u>{REPO}</u></link>', HEAD_NOTE))
    pdf = SimpleDocTemplate(str(target), pagesize=A4, leftMargin=24 * mm, rightMargin=24 * mm, topMargin=20 * mm, bottomMargin=16 * mm,
                            title="Which data skill goes with higher pay?", author="Rahym", invariant=1)
    pdf.build(story)
    if pdf.page != 1:
        raise SystemExit(f"The memo has {pdf.page} pages; it must fit on one.")
