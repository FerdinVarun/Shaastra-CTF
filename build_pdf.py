#!/usr/bin/env python3
"""Render FINAL_WRITEUP.md to a PDF using reportlab."""
import re, html
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.platypus import (BaseDocTemplate, SimpleDocTemplate, Paragraph, Spacer, Preformatted,
                                Table, TableStyle, PageBreak, HRFlowable, KeepTogether)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT = Path(r"C:\Users\stali\OneDrive\Desktop\Shaastra CTF")
MD = ROOT / "FINAL_WRITEUP.md"
OUT = ROOT / "Shaastra_CTF_Writeup_CyberKnights.pdf"

FONT_DIR = Path(r"C:\Windows\Fonts")
def reg(name, files):
    for f in files:
        p = FONT_DIR / f
        if p.exists():
            try:
                pdfmetrics.registerFont(TTFont(name, str(p)))
                return True
            except Exception as e:
                print("font fail", f, e)
    return False

body = "Helvetica"; bold = "Helvetica-Bold"; ital = "Helvetica-Oblique"; mono = "Courier"
if reg("SegoeUI", ["segoeui.ttf"]): body = "SegoeUI"
if reg("SegoeUI-Bold", ["segoeuib.ttf"]): bold = "SegoeUI-Bold"
if reg("SegoeUI-Italic", ["segoeuii.ttf"]): ital = "SegoeUI-Italic"
if reg("Consolas", ["consola.ttf"]): mono = "Consolas"
pdfmetrics.registerFontFamily(body, normal=body, bold=bold, italic=ital, boldItalic=bold)

NAVY = colors.HexColor("#1b2a4a")
ACCENT = colors.HexColor("#0b6bcb")
GREY = colors.HexColor("#555555")

styles = {
    "h1": ParagraphStyle("h1", fontName=bold, fontSize=20, leading=25, textColor=NAVY, spaceBefore=6, spaceAfter=10),
    "h2": ParagraphStyle("h2", fontName=bold, fontSize=12.5, leading=16, textColor=ACCENT, spaceBefore=10, spaceAfter=4),
    "h3": ParagraphStyle("h3", fontName=bold, fontSize=10.5, leading=14, textColor=NAVY, spaceBefore=7, spaceAfter=2),
    "body": ParagraphStyle("body", fontName=body, fontSize=9.5, leading=13.5, spaceAfter=4, textColor=colors.HexColor("#111111")),
    "bullet": ParagraphStyle("bullet", fontName=body, fontSize=9.5, leading=13.5, leftIndent=12, bulletIndent=3, spaceAfter=2),
    "code": ParagraphStyle("code", fontName=mono, fontSize=8, leading=10.2, textColor=colors.HexColor("#102030"),
                           backColor=colors.HexColor("#f2f4f8"), borderPadding=4, leftIndent=4, spaceBefore=3, spaceAfter=6),
    "cell": ParagraphStyle("cell", fontName=body, fontSize=8, leading=10.5),
    "cellh": ParagraphStyle("cellh", fontName=bold, fontSize=8, leading=10.5, textColor=colors.white),
    "cover_t": ParagraphStyle("ct", fontName=bold, fontSize=30, leading=36, alignment=TA_CENTER, textColor=NAVY),
    "cover_s": ParagraphStyle("cs", fontName=body, fontSize=14, leading=20, alignment=TA_CENTER, textColor=ACCENT),
    "cover_m": ParagraphStyle("cm", fontName=body, fontSize=11, leading=17, alignment=TA_CENTER, textColor=colors.HexColor("#222222")),
}

def inline(s):
    s = html.escape(s, quote=False)
    # protect inline code first
    codes = []
    def keep_code(m):
        codes.append(m.group(1)); return f"\x00{len(codes)-1}\x00"
    s = re.sub(r"`([^`]+)`", keep_code, s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<![\w*])\*([^*\n]+)\*(?![\w*])", r"<i>\1</i>", s)
    for i, c in enumerate(codes):
        s = s.replace(f"\x00{i}\x00", f'<font name="{mono}" size="8.5" color="#0b3d6e">{c}</font>')
    return s

