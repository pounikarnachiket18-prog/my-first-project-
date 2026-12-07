"""Build the readable current-affairs PDF from content.py.

Usage: python3 build.py [output.pdf]
"""
import re
import sys
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.fonts import addMapping
from reportlab.platypus import (BaseDocTemplate, CondPageBreak, Frame, KeepTogether, NextPageTemplate,
                                PageBreak, PageTemplate, Paragraph, Spacer, Table, TableStyle)

sys.path.insert(0, str(Path(__file__).parent))
import content as C  # noqa: E402

# ---------------------------------------------------------------- fonts
FD = "/usr/share/fonts/truetype/crosextra/"
for name, fn in [("Body", "Carlito-Regular.ttf"), ("Body-B", "Carlito-Bold.ttf"),
                 ("Body-I", "Carlito-Italic.ttf"), ("Body-BI", "Carlito-BoldItalic.ttf"),
                 ("Serif-I", "Caladea-Italic.ttf"), ("Serif-B", "Caladea-Bold.ttf")]:
    pdfmetrics.registerFont(TTFont(name, FD + fn))
addMapping("Body", 0, 0, "Body")
addMapping("Body", 1, 0, "Body-B")
addMapping("Body", 0, 1, "Body-I")
addMapping("Body", 1, 1, "Body-BI")

# ---------------------------------------------------------------- colours
NAVY = colors.HexColor("#1F2A44")
INK = colors.HexColor("#222222")
MUTED = colors.HexColor("#5B6475")
HL = "#FFF176"
SEC_COL = {"A": "#1565C0", "B": "#2E7D32", "C": "#6A1B9A", "D": "#C62828", "E": "#EF6C00"}
SCHEME_BG = colors.HexColor("#E8F5E9")
ORG_BG = colors.HexColor("#E3F2FD")
FACT_BG = colors.HexColor("#FFFDE7")
TERM_BG = colors.HexColor("#F4F5F7")
EXAM_BG = colors.HexColor("#F3E5F5")

PAGE_W, PAGE_H = A4
MARGIN = 18 * mm
CONTENT_W = PAGE_W - 2 * MARGIN

# ---------------------------------------------------------------- styles
def S(name, **kw):
    base = dict(fontName="Body", fontSize=11.5, leading=16.5, textColor=INK)
    base.update(kw)
    return ParagraphStyle(name, **base)

body = S("body", spaceAfter=6)
small = S("small", fontSize=10.5, leading=14.5)
label = S("label", fontName="Body-B", fontSize=9.5, leading=12, spaceBefore=6, spaceAfter=2)
bullet = S("bullet", leftIndent=12, bulletIndent=2, spaceAfter=2)
title_st = S("title", fontName="Body-B", fontSize=13.5, leading=17.5, textColor=colors.white)
tag_st = S("tag", fontName="Body-B", fontSize=8.5, leading=10, alignment=TA_CENTER)
box_title = S("boxtitle", fontName="Body-B", fontSize=9.5, leading=12)
quote_st = S("quote", fontName="Serif-I", fontSize=17, leading=24, alignment=TA_CENTER, textColor=NAVY)
quote_by = S("quoteby", fontName="Body-B", fontSize=11, alignment=TA_CENTER, textColor=MUTED)
h1 = S("h1", fontName="Body-B", fontSize=24, leading=30, textColor=NAVY, spaceAfter=6)
h2 = S("h2", fontName="Body-B", fontSize=16, leading=21, textColor=NAVY, spaceBefore=6, spaceAfter=6)


def md(text):
    """Convert the light markup in content.py into reportlab paragraph XML."""
    t = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    t = t.replace("&lt;br/&gt;", "<br/>")
    t = t.replace("-&gt;", "→")
    t = re.sub(r"\[\[(.+?)\]\]", rf'<font backColor="{HL}"><b>\1</b></font>', t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<i>\1</i>", t)
    return t


def P(text, style=body):
    return Paragraph(md(text), style)


def box(flowables, bg, border, pad=7):
    t = Table([[flowables]], colWidths=[CONTENT_W])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("LINEBEFORE", (0, 0), (0, -1), 3, border),
        ("LEFTPADDING", (0, 0), (-1, -1), pad + 3), ("RIGHTPADDING", (0, 0), (-1, -1), pad),
        ("TOPPADDING", (0, 0), (-1, -1), pad), ("BOTTOMPADDING", (0, 0), (-1, -1), pad),
    ]))
    return t


