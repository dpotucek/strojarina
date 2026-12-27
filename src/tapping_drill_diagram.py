#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SVG schematic: choosing the drill for an internal thread.

The picture shows the two machining steps on the left (pre-drilling, then
cutting the thread with a nut tap) and the numbers on the right: a cross-
section of the tapped hole with the nominal thread diameter d and the drill
diameter d_vrtaku, the thread pitch P, the drill formula used by
tappingDrills.MetricThread.countTapDrillSingle()

    d_vrtaku = d - 1.083 * P * s / 100        (s = thread strength in %)

and a strength gauge with the recommended 75 % marked.

Geometry is fixed (an illustrative M6 x 1 at 75 % strength); the dashed
inner circle is drawn to scale for that example.
"""
import math

from svg_number import fmt as _fmt

W, H = 980, 560

C_INK = "#16233a"
C_NAVY = "#16336e"
C_STEEL_F = "#dce6f2"
C_STEEL_R = "#8fa6c8"
C_HATCH = "#cbd5e1"
C_MUTED = "#64748b"
C_AXIS = "#94a3b8"
C_ACCENT = "#6d4aff"
C_ACCENT_BG = "#ede9fe"
C_BOX_BG = "#f5f3ff"

TEXT = {
    'cz': {
        'title': "Volba vrtáku pro závity",
        'sub': "d – jmenovitý průměr závitu (mm)  ·  P – stoupání závitu (mm)  ·  "
               "s – síla závitu (%)",
        'stage1a': "1 · předvrtání otvoru",
        'stage2a': "2 · řezání závitu",
        'drill_pre': "vrták ⌀ d",
        'd_sub': "vrtáku",
        'tap_lbl': "matiční závitník",
        'sec_title': "průřez otvorem",
        'pitch_cap': "profil závitu",
        'strength': "síla závitu (%)",
        'box_note': "s = síla závitu (%)   ·   M6 × 1, síla 75 %   →   vrták",
    },
    'en': {
        'title': "Choosing a tapping drill",
        'sub': "d – nominal thread diameter (mm)  ·  P – thread pitch (mm)  ·  "
               "s – thread strength (%)",
        'stage1a': "1 · pre-drilling the hole",
        'stage2a': "2 · cutting the thread",
        'drill_pre': "drill ⌀ d",
        'd_sub': "drill",
        'tap_lbl': "nut tap",
        'sec_title': "hole cross-section",
        'pitch_cap': "thread profile",
        'strength': "thread strength (%)",
        'box_note': "s = thread strength (%)   ·   M6 × 1, 75 % strength   →   drill",
    },
}


def _f(v):
    s = f"{v:.1f}"
    return s[:-2] if s.endswith(".0") else s


def _esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _sub(pre, sub, size, rest=""):
    """Text `pre` followed by `sub` as a lowered subscript, then `rest` back on the baseline."""
    tail = ""
    if rest:
        tail = f'<tspan dy="-4">{_esc(rest)}</tspan>'
    return (f'{_esc(pre)}<tspan font-size="{size * 0.7:.0f}" dy="4">'
            f'{_esc(sub)}</tspan>{tail}')


def _arrow(x, y, ux, uy, size, colour):
    """Filled arrowhead, tip at (x, y), pointing along (ux, uy)."""
    n = math.hypot(ux, uy) or 1.0
    ux, uy = ux / n, uy / n
    px, py = -uy, ux
    bx, by = x - size * ux, y - size * uy
    w = size * 0.34
    return (f'<path d="M {x:.1f},{y:.1f} L {bx + w * px:.1f},{by + w * py:.1f} '
            f'L {bx - w * px:.1f},{by - w * py:.1f} Z" fill="{colour}"/>')


def _text(x, y, s, size=16, fill=C_INK, weight="normal", anchor="middle"):
    return (f'<text x="{_f(x)}" y="{_f(y)}" text-anchor="{anchor}" '
            f'font-size="{size}" font-weight="{weight}" fill="{fill}">{s}</text>')


def _dim_h(x1, x2, y, colour):
    """Horizontal dimension line with outward arrows at both ends."""
    return (f'<line x1="{_f(x1)}" y1="{_f(y)}" x2="{_f(x2)}" y2="{_f(y)}" '
            f'stroke="{colour}" stroke-width="2"/>'
            + _arrow(x1, y, -1, 0, 9, colour)
            + _arrow(x2, y, 1, 0, 9, colour))


def _centreline(x, y0, y1):
    return (f'<line x1="{_f(x)}" y1="{_f(y0)}" x2="{_f(x)}" y2="{_f(y1)}" '
            f'stroke="{C_AXIS}" stroke-width="1.2" stroke-dasharray="14 4 3 4"/>')


def _block(x0, y0, x1, y1):
    """Workpiece in cross-section (diagonal hatching)."""
    return (f'<rect x="{_f(x0)}" y="{_f(y0)}" width="{_f(x1 - x0)}" '
            f'height="{_f(y1 - y0)}" fill="url(#diag-hatch)" '
            f'stroke="{C_NAVY}" stroke-width="2.5"/>')


def _hole_open_top(x0, x1, y0, y1, threaded, pitch_px=12, depth_px=5):
    """Hole reaching the top face; walls plain or with thread teeth."""
    o = [f'<rect x="{_f(x0)}" y="{_f(y0)}" width="{_f(x1 - x0)}" '
         f'height="{_f(y1 - y0)}" fill="#ffffff"/>']
    if threaded:
        for wall_x, inward in ((x0, 1), (x1, -1)):
            pts = []
            y = y0 + 6
            while y + pitch_px <= y1 - 2:
                pts.append(f"{_f(wall_x)},{_f(y)}")
                pts.append(f"{_f(wall_x + inward * depth_px)},{_f(y + pitch_px / 2)}")
                pts.append(f"{_f(wall_x)},{_f(y + pitch_px)}")
                y += pitch_px
            o.append(f'<polyline points="{" ".join(pts)}" fill="none" '
                     f'stroke="{C_NAVY}" stroke-width="1.8"/>')
    o.append(f'<line x1="{_f(x0)}" y1="{_f(y0)}" x2="{_f(x0)}" y2="{_f(y1)}" '
             f'stroke="{C_NAVY}" stroke-width="2.5"/>')
    o.append(f'<line x1="{_f(x1)}" y1="{_f(y0)}" x2="{_f(x1)}" y2="{_f(y1)}" '
             f'stroke="{C_NAVY}" stroke-width="2.5"/>')
    o.append(f'<line x1="{_f(x0)}" y1="{_f(y1)}" x2="{_f(x1)}" y2="{_f(y1)}" '
             f'stroke="{C_NAVY}" stroke-width="2.5"/>')
    return "\n".join(o)


def _flutes(x0, x1, y0, y1, step=28, rise=12):
    o = []
    y = y0 + step // 2
    while y < y1:
        yy1, yy2 = max(y0, y - rise), y
        o.append(f'<line x1="{_f(x0)}" y1="{_f(yy1)}" x2="{_f(x1)}" y2="{_f(yy2)}" '
                 f'stroke="{C_STEEL_R}" stroke-width="4"/>')
        y += step
    return "\n".join(o)


def _ridge_lines(x0, x1, y0, y1, step=9):
    o = []
    y = y0 + step
    while y < y1:
        o.append(f'<line x1="{_f(x0)}" y1="{_f(y)}" x2="{_f(x1)}" y2="{_f(y)}" '
                 f'stroke="{C_STEEL_R}" stroke-width="1.8"/>')
        y += step
    return "\n".join(o)


def _gauge(x0, x1, y, low=50, high=85):
    """Strength gauge with ticks and the recommended 75 % marked."""
    span = x1 - x0
    pos = lambda v: x0 + (v - low) / (high - low) * span      # noqa: E731
    o = [f'<rect x="{_f(pos(65))}" y="{_f(y)}" width="{_f(pos(80) - pos(65))}" '
         f'height="16" fill="{C_ACCENT_BG}"/>',
         f'<rect x="{_f(x0)}" y="{_f(y)}" width="{_f(span)}" height="16" '
         f'fill="none" stroke="{C_AXIS}" stroke-width="1.5"/>']
    for v in range(low, high + 1, 5):
        o.append(f'<line x1="{_f(pos(v))}" y1="{_f(y + 16)}" '
                 f'x2="{_f(pos(v))}" y2="{_f(y + 24)}" stroke="{C_AXIS}" '
                 f'stroke-width="1.5"/>')
        o.append(_text(pos(v), y + 42, str(v), size=13, fill=C_MUTED))
    mx = pos(75)
    o.append(f'<path d="M {_f(mx)},{_f(y - 2)} L {_f(mx - 8)},{_f(y - 14)} '
             f'L {_f(mx + 8)},{_f(y - 14)} Z" fill="{C_ACCENT}"/>')
    o.append(_text(mx, y - 20, "75 %", size=15, fill=C_ACCENT, weight="700"))
    return "\n".join(o)


def render(lang="cz"):
    """Return the SVG of the tapping-drill schematic (lang 'cz' or 'en')."""
    if lang not in TEXT:
        lang = "cz"
    t = TEXT[lang]

    # the example used everywhere in the picture: M6 x 1 at 75 % strength
    ex_drill = 6.0 - 1.083 * 1.0 * 75.0 / 100.0
    f_factor = _fmt(1.083, 4, lang)
    f_ex = _fmt(ex_drill, 3, lang)

    cx, cy, r_out = 505.0, 195.0, 78.0
    r_in = r_out * ex_drill / 6.0

    o = []
    o.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
             f'viewBox="0 0 {W} {H}" role="img" '
             f'font-family="DejaVu Sans, Liberation Sans, Arial, sans-serif">')
    o.append(f'<title>{_esc(t["title"])}</title>')
    o.append(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')
    o.append('<defs><pattern id="diag-hatch" width="10" height="10" '
             'patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
             f'<line x1="0" y1="0" x2="0" y2="10" stroke="{C_HATCH}" '
             'stroke-width="2"/></pattern></defs>')

    # ---- header -----------------------------------------------------------------
    o.append(_text(490, 42, _esc(t['title']), size=26, weight="700"))
    o.append(_text(490, 68, _esc(t['sub']), size=14, fill=C_MUTED))

    # ---- stage 1: drilling --------------------------------------------------------
    o.append(_centreline(184, 20, 275))
    o.append(_block(60, 110, 300, 235))
    o.append(_hole_open_top(170, 198, 110, 222, threaded=False))
    o.append(f'<rect x="174" y="28" width="20" height="184" fill="{C_STEEL_F}" '
             f'stroke="{C_NAVY}" stroke-width="2.5"/>')
    o.append(_flutes(176, 192, 32, 210))
    o.append(f'<polygon points="174,212 194,212 184,232" fill="{C_STEEL_F}" '
             f'stroke="{C_NAVY}" stroke-width="2.5"/>')
    o.append(_text(180, 270, _esc(t['stage1a']), size=17, weight="700"))
    o.append(_text(160, 290, _esc(t['drill_pre']), size=15, fill=C_MUTED))
    o.append(f'<text x="222" y="294" text-anchor="start" font-size="11" '
             f'fill="{C_MUTED}">{_esc(t["d_sub"])}</text>')

    # ---- stage 2: tapping ---------------------------------------------------------
    o.append(_centreline(184, 300, 530))
    o.append(_block(60, 372, 300, 512))
    o.append(_hole_open_top(170, 198, 372, 499, threaded=True))
    o.append(f'<rect x="166" y="306" width="36" height="30" fill="{C_STEEL_F}" '
             f'stroke="{C_NAVY}" stroke-width="2.5"/>')
    o.append(f'<rect x="174" y="336" width="20" height="140" fill="{C_STEEL_F}" '
             f'stroke="{C_NAVY}" stroke-width="2.5"/>')
    o.append(_ridge_lines(175, 193, 338, 474))
    o.append(f'<polygon points="174,476 194,476 184,490" fill="{C_STEEL_F}" '
             f'stroke="{C_NAVY}" stroke-width="2.5"/>')
    o.append(_text(180, 532, _esc(t['stage2a']), size=17, weight="700"))
    o.append(_text(180, 552, _esc(t['tap_lbl']), size=15, fill=C_MUTED))

    # ---- right column: hole cross-section with d and d_vrtaku ----------------------
    o.append(_text(cx, 94, _esc(t['sec_title']), size=15, fill=C_MUTED))
    o.append(_centreline(cx, 100, 300))
    o.append(f'<circle cx="{_f(cx)}" cy="{_f(cy)}" r="{_f(r_out)}" '
             f'fill="#eef2f7" stroke="{C_NAVY}" stroke-width="3"/>')
    o.append(f'<circle cx="{_f(cx)}" cy="{_f(cy)}" r="{_f(r_in)}" fill="none" '
             f'stroke="{C_ACCENT}" stroke-width="2.5" stroke-dasharray="8 6"/>')
    o.append(_dim_h(cx - r_out, cx + r_out, cy, C_NAVY))
    o.append(_text(cx + r_out + 12, cy + 5, "d", size=19, weight="700"))
    # the callout label sits left of the pointer start to avoid the circle
    lx, ly = 700.0, 112.0
    tipx = cx + r_in * math.cos(math.radians(-50))
    tipy = cy + r_in * math.sin(math.radians(-50))
    o.append(f'<line x1="{_f(lx)}" y1="{_f(ly)}" x2="{_f(tipx)}" y2="{_f(tipy)}" '
             f'stroke="{C_ACCENT}" stroke-width="2"/>')
    o.append(_arrow(tipx, tipy, tipx - lx, tipy - ly, 9, C_ACCENT))
    word = t["d_sub"]
    o.append(f'<text x="695" y="96" text-anchor="middle" font-size="17" '
             f'font-weight="700" fill="{C_ACCENT}">{_esc("d")}</text>')
    o.append(f'<text x="703" y="100" text-anchor="start" font-size="12" '
             f'font-weight="700" fill="{C_ACCENT}">{_esc(word)}</text>')

    # ---- pitch profile with P -----------------------------------------------------
    zx, valy, cresty, tp = 660.0, 208.0, 176.0, 26.0
    pts = [f"{_f(zx)},{_f(valy)}"]
    for i in range(11):
        pts.append(f"{_f(zx + i * tp + tp / 2)},{_f(cresty)}")
        pts.append(f"{_f(zx + (i + 1) * tp)},{_f(valy)}")
    o.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{C_NAVY}" '
             f'stroke-width="3"/>')
    o.append(_text(800, 118, _esc(t['pitch_cap']), size=14, fill=C_MUTED))
    c1x, c2x = zx + 1.5 * tp, zx + 2.5 * tp
    for gx in (c1x, c2x):
        o.append(f'<line x1="{_f(gx)}" y1="{_f(cresty)}" x2="{_f(gx)}" y2="240" '
                 f'stroke="{C_AXIS}" stroke-width="1.2" stroke-dasharray="4 3"/>')
    o.append(_dim_h(c1x, c2x, 236, C_INK))
    o.append(_text((c1x + c2x) / 2, 258, "P", size=18, weight="700"))

    # ---- formula box (fixed-position texts: cairosvg mis-lays nested tspans) ----
    o.append(f'<rect x="380" y="300" width="580" height="76" rx="12" '
             f'fill="{C_BOX_BG}" stroke="{C_ACCENT}" stroke-width="2"/>')
    o.append(f'<text x="655" y="332" text-anchor="end" font-size="23" '
             f'font-weight="700" fill="{C_INK}">{_esc("d")}</text>')
    o.append(f'<text x="664" y="337" text-anchor="end" font-size="15" '
             f'font-weight="700" fill="{C_INK}">{_esc(t["d_sub"])}</text>')
    rest = f" = d − {f_factor} · P · s / 100"
    o.append(f'<text x="674" y="332" text-anchor="start" font-size="23" '
             f'font-weight="700" fill="{C_INK}">{_esc(rest)}</text>')
    o.append(_text(670, 364, f"{_esc(t['box_note'])} ⌀ {f_ex} mm",
                   size=15, fill=C_MUTED))

    # ---- strength gauge --------------------------------------------------------------
    o.append(_text(380, 428, _esc(t['strength']), size=15, weight="700",
                   anchor="start"))
    o.append(_gauge(380, 940, 440))

    o.append("</svg>")
    return "\n".join(o)


if __name__ == "__main__":
    print(render("cz"))
