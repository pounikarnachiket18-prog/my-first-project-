"""Small SVG chart helpers used by build.py. Every function returns an SVG string."""

from html import escape

INK = "#1b2333"
MUTED = "#5b6475"
GRID = "#e3e6ec"
FONT = "Inter, 'DejaVu Sans', sans-serif"


def _t(x, y, s, size=11, anchor="start", weight=400, fill=INK, extra=""):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" '
            f'font-weight="{weight}" fill="{fill}" font-family="{FONT}" {extra}>{escape(str(s))}</text>')


def hbar(items, width=680, color="#1f5fa8", label_w=230, bar_h=20, gap=8, maxv=None,
         value_fmt=None, note_col=None, highlight=None, hl_color="#d9480f"):
    """items: list of (label, value, [note]). note_col shows a right-hand note (e.g. YoY)."""
    maxv = maxv or max(v for _, v, *_ in items)
    note_w = 70 if note_col else 0
    plot_w = width - label_w - 70 - note_w
    h = len(items) * (bar_h + gap) + gap + (18 if note_col else 0)
    out = [f'<svg viewBox="0 0 {width} {h}" width="100%" xmlns="http://www.w3.org/2000/svg">']
    y0 = 18 if note_col else 0
    if note_col:
        out.append(_t(width - 4, 12, note_col, 10, "end", 600, MUTED))
    for i, (label, v, *rest) in enumerate(items):
        y = y0 + gap + i * (bar_h + gap)
        c = hl_color if highlight and label in highlight else color
        w = max(2, plot_w * v / maxv)
        out.append(_t(label_w - 8, y + bar_h * 0.7, label, 11, "end",
                      700 if highlight and label in highlight else 400))
        out.append(f'<rect x="{label_w}" y="{y}" width="{w:.1f}" height="{bar_h}" rx="3" fill="{c}"/>')
        txt = value_fmt(v) if value_fmt else f"{v}"
        out.append(_t(label_w + w + 6, y + bar_h * 0.7, txt, 11, "start", 700, c))
        if note_col and rest:
            note = rest[0]
            col = "#c92a2a" if str(note).startswith("-") or str(note).startswith("−") else "#2b8a3e"
            out.append(_t(width - 4, y + bar_h * 0.7, note, 11, "end", 700, col))
    out.append("</svg>")
    return "".join(out)


def vgroup(categories, series, width=680, height=260, maxv=None, value_fmt=lambda v: f"{v}%",
           colors=("#a5c8ec", "#5b9bd5", "#1f4e8c")):
    """series: list of (name, [values per category])."""
    maxv = maxv or max(max(vals) for _, vals in series) * 1.15
    left, bottom, top = 30, 46, 16
    pw, ph = width - left - 10, height - bottom - top
    n, k = len(categories), len(series)
    gw = pw / n
    bw = min(46, gw * 0.8 / k)
    out = [f'<svg viewBox="0 0 {width} {height}" width="100%" xmlns="http://www.w3.org/2000/svg">']
    out.append(f'<line x1="{left}" y1="{top+ph}" x2="{width-10}" y2="{top+ph}" stroke="{GRID}" stroke-width="1.5"/>')
    for ci, cat in enumerate(categories):
        gx = left + ci * gw + (gw - bw * k) / 2
        for si, (_, vals) in enumerate(series):
            v = vals[ci]
            bh = ph * v / maxv
            x = gx + si * bw
            out.append(f'<rect x="{x:.1f}" y="{top+ph-bh:.1f}" width="{bw-3:.1f}" height="{bh:.1f}" rx="2" fill="{colors[si % len(colors)]}"/>')
            out.append(_t(x + (bw - 3) / 2, top + ph - bh - 4, value_fmt(v), 9.5, "middle", 600))
        out.append(_t(left + ci * gw + gw / 2, top + ph + 16, cat, 11, "middle", 700))
    lx = left
    for si, (name, _) in enumerate(series):
        out.append(f'<rect x="{lx}" y="{height-16}" width="12" height="12" rx="2" fill="{colors[si % len(colors)]}"/>')
        out.append(_t(lx + 16, height - 6, name, 10.5))
        lx += 22 + len(name) * 6.5 + 14
    out.append("</svg>")
    return "".join(out)