def kv_table(rows, label_w=34 * mm, bg=None):
    data = [[Paragraph(md(f"**{k}**"), small), Paragraph(md(v), small)] for k, v in rows]
    t = Table(data, colWidths=[label_w, CONTENT_W - label_w - 20])
    st = [("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("LEFTPADDING", (0, 0), (-1, -1), 2), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
          ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
          ("LINEBELOW", (0, 0), (-1, -2), 0.3, colors.HexColor("#C8CCD4"))]
    t.setStyle(TableStyle(st))
    return t


# ---------------------------------------------------------------- page decoration
def watermark(canv):
    canv.saveState()
    canv.setFillColor(colors.HexColor("#1F2A44"))
    canv.setFillAlpha(0.045)
    canv.setFont("Body-B", 54)
    canv.translate(PAGE_W / 2, PAGE_H / 2)
    canv.rotate(35)
    canv.drawCentredString(0, 20, "RBI GRADE A")
    canv.setFont("Body-B", 30)
    canv.drawCentredString(0, -30, "Current Affairs · Nov 2026 · Week 1")
    canv.restoreState()


def on_page(canv, doc):
    watermark(canv)
    canv.saveState()
    canv.setFont("Body", 9)
    canv.setFillColor(MUTED)
    canv.drawString(MARGIN, PAGE_H - 11 * mm, "Current Affairs Explained  |  November 2026 – Week 1 (1–9 Nov)")
    canv.drawRightString(PAGE_W - MARGIN, PAGE_H - 11 * mm, "RBI Grade A · NABARD · Bank PO")
    canv.setStrokeColor(colors.HexColor("#D5D9E0"))
    canv.line(MARGIN, PAGE_H - 13 * mm, PAGE_W - MARGIN, PAGE_H - 13 * mm)
    canv.drawCentredString(PAGE_W / 2, 9 * mm, f"Page {doc.page}")
    canv.restoreState()


def on_cover(canv, doc):
    canv.saveState()
    canv.setFillColor(NAVY)
    canv.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)
    canv.setFillColor(colors.HexColor("#FFD54F"))
    canv.rect(0, PAGE_H - 145 * mm, PAGE_W, 5, fill=1, stroke=0)
    canv.setFillColor(colors.white)
    canv.setFont("Body-B", 15)
    canv.drawCentredString(PAGE_W / 2, PAGE_H - 60 * mm, C.COVER["for"])
    canv.setFont("Body-B", 34)
    canv.drawCentredString(PAGE_W / 2, PAGE_H - 85 * mm, C.COVER["title"])
    canv.setFillColor(colors.HexColor("#FFD54F"))
    canv.setFont("Body-B", 46)
    canv.drawCentredString(PAGE_W / 2, PAGE_H - 115 * mm, C.COVER["month"])
    canv.setFillColor(colors.white)
    canv.setFont("Body-B", 24)
    canv.drawCentredString(PAGE_W / 2, PAGE_H - 131 * mm, C.COVER["week"])
    q, who = C.COVER["quote"]
    canv.setFont("Serif-I", 19)
    canv.drawCentredString(PAGE_W / 2, PAGE_H * 0.36, f"“{q}”")
    canv.setFont("Body-B", 13)
    canv.setFillColor(colors.HexColor("#B0BEC5"))
    canv.drawCentredString(PAGE_W / 2, PAGE_H * 0.36 - 26, f"— {who}")
    canv.setFont("Body", 11)
    canv.drawCentredString(PAGE_W / 2, 28 * mm,
                           "Only exam-relevant news · Explained from zero · Scheme & organisation background")
    canv.restoreState()


# ---------------------------------------------------------------- building blocks
def quote_block(q, who):
    inner = [Spacer(1, 4), Paragraph(f"“{q}”", quote_st), Spacer(1, 4), Paragraph(f"— {who}", quote_by), Spacer(1, 4)]
    t = Table([[inner]], colWidths=[CONTENT_W])
    t.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 1.2, colors.HexColor("#FFD54F")),
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#FFFBEA")),
        ("TOPPADDING", (0, 0), (-1, -1), 10), ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
    ]))
    return KeepTogether([Spacer(1, 10), t, Spacer(1, 10)])


def title_bar(text, tag, col, number):
    tag_text = "MUST READ" if tag == "MUST" else "GOOD TO KNOW"
    tag_bg = colors.HexColor("#FFD54F") if tag == "MUST" else colors.white
    tcell = Table([[Paragraph(tag_text, tag_st)]], colWidths=[24 * mm])
    tcell.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), tag_bg),
                               ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
    t = Table([[Paragraph(md(f"{number}. {text}"), title_st), tcell]],
              colWidths=[CONTENT_W - 30 * mm, 30 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(col)),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (0, 0), 9), ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    return t


def lab(text, col):
    return Paragraph(f'<font color="{col}">{text}</font>', label)