def make_table(rows):
    widths = None
    n = max(len(r) for r in rows)
    data = []
    for ri, r in enumerate(rows):
        r = r + [""] * (n - len(r))
        st = styles["cellh"] if ri == 0 else styles["cell"]
        data.append([Paragraph(inline(c), st) for c in r])
    t = Table(data, repeatRows=1, hAlign="LEFT", colWidths=[28*mm, 42*mm, 22*mm, 80*mm] if n == 4 else None)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f3f6fb")]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#b9c2d0")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    return t

BREAK_ON_H1 = True

def parse(md):
    lines = md.split("\n")
    story = []
    i = 0
    cover_done = False
    first_h1 = True
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("```"):
            buf = []; i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                buf.append(lines[i]); i += 1
            i += 1
            txt = html.escape("\n".join(buf), quote=False).replace(" ", "&nbsp;")
            story.append(Preformatted("\n".join(buf), styles["code"]))
            story.append(Spacer(1, 2))
            continue
        if ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            story.append(Spacer(1, 3)); story.append(make_table(rows)); story.append(Spacer(1, 6))
            continue
        if ln.startswith("### "):
            story.append(Paragraph(inline(ln[4:].strip()), styles["h3"]))
        elif ln.startswith("## "):
            story.append(Paragraph(inline(ln[3:].strip()), styles["h2"]))
        elif ln.startswith("# "):
            txt = ln[2:].strip()
            if first_h1:
                first_h1 = False
                story.append(Paragraph(inline(txt), styles["h1"]))
            else:
                # each challenge starts on a new page (detailed PDF) or just gets a rule (simple PDF)
                if BREAK_ON_H1:
                    story.append(PageBreak())
                story.append(Paragraph(inline(txt), styles["h1"]))
        elif ln.strip() == "---":
            story.append(HRFlowable(width="100%", thickness=0.7, color=colors.HexColor("#c7ced9"), spaceBefore=4, spaceAfter=4))
        elif re.match(r"^\s*[-*] ", ln):
            txt = re.sub(r"^\s*[-*] ", "", ln)
            story.append(Paragraph(inline(txt), styles["bullet"], bulletText="\u2022"))
        elif re.match(r"^\s*\d+\.\s", ln):
            m = re.match(r"^\s*(\d+)\.\s+(.*)", ln)
            story.append(Paragraph(inline(m.group(2)), styles["bullet"], bulletText=m.group(1) + "."))
        elif ln.strip() == "":
            pass
        else:
            # paragraph until blank / special
            buf = [ln.strip()]; i += 1
            while i < len(lines) and lines[i].strip() != "" and not re.match(r"^(#|\||```|-\s|\d+\.\s|---)", lines[i]):
                buf.append(lines[i].strip()); i += 1
            story.append(Paragraph(inline(" ".join(buf)), styles["body"]))
            continue
        i += 1
    return story

def on_page(canvas, doc):
    canvas.saveState()
    canvas.setFont(body, 7.5)
    canvas.setFillColor(GREY)
    canvas.drawString(16*mm, 10*mm, "Team Cyber Knights — Shaastra CTF Prelims Round 2 Writeup")
    canvas.drawRightString(A4[0]-16*mm, 10*mm, f"Page {doc.page}")
    canvas.restoreState()

def main():
    md = MD.read_text(encoding="utf-8")
    flow = parse(md)
    doc = SimpleDocTemplate(str(OUT), pagesize=A4, leftMargin=16*mm, rightMargin=16*mm, topMargin=16*mm, bottomMargin=16*mm,
                            title="Shaastra CTF Prelims Round 2 — Writeup — Team Cyber Knights", author="Cyber Knights (Ferdin varun B, Thilak C)")
    doc.build(flow, onFirstPage=on_page, onLaterPages=on_page)
    print("PDF written:", OUT, OUT.stat().st_size, "bytes")

if __name__ == "__main__":
    main()
