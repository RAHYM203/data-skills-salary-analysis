"""One-page PDF of the memo, with the main chart."""
from __future__ import annotations

import re
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate

from .paths import FONTS, IMG

for name, file in (("Inter", "Inter-Regular.ttf"), ("Inter-Bold", "Inter-SemiBold.ttf")):
    pdfmetrics.registerFont(TTFont(name, str(FONTS / file)))
pdfmetrics.registerFontFamily("Inter", normal="Inter", bold="Inter-Bold", italic="Inter", boldItalic="Inter-Bold")

INK, SOFT, VIOLET = HexColor("#1e1a33"), HexColor("#5e5878"), HexColor("#4d39c6")
BODY = ParagraphStyle("body", fontName="Inter", fontSize=9.4, leading=13, textColor=INK, spaceAfter=4)
TITLE = ParagraphStyle("title", parent=BODY, fontName="Inter-Bold", fontSize=18, leading=22, spaceAfter=6)
HEAD = ParagraphStyle("head", parent=BODY, fontName="Inter-Bold", fontSize=11, leading=14, textColor=VIOLET, spaceBefore=6, spaceAfter=3)
BULLET = ParagraphStyle("bullet", parent=BODY, leftIndent=11, bulletIndent=1, spaceAfter=2.5)
NOTE = ParagraphStyle("note", parent=BODY, fontSize=8.4, leading=11.5, textColor=SOFT, spaceBefore=2)
REPO = "github.com/RAHYM203/data-skills-salary-analysis"


def inline(text: str) -> str:
    text = text.replace("&", "&amp;").replace("\n", " ")
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    return re.sub(r"\[(.+?)\]\((.+?)\)", r"\1", text)


def build(source: Path, target: Path) -> None:
    width = A4[0] - 44 * mm
    story = []
    for paragraph in re.split(r"\n\s*\n", source.read_text(encoding="utf-8").strip()):
        if paragraph.startswith("# "):
            story.append(Paragraph(inline(paragraph[2:]), TITLE))
        elif paragraph.startswith("## "):
            story.append(Paragraph(inline(paragraph[3:]), HEAD))
        elif paragraph.startswith("<picture>"):
            path = IMG / re.search(r'src="img/(\w+\.png)"', paragraph)[1]
            pixels_wide, pixels_high = ImageReader(str(path)).getSize()
            shown = width * 0.84
            story.append(Image(str(path), width=shown, height=shown * pixels_high / pixels_wide, hAlign="LEFT"))
        elif paragraph.startswith("- "):
            for item in re.split(r"\n(?=- )", paragraph):
                story.append(Paragraph(inline(item[2:]), BULLET, bulletText="\u2022"))
        elif paragraph.startswith("*") and not paragraph.startswith("**"):
            story.append(Paragraph(inline(paragraph.strip("*")), NOTE))
        else:
            story.append(Paragraph(inline(paragraph), BODY))
    story.append(Paragraph(f'Dashboard, decision guide, pay ranges, data and code: <link href="https://{REPO}"><u>{REPO}</u></link>', NOTE))
    pdf = SimpleDocTemplate(str(target), pagesize=A4, leftMargin=22 * mm, rightMargin=22 * mm, topMargin=15 * mm, bottomMargin=12 * mm,
                            title="AWS, Spark and Snowflake go with about 10% higher pay", author="Rahym", invariant=1)
    pdf.build(story)
    if pdf.page != 1:
        raise SystemExit(f"The memo has {pdf.page} pages; it must fit on one.")
