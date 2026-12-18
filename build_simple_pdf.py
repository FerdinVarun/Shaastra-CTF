#!/usr/bin/env python3
"""Render SIMPLE_WRITEUP.md to Shaastra_CTF_Writeup_Simple.pdf (reuses the renderer in build_pdf.py)."""
import build_pdf as B
from reportlab.platypus import SimpleDocTemplate, PageBreak
from reportlab.lib.pagesizes import A4

MD = B.ROOT / "SIMPLE_WRITEUP.md"
OUT = B.ROOT / "Shaastra_CTF_Writeup_Simple.pdf"

def main():
    B.MD = MD
    B.OUT = OUT
    B.BREAK_ON_H1 = False
    md = MD.read_text(encoding="utf-8")
    flow = B.parse(md)
    doc = SimpleDocTemplate(str(OUT), pagesize=A4, leftMargin=16*B.mm, rightMargin=16*B.mm,
                            topMargin=16*B.mm, bottomMargin=16*B.mm,
                            title="Shaastra CTF Prelims Round 2 — Simple Writeup — Team Cyber Knights",
                            author="Cyber Knights (Ferdin varun B, Thilak C)")
    doc.build(flow, onFirstPage=B.on_page, onLaterPages=B.on_page)
    print("PDF written:", OUT, OUT.stat().st_size, "bytes")

if __name__ == "__main__":
    main()