def donut(segments, size=220, hole=0.58, center_top="", center_bottom="", legend=True, width=None):
    """segments: list of (label, value, color)."""
    import math
    total = sum(v for _, v, _ in segments)
    r = size / 2 - 4
    cx = cy = size / 2
    width = width or (size + (260 if legend else 0))
    h = max(size, 24 * len(segments) + 10)
    out = [f'<svg viewBox="0 0 {width} {h}" width="100%" xmlns="http://www.w3.org/2000/svg">']
    a0 = -math.pi / 2
    for label, v, col in segments:
        a1 = a0 + 2 * math.pi * v / total
        large = 1 if a1 - a0 > math.pi else 0
        x0, y0 = cx + r * math.cos(a0), cy + r * math.sin(a0)
        x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
        ri = r * hole
        xi1, yi1 = cx + ri * math.cos(a1), cy + ri * math.sin(a1)
        xi0, yi0 = cx + ri * math.cos(a0), cy + ri * math.sin(a0)
        if v / total > 0.9999:
            out.append(f'<circle cx="{cx}" cy="{cy}" r="{(r+ri)/2}" fill="none" stroke="{col}" stroke-width="{r-ri}"/>')
        else:
            out.append(f'<path d="M{x0:.2f},{y0:.2f} A{r},{r} 0 {large} 1 {x1:.2f},{y1:.2f} L{xi1:.2f},{yi1:.2f} '
                       f'A{ri},{ri} 0 {large} 0 {xi0:.2f},{yi0:.2f} Z" fill="{col}" stroke="#fff" stroke-width="1.5"/>')
        a0 = a1
    if center_top:
        out.append(_t(cx, cy + 2, center_top, 20, "middle", 800))
    if center_bottom:
        out.append(_t(cx, cy + 20, center_bottom, 10, "middle", 500, MUTED))
    if legend:
        for i, (label, v, col) in enumerate(segments):
            y = 14 + i * 24
            out.append(f'<rect x="{size+16}" y="{y-10}" width="13" height="13" rx="3" fill="{col}"/>')
            out.append(_t(size + 36, y + 1, label, 11.5, "start", 600))
    out.append("</svg>")
    return "".join(out)


def line_chart(series, x_labels, width=680, height=280, ymin=0.4, ymax=0.85, yticks=None,
               hlines=(), annotations=(), y_fmt=lambda v: f"{v:.2f}"):
    """series: list of dict(name, points=[(x_index_float, y)], color, dash, width, labels=bool)."""
    left, right, top, bottom = 46, 16, 16, 34
    pw, ph = width - left - right, height - top - bottom
    nx = len(x_labels) - 1

    def X(i):
        return left + pw * i / nx

    def Y(v):
        return top + ph * (1 - (v - ymin) / (ymax - ymin))

    out = [f'<svg viewBox="0 0 {width} {height}" width="100%" xmlns="http://www.w3.org/2000/svg">']
    for t in (yticks or []):
        out.append(f'<line x1="{left}" y1="{Y(t):.1f}" x2="{width-right}" y2="{Y(t):.1f}" stroke="{GRID}"/>')
        out.append(_t(left - 6, Y(t) + 4, y_fmt(t), 10, "end", 400, MUTED))
    for i, lab in enumerate(x_labels):
        if lab:
            out.append(_t(X(i), height - 12, lab, 10.5, "middle", 600, MUTED))
    for v, label, col in hlines:
        out.append(f'<line x1="{left}" y1="{Y(v):.1f}" x2="{width-right}" y2="{Y(v):.1f}" stroke="{col}" stroke-dasharray="6 4" stroke-width="1.5"/>')
        out.append(_t(width - right - 4, Y(v) - 5, label, 10.5, "end", 700, col))
    for s in series:
        pts = " ".join(f"{X(i):.1f},{Y(v):.1f}" for i, v in s["points"])
        dash = f'stroke-dasharray="{s["dash"]}"' if s.get("dash") else ""
        out.append(f'<polyline points="{pts}" fill="none" stroke="{s["color"]}" stroke-width="{s.get("width", 3)}" {dash} stroke-linejoin="round"/>')
        if s.get("labels"):
            for i, v in s["points"]:
                out.append(f'<circle cx="{X(i):.1f}" cy="{Y(v):.1f}" r="4" fill="{s["color"]}"/>')
                out.append(_t(X(i), Y(v) - 9, y_fmt(v), 10.5, "middle", 700, s["color"]))
    for i, v, text, col, *opt in annotations:
        anchor = opt[0] if opt else "start"
        dx = -8 if anchor == "end" else 8
        out.append(f'<circle cx="{X(i):.1f}" cy="{Y(v):.1f}" r="5" fill="#fff" stroke="{col}" stroke-width="2.5"/>')
        out.append(_t(X(i) + dx, Y(v) + (-26 if anchor == "end" else 18), text, 10.5, anchor, 700, col))
    out.append("</svg>")
    return "".join(out)


def stacked_100(rows, colors, width=680, bar_h=26, label_w=120):
    """rows: list of (label, [(seg_label, pct)])."""
    plot = width - label_w - 10
    h = len(rows) * (bar_h + 14) + 6
    out = [f'<svg viewBox="0 0 {width} {h}" width="100%" xmlns="http://www.w3.org/2000/svg">']
    for r, (label, segs) in enumerate(rows):
        y = 6 + r * (bar_h + 14)
        out.append(_t(label_w - 8, y + bar_h * 0.68, label, 11.5, "end", 700))
        x = label_w
        for si, (sl, p) in enumerate(segs):
            w = plot * p / 100
            out.append(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{bar_h}" fill="{colors[si]}"/>')
            if w > 44:
                out.append(_t(x + w / 2, y + bar_h * 0.68, f"{sl} {p}%", 10.5, "middle", 700, "#fff"))
            x += w
    out.append("</svg>")
    return "".join(out)