def card(item, col, number):
    out = []
    head = [title_bar(item["title"], item["tag"], col, number), Spacer(1, 4)]
    if "bites" in item:
        first = [lab("IN SHORT", col)]
        bl = [Paragraph(md(b), bullet, bulletText="•") for b in item["bites"]]
        out.append(KeepTogether(head + first + bl[:1]))
        out.extend(bl[1:])
    else:
        out.append(KeepTogether(head + [lab("WHAT HAPPENED (in simple words)", col), P(item["what"])]))
        und = item.get("understand", [])
        if und:
            out.append(KeepTogether([lab("LET'S UNDERSTAND - from zero", col), P(und[0])]))
            out.extend(P(u) for u in und[1:])
        if item.get("terms"):
            out.append(Spacer(1, 3))
            out.append(box([Paragraph("WORDS YOU SHOULD KNOW", box_title), Spacer(1, 2),
                            kv_table(item["terms"], 22 * mm)], TERM_BG, colors.HexColor("#90A4AE")))
        if item.get("scheme"):
            out.append(Spacer(1, 5))
            out.append(box([Paragraph('<font color="#2E7D32">SCHEME FILE - background of the scheme</font>', box_title),
                            Spacer(1, 2), kv_table(item["scheme"])], SCHEME_BG, colors.HexColor("#2E7D32")))
        if item.get("org"):
            out.append(Spacer(1, 5))
            out.append(box([Paragraph('<font color="#1565C0">ORGANISATION FILE</font>', box_title),
                            Spacer(1, 2), kv_table(item["org"], 32 * mm)], ORG_BG, colors.HexColor("#1565C0")))
        if item.get("facts"):
            out.append(Spacer(1, 5))
            fl = [Paragraph('<font color="#8D6E00">FACTS TO REMEMBER</font>', box_title), Spacer(1, 2)]
            fl += [Paragraph(md(f), bullet, bulletText="•") for f in item["facts"]]
            out.append(box(fl, FACT_BG, colors.HexColor("#FBC02D")))
    if item.get("exam"):
        out.append(Spacer(1, 5))
        out.append(box([Paragraph(md("**EXAM ANGLE:** " + item["exam"]), small)], EXAM_BG, colors.HexColor("#8E24AA"), pad=5))
    out.append(Spacer(1, 16))
    return out


def section_header(sec):
    col = colors.HexColor(SEC_COL[sec["key"]])
    t = Table([[Paragraph(f'<font color="white">SECTION {sec["key"]}</font>',
                          S("sk", fontName="Body-B", fontSize=11, leading=13)),
                ],
               [Paragraph(f'<font color="white">{sec["name"]}</font>',
                          S("sn", fontName="Body-B", fontSize=24, leading=29))],
               [Paragraph(f'<font color="#ECEFF1">{md(sec["subtitle"])}</font>',
                          S("ss", fontSize=12, leading=15))]],
              colWidths=[CONTENT_W])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), col),
                           ("LEFTPADDING", (0, 0), (-1, -1), 12),
                           ("TOPPADDING", (0, 0), (0, 0), 12), ("BOTTOMPADDING", (0, -1), (-1, -1), 12)]))
    return [t, Spacer(1, 12)]


def grid(rows, widths, header, head_col="#1F2A44", font=10.5):
    st_c = S("gc", fontSize=font, leading=font + 3.5)
    st_h = S("gh", fontName="Body-B", fontSize=font, leading=font + 3.5, textColor=colors.white)
    data = [[Paragraph(h, st_h) for h in header]]
    data += [[Paragraph(md(c), st_c) for c in r] for r in rows]
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(head_col)),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F4F6F9")]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#C8CCD4")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return t


