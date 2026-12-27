#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SVG schematic: the thread values the finder searches by.

Two thread profiles side by side, each with its search dimension drawn
technical-drawing style (extension lines + arrowed dimension line):

  metric   (M6 x 1)      major diameter d = 6 mm, pitch P = 1 mm
  imperial (1/4-20 UNC)  major diameter d = 1/4 in, 20 TPI:
                         the bracket spans exactly 20 crests = 1 inch

Each profile is drawn schematically (the scales of the two differ); the
pitch geometry inside each one is consistent.
"""
import math

C_INK = "#16233a"
C_NAVY = "#16336e"
C_STEEL_R = "#8fa6c8"
C_MUTED = "#64748b"
C_AXIS = "#94a3b8"
C_ACCENT = "#6d4aff"
C_ACCENT_BG = "#ede9fe"

W, H = 980, 430

TEXT = {
    'cz': {
        'title': "Hledané hodnoty závitu",
        'sub': "průměr – průměr vrcholů vláken  ·  stoupání – vzdálenost sousedních vrcholů",
        'metric_cap': "metrický závit (M6 × 1)",
        'imperial_cap': "palcový závit (1/4-20 UNC)",
        'd_note_m': "d = 6 mm",
        'p': "P",
        'p_note': "stoupání = 1 mm",
        'tpi_note': "20 závitů na 1 palec (TPI)",
        'd_note_i': "d = 1/4 in",
        'span': "1 palec = 25,4 mm",
        'crest': "vrchol",
        'root': "úpatí",
        'band': "Hledání: průměr hledej v mm nebo in, stoupání v mm (vzdálenost dvou vrcholů) "
                "nebo TPI (počet vrcholů na 1 palec).",
    },
    'en': {
        'title': "Thread search values",
        'sub': "diameter – crest diameter of the threads  ·  pitch – crest-to-crest distance",
        'metric_cap': "metric thread (M6 × 1)",
        'imperial_cap': "imperial thread (1/4-20 UNC)",
        'd_note_m': "d = 6 mm",
        'p': "P",
        'p_note': "pitch = 1 mm",
        'tpi_note': "20 threads per inch (TPI)",
        'd_note_i': "d = 1/4 in",
        'span': "1 inch = 25.4 mm",
        'crest': "crest",
        'root': "root",
        'band': "Searching: diameters in mm or in, pitch in mm (crest-to-crest distance) "
                "or TPI (crests per inch).",
    },
}


def _f(v):
    s = f"{v:.1f}"
    return s[:-2] if s.endswith(".0") else s


def _esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _text(x, y, s, size=16, fill=C_INK, weight="normal", anchor="middle"):
    return (f'<text x="{_f(x)}" y="{_f(y)}" text-anchor="{anchor}" '
            f'font-size="{size}" font-weight="{weight}" fill="{fill}">{s}</text>')


def _arrow(x, y, ux, uy, size, colour):
    n = math.hypot(ux, uy) or 1.0
    ux, uy = ux / n, uy / n
    px, py = -uy, ux
    bx, by = x - size * ux, y - size * uy
    w = size * 0.34
    return (f'<path d="M {x:.1f},{y:.1f} L {bx + w * px:.1f},{by + w * py:.1f} '
            f'L {bx - w * px:.1f},{by - w * py:.1f} Z" fill="{colour}"/>')


def _dim_h(x1, x2, y, colour):
    return (f'<line x1="{_f(x1)}" y1="{_f(y)}" x2="{_f(x2)}" y2="{_f(y)}" '
            f'stroke="{colour}" stroke-width="2"/>'
            + _arrow(x1, y, -1, 0, 9, colour)
            + _arrow(x2, y, 1, 0, 9, colour))


def _dim_v(y1, y2, x, colour):
    return (f'<line x1="{_f(x)}" y1="{_f(y1)}" x2="{_f(x)}" y2="{_f(y2)}" '
            f'stroke="{colour}" stroke-width="2"/>'
            + _arrow(x, y1, 0, -1, 9, colour)
            + _arrow(x, y2, 0, 1, 9, colour))


def _profile(x0, y_root, y_crest, tp, threads):
    """Side-view thread silhouette: roots along a line, crests above it."""
    pts = [f"{_f(x0)},{_f(y_root)}"]
    x = x0
    for i in range(threads):
        pts.append(f"{_f(x + tp / 2)},{_f(y_crest)}")
        pts.append(f"{_f(x + tp)},{_f(y_root)}")
        x += tp
    return " ".join(pts), x


def _d_dimension(o, x_attach, y_root, y_crest, x_dim, label, note, lang):
    """Major-diameter dimension: extension lines from crest and root level,
    vertical arrowed dimension at x_dim, label and note to its right."""
    o.append(f'<line x1="{_f(x_attach)}" y1="{_f(y_crest)}" x2="{_f(x_dim + 12)}" '
             f'y2="{_f(y_crest)}" stroke="{C_AXIS}" stroke-width="1.2" '
             f'stroke-dasharray="4 3"/>')
    o.append(f'<line x1="{_f(x_attach)}" y1="{_f(y_root)}" x2="{_f(x_dim + 12)}" '
             f'y2="{_f(y_root)}" stroke="{C_AXIS}" stroke-width="1.2" '
             f'stroke-dasharray="4 3"/>')
    o.append(_dim_v(y_crest, y_root, x_dim, C_ACCENT))
    o.append(_text(x_dim + 10, (y_crest + y_root) / 2 - 4, "d", size=19,
                   weight="700", fill=C_ACCENT, anchor="start"))
    o.append(_text(x_dim + 10, (y_crest + y_root) / 2 + 22, _esc(note), size=13,
                   fill=C_MUTED, anchor="start"))


def render(lang="cz"):
    """Return the SVG of the thread-values schematic (lang 'cz' or 'en')."""
    if lang not in TEXT:
        lang = "cz"
    t = TEXT[lang]

    o = []
    o.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
             f'viewBox="0 0 {W} {H}" role="img" '
             f'font-family="DejaVu Sans, Liberation Sans, Arial, sans-serif">')
    o.append(f'<title>{_esc(t["title"])}</title>')
    o.append(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')

    o.append(_text(490, 40, _esc(t['title']), size=25, weight="700"))
    o.append(_text(490, 65, _esc(t['sub']), size=14, fill=C_MUTED))

    y_root, y_crest = 190.0, 150.0
    y_dim_label = 262.0

    # ---- metric profile (M6 x 1): P = 1 mm drawn 55 px wide ------------------
    m_x0, m_tp, m_teeth = 70.0, 55.0, 7
    pts, m_x1 = _profile(m_x0, y_root, y_crest, m_tp, m_teeth)
    o.append(f'<line x1="{_f(m_x0)}" y1="{_f(y_root)}" x2="{_f(m_x1)}" y2="{_f(y_root)}" '
             f'stroke="{C_STEEL_R}" stroke-width="1.4"/>')
    o.append(f'<polyline points="{pts}" fill="none" stroke="{C_NAVY}" stroke-width="3.5"/>')
    o.append(_text((m_x0 + m_x1) / 2, 96, _esc(t['metric_cap']), size=17, weight="700"))

    # crest / root hints
    o.append(_text(m_x0 + m_tp / 2, y_crest - 8, _esc(t['crest']), size=12, fill=C_MUTED))
    o.append(_text(m_x0 + 4, y_root - 8, _esc(t['root']), size=12, fill=C_MUTED,
                   anchor="start"))

    # d dimension: from the 5th crest, dimension line right of the profile
    d_crest_x = m_x0 + m_tp * 4 + m_tp / 2
    _d_dimension(o, d_crest_x, y_root, y_crest, m_x1 + 26, "d",
                 t['d_note_m'], lang)

    # pitch P: one crest-to-crest span below the profile
    px1, px2 = m_x0 + m_tp, m_x0 + m_tp * 2
    for gx in (px1, px2):
        o.append(f'<line x1="{_f(gx)}" y1="{_f(y_crest)}" x2="{_f(gx)}" '
                 f'y2="{_f(y_dim_label - 14)}" stroke="{C_AXIS}" '
                 f'stroke-width="1.2" stroke-dasharray="4 3"/>')
    o.append(_dim_h(px1, px2, y_dim_label - 18, C_INK))
    o.append(_text((px1 + px2) / 2, y_dim_label + 12, "P", size=18, weight="700"))
    o.append(_text((px1 + px2) / 2, y_dim_label + 32, _esc(t['p_note']),
                   size=14, fill=C_MUTED))

    # ---- imperial profile (1/4-20 UNC): 20 teeth span the bracket -------------
    i_x0, i_tp, i_teeth = 590.0, 14.0, 20
    y_root_i, y_crest_i = y_root, 162.0          # shallower teeth (fine pitch)
    pts, i_x1 = _profile(i_x0, y_root_i, y_crest_i, i_tp, i_teeth)
    o.append(f'<line x1="{_f(i_x0)}" y1="{_f(y_root_i)}" x2="{_f(i_x1)}" '
             f'y2="{_f(y_root_i)}" stroke="{C_STEEL_R}" stroke-width="1.4"/>')
    o.append(f'<polyline points="{pts}" fill="none" stroke="{C_NAVY}" stroke-width="3"/>')
    o.append(_text((i_x0 + i_x1) / 2, 96, _esc(t['imperial_cap']), size=17, weight="700"))

    # d dimension from a mid crest
    d_crest_ix = i_x0 + i_tp * 12 + i_tp / 2
    _d_dimension(o, d_crest_ix, y_root_i, y_crest_i, i_x1 + 26, "d",
                 t['d_note_i'], lang)

    # TPI bracket: exactly 20 crests = 1 inch
    bx1, bx2 = i_x0, i_x1
    for gx in (bx1, bx2):
        o.append(f'<line x1="{_f(gx)}" y1="{_f(y_crest_i)}" x2="{_f(gx)}" '
                 f'y2="{_f(y_dim_label - 14)}" stroke="{C_AXIS}" '
                 f'stroke-width="1.2" stroke-dasharray="4 3"/>')
    o.append(_dim_h(bx1, bx2, y_dim_label - 18, C_INK))
    o.append(_text((bx1 + bx2) / 2, y_dim_label + 12, "20 TPI", size=18, weight="700"))
    o.append(_text((bx1 + bx2) / 2, y_dim_label + 32, _esc(t['tpi_note']),
                   size=14, fill=C_MUTED))
    o.append(_text(bx1, y_dim_label + 52, _esc(t['span']), size=12, fill=C_MUTED,
                   anchor="start"))

    # bottom note band
    o.append(f'<rect x="60" y="356" width="860" height="52" rx="10" '
             f'fill="{C_ACCENT_BG}" stroke="{C_ACCENT}" stroke-width="2"/>')
    o.append(_text(490, 388, _esc(t['band']), size=15, fill=C_INK))

    o.append("</svg>")
    return "\n".join(o)


if __name__ == "__main__":
    print(render("cz"))