# ---------------------------------------------------------------- story
def build(out_path):
    doc = BaseDocTemplate(out_path, pagesize=A4, leftMargin=MARGIN, rightMargin=MARGIN,
                          topMargin=19 * mm, bottomMargin=16 * mm,
                          title="Current Affairs Explained - November 2026 Week 1",
                          author="RBI Grade A prep")
    frame = Frame(MARGIN, 16 * mm, CONTENT_W, PAGE_H - 35 * mm, id="f", leftPadding=0, rightPadding=0,
                  topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate("cover", [frame], onPage=on_cover),
                          PageTemplate("main", [frame], onPage=on_page)])
    story = [NextPageTemplate("main"), PageBreak()]

    # How to read
    story.append(Paragraph("How to read this PDF", h1))
    for p in C.HOW_TO_READ:
        story.append(P(p))
    story.append(grid([[f"**{a}**", b] for a, b in C.CARD_PARTS], [45 * mm, CONTENT_W - 45 * mm],
                      ["Part of each card", "What it gives you"]))
    story.append(Spacer(1, 8))
    story.append(P("Tags: **MUST READ** (yellow label) = high chance of being asked - learn fully. "
                   "**GOOD TO KNOW** (white label) = read once, revise the highlights."))
    story.append(Spacer(1, 6))
    story.append(Paragraph("What is inside", h2))
    toc = [[f"Section {s['key']}", s["name"], str(len(s["items"]))] for s in C.SECTIONS]
    toc += [["—", "All the 'firsts' in one place", "table"], ["—", "Important days of the week", "table"], ["—", "Numbers sheet (one-page revision)", "table"],
            ["—", "Removed news - one line each", "list"]]
    story.append(grid(toc, [28 * mm, CONTENT_W - 58 * mm, 30 * mm], ["Part", "Topic", "Cards"]))
    story.append(quote_block("Education is the most powerful weapon which you can use to change the world.",
                             "Nelson Mandela"))

    # Primer
    story.append(PageBreak())
    story.append(Paragraph("Before we start: who's who in India's money world", h1))
    story.append(P(C.PRIMER_INTRO))
    story.append(grid([[f"**{a}**", f"{b}<br/>{c}", d, e] for a, b, c, d, e in C.PRIMER],
                      [17 * mm, 80 * mm, 45 * mm, CONTENT_W - 142 * mm],
                      ["Short", "Full name & job (simple)", "Set up", "HQ"], font=10))
    story.append(Spacer(1, 8))
    story.append(P("Tip: if a news item mentions one of these bodies and you forget what it does, come back to this page."))

    # Sections
    n = 0
    for i, sec in enumerate(C.SECTIONS):
        story.append(PageBreak() if i < 3 else CondPageBreak(120 * mm))
        story.extend(section_header(sec))
        story.append(quote_block(*sec["quote"]))
        col = SEC_COL[sec["key"]]
        for item in sec["items"]:
            n += 1
            story.extend(card(item, col, n))

    # Firsts
    story.append(PageBreak())
    story.append(Paragraph("All the 'firsts' in one place", h1))
    story.append(P(C.FIRSTS_INTRO))
    k = 0
    for heading, rows in C.FIRSTS:
        story.append(Paragraph(heading, h2))
        data = []
        for area, txt in rows:
            k += 1
            data.append([str(k), area, txt])
        story.append(grid(data, [10 * mm, 26 * mm, CONTENT_W - 36 * mm], ["#", "Area", "The first"], font=10.5))
    story.append(Paragraph("When were these days first observed?", h2))
    story.append(grid([[a, b, f"[[{c}]]"] for a, b, c in C.FIRST_OBSERVED],
                      [100 * mm, 40 * mm, CONTENT_W - 140 * mm], ["Day", "Date", "First observed"], font=10.5))

    # Important days
    story.append(PageBreak())
    story.append(Paragraph("Important days of the week", h1))
    story.append(P("Only the days that exams ask. Learn the date, who observes it, and the theme or edition."))
    story.append(grid([list(r) for r in C.IMPORTANT_DAYS], [18 * mm, 70 * mm, CONTENT_W - 88 * mm],
                      ["Date", "Day", "Remember"]))
    story.append(quote_block("Small daily improvements over time lead to stunning results.", "Robin Sharma"))

    # Numbers sheet
    story.append(PageBreak())
    story.append(Paragraph("Numbers sheet - one-page revision", h1))
    story.append(P("Cover the left column with your hand and try to recall what each number is about."))
    story.append(grid([[f"[[{a}]]", b] for a, b in C.NUMBERS], [45 * mm, CONTENT_W - 45 * mm],
                      ["Number", "What it is"], font=10.5))

    # Dropped
    story.append(PageBreak())
    story.append(Paragraph("Removed news - one line each", h1))
    story.append(P(C.DROPPED_INTRO))
    drop_st = S("drop", fontSize=10.5, leading=14, leftIndent=12, bulletIndent=2, spaceAfter=1.5)
    for cat, lines in C.DROPPED:
        story.append(KeepTogether([Paragraph(cat, S("dc", fontName="Body-B", fontSize=12, leading=15,
                                                     textColor=NAVY, spaceBefore=7, spaceAfter=3)),
                                   Paragraph(md(lines[0]), drop_st, bulletText="•")]))
        story.extend(Paragraph(md(l), drop_st, bulletText="•") for l in lines[1:])
    story.append(quote_block(*C.CLOSING_QUOTE))
    story.append(P("All the best for your exam. One week done - on to the next!",
                   S("end", fontName="Body-B", fontSize=13, alignment=TA_CENTER, textColor=NAVY)))

    doc.build(story)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).parent / "CA_November_2026_Week1_Explained.pdf")
    build(out)
    print("written", out)
