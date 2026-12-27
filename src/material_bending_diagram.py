#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SVG schematic of a bent sheet - material bending length calculator.

Shows a sheet of thickness t bent through angle beta around an inside
radius R: the bend arc, the neutral layer (radius R + x, dash-dot), the
thickness dimension at the cut end, the radius arrow from the bend centre
and the angle arc with the sweep angle beta.

Geometry is drawn to scale from the actual values (R, t, beta); the
neutral-layer offset x follows the same rule as the calculation:

    x = 0.4 * t;   R < 2t -> x = 0.3333 * t;   R > 4t -> x = 0.5 * t
    L = beta(rad) * (R + x)
"""
import math

from svg_number import fmt

W, H = 900, 620
REGION = (90.0, 60.0, 810.0, 420.0)     # drawing area for the sheet

C_INK = "#16233a"
C_NAVY = "#16336e"
C_BLUE = "#1d4ed8"
C_FILL = "#dce6f2"
C_MUTED = "#64748b"
C_LINE = "#cbd5e1"

LABELS = {
    'cz': {'t': 't', 'r': 'R', 'beta': '\u03b2', 'neutral': 'neutr\u00e1ln\u00ed osa',
           'line1': 't \u2013 tlou\u0161\u0165ka materi\u00e1lu (mm)   \u00b7   '
                    'R \u2013 polom\u011br ohybu (mm)   \u00b7   \u03b2 \u2013 \u00fahel ohybu (\u00b0)',
           'line2': 'L = \u03b2(rad) \u00b7 (R + x)   \u00b7   x = 0,4\u00b7t   '
                    '(R &lt; 2t \u2192 0,3333\u00b7t,  R &gt; 4t \u2192 0,5\u00b7t)'},
    'en': {'t': 't', 'r': 'R', 'beta': '\u03b2', 'neutral': 'neutral axis',
           'line1': 't \u2013 material thickness (mm)   \u00b7   '
                    'R \u2013 bend radius (mm)   \u00b7   \u03b2 \u2013 bend angle (\u00b0)',
           'line2': 'L = \u03b2(rad) \u00b7 (R + x)   \u00b7   x = 0.4\u00b7t   '
                    '(R &lt; 2t \u2192 0.3333\u00b7t,  R &gt; 4t \u2192 0.5\u00b7t)'},
}


def _x_factor(radius, thickness):
    """Neutral-layer offset x, same rule as the calculation."""
    x = 0.4 * thickness
    if radius < 2.0 * thickness:
        x = 0.3333 * thickness
    if radius > 4.0 * thickness:
        x = 0.5 * thickness
    return x


def _polar(centre, radius, angle_deg):
    a = math.radians(angle_deg)
    return (centre[0] + radius * math.cos(a), centre[1] + radius * math.sin(a))


def _arrow_tip(x, y, dx, dy, size, colour):
    """Small arrowhead at (x, y) pointing along (dx, dy)."""
    n = math.hypot(dx, dy) or 1.0
    ux, uy = dx / n, dy / n
    px, py = -uy, ux
    bx, by = x - ux * size, y - uy * size
    return (f'<path d="M {x:.1f},{y:.1f} L {bx + px * size * 0.42:.1f},{by + py * size * 0.42:.1f} '
            f'L {bx - px * size * 0.42:.1f},{by - py * size * 0.42:.1f} Z" fill="{colour}"/>')


def render(radius, thickness, angle, lang="cz", digits=4):
    """Return the SVG text of the sheet-bend schematic.

    radius    - inside bend radius R (mm)
    thickness - material thickness t (mm)
    angle     - bend angle beta (degrees, 1..180)
    """
    r = float(radius)
    t = float(thickness)
    beta = float(angle)
    lang = lang if lang in LABELS else 'cz'
    lab = LABELS[lang]

    x_off = _x_factor(r, t)
    neutral_r = r + x_off
    outer_r = r + t

    a0 = 270.0                      # arc starts at the top of the bend circle
    a1 = a0 + beta                  # sweeps clockwise on screen (y down)

    CTR = (0.0, 0.0)
    I0 = _polar(CTR, r, a0)
    O0 = _polar(CTR, outer_r, a0)
    I1 = _polar(CTR, r, a1)
    O1 = _polar(CTR, outer_r, a1)

    # straight legs: tangent continuation at both arc ends
    leg1 = (math.sin(math.radians(a0)), -math.cos(math.radians(a0)))
    leg2 = (-math.sin(math.radians(a1)), math.cos(math.radians(a1)))
    L = max(0.9 * r, 2.4 * t)

    P1 = (I0[0] + leg1[0] * L, I0[1] + leg1[1] * L)   # inner end of leg 1
    P2 = (O0[0] + leg1[0] * L, O0[1] + leg1[1] * L)   # outer end of leg 1
    P3 = (O1[0] + leg2[0] * L, O1[1] + leg2[1] * L)   # outer end of leg 2
    P4 = (I1[0] + leg2[0] * L, I1[1] + leg2[1] * L)   # inner end of leg 2

    pts = [P1, P2, O0, O1, P3, P4, I0, I1, CTR]
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)
    x0, y0, x1, y1 = REGION
    bw, bh = max(maxx - minx, 1e-9), max(maxy - miny, 1e-9)
    scale = min((x1 - x0) / bw, (y1 - y0) / bh)
    mcx, mcy = (minx + maxx) / 2.0, (miny + maxy) / 2.0
    scx, scy = (x0 + x1) / 2.0, (y0 + y1) / 2.0

    def T(p):
        """model mm -> svg px"""
        return (scx + (p[0] - mcx) * scale, scy + (p[1] - mcy) * scale)

    Q1, Q2, QO0, QO1, Q3, Q4 = T(P1), T(P2), T(O0), T(O1), T(P3), T(P4)
    QI0, QI1, QO = T(I0), T(I1), T(CTR)
    sr, sor, snr = r * scale, outer_r * scale, neutral_r * scale

    o = []
    o.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
             f'font-family="DejaVu Sans, Liberation Sans, Arial, sans-serif">')
    o.append(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')

    # sheet outline: leg 1 end -> outer edge -> outer arc -> leg 2 -> inner arc
    d = (f'M {Q1[0]:.1f},{Q1[1]:.1f} '
         f'L {Q2[0]:.1f},{Q2[1]:.1f} '
         f'L {QO0[0]:.1f},{QO0[1]:.1f} '
         f'A {sor:.1f},{sor:.1f} 0 0 1 {QO1[0]:.1f},{QO1[1]:.1f} '
         f'L {Q3[0]:.1f},{Q3[1]:.1f} '
         f'L {Q4[0]:.1f},{Q4[1]:.1f} '
         f'L {QI1[0]:.1f},{QI1[1]:.1f} '
         f'A {sr:.1f},{sr:.1f} 0 0 0 {QI0[0]:.1f},{QI0[1]:.1f} Z')
    o.append(f'<path d="{d}" fill="{C_FILL}" stroke="{C_NAVY}" stroke-width="3.2" '
             f'stroke-linejoin="round"/>')

    # neutral layer (dash-dot arc) at radius R + x
    n0 = _polar(CTR, neutral_r, a0)
    n1 = _polar(CTR, neutral_r, a1)
    QN0, QN1 = T(n0), T(n1)
    if beta >= 1.0:
        o.append(f'<path d="M {QN0[0]:.1f},{QN0[1]:.1f} '
                 f'A {snr:.1f},{snr:.1f} 0 0 1 {QN1[0]:.1f},{QN1[1]:.1f}" '
                 f'fill="none" stroke="{C_BLUE}" stroke-width="2" '
                 f'stroke-dasharray="14 5 3 5"/>')

    # radius arrow: bend centre -> inner surface (start of arc)
    o.append(f'<line x1="{QO[0]:.1f}" y1="{QO[1]:.1f}" x2="{QI0[0]:.1f}" y2="{QI0[1]:.1f}" '
             f'stroke="{C_INK}" stroke-width="1.8"/>')
    o.append(_arrow_tip(QI0[0], QI0[1], QI0[0] - QO[0], QI0[1] - QO[1], 12, C_INK))
    # second radial (dashed) for the angle sweep
    o.append(f'<line x1="{QO[0]:.1f}" y1="{QO[1]:.1f}" x2="{QI1[0]:.1f}" y2="{QI1[1]:.1f}" '
             f'stroke="{C_MUTED}" stroke-width="1.5" stroke-dasharray="7 6"/>')

    rmid_x = (QO[0] + QI0[0]) / 2.0
    rmid_y = (QO[1] + QI0[1]) / 2.0
    r_txt = f'{lab["r"]} = {fmt(r, digits, lang)}'
    o.append(f'<text x="{rmid_x - 14:.1f}" y="{rmid_y + 6:.1f}" text-anchor="end" '
             f'font-size="22" font-weight="700" fill="{C_INK}">{r_txt}</text>')

    # angle arc at the bend centre between the two radials
    ar = min(0.45 * sr, 90.0)
    if ar > 16:
        ax0 = QO[0] + ar * math.cos(math.radians(a0 - 1))
        ay0 = QO[1] + ar * math.sin(math.radians(a0 - 1))
        ax1 = QO[0] + ar * math.cos(math.radians(a1 + 1))
        ay1 = QO[1] + ar * math.sin(math.radians(a1 + 1))
        o.append(f'<path d="M {ax0:.1f},{ay0:.1f} '
                 f'A {ar:.1f},{ar:.1f} 0 0 1 {ax1:.1f},{ay1:.1f}" '
                 f'fill="none" stroke="{C_INK}" stroke-width="1.8"/>')
        amid = math.radians((a0 + a1) / 2.0)
        # arrowheads at both ends of the angle arc (tangential to the arc:
        # clockwise on screen at a0, counter-clockwise at a1)
        t0 = (math.sin(math.radians(a0 - 1)), -math.cos(math.radians(a0 - 1)))
        t1 = (-math.sin(math.radians(a1 + 1)), math.cos(math.radians(a1 + 1)))
        o.append(_arrow_tip(ax0, ay0, t0[0], t0[1], 10, C_INK))
        o.append(_arrow_tip(ax1, ay1, t1[0], t1[1], 10, C_INK))
        lx = QO[0] + (ar + 42) * math.cos(amid)
        ly = QO[1] + (ar + 42) * math.sin(amid)
        b_txt = f'{lab["beta"]} = {fmt(beta, 3, lang)}\u00b0'
        o.append(f'<text x="{lx:.1f}" y="{ly + 7:.1f}" text-anchor="middle" '
                 f'font-size="22" font-weight="700" fill="{C_INK}">{b_txt}</text>')

    # thickness dimension at the cut end of leg 1
    n1x, n1y = leg1
    nn = math.hypot(n1x, n1y) or 1.0
    n1x, n1y = n1x / nn, n1y / nn
    gap = 26.0
    d1 = (Q1[0] + n1x * gap, Q1[1] + n1y * gap)
    d2 = (Q2[0] + n1x * gap, Q2[1] + n1y * gap)
    o.append(f'<line x1="{Q1[0]:.1f}" y1="{Q1[1]:.1f}" x2="{d1[0]:.1f}" y2="{d1[1]:.1f}" '
             f'stroke="{C_MUTED}" stroke-width="1.5"/>')
    o.append(f'<line x1="{Q2[0]:.1f}" y1="{Q2[1]:.1f}" x2="{d2[0]:.1f}" y2="{d2[1]:.1f}" '
             f'stroke="{C_MUTED}" stroke-width="1.5"/>')
    o.append(f'<line x1="{d1[0]:.1f}" y1="{d1[1]:.1f}" x2="{d2[0]:.1f}" y2="{d2[1]:.1f}" '
             f'stroke="{C_INK}" stroke-width="1.6"/>')
    dgap = math.hypot(d2[0] - d1[0], d2[1] - d1[1])
    e1, e2 = d1, d2
    aus = min(11.0, 0.55 * dgap) if dgap > 4.0 else 7.0
    o.append(_arrow_tip(d1[0], d1[1], d1[0] - d2[0], d1[1] - d2[1], aus, C_INK))
    o.append(_arrow_tip(d2[0], d2[1], d2[0] - d1[0], d2[1] - d1[1], aus, C_INK))
    if dgap < 26.0:
        # gap too small for inside arrows: outside points, pointing inward
        ux = (d2[0] - d1[0]) / (dgap or 1.0)
        uy = (d2[1] - d1[1]) / (dgap or 1.0)
        ext = 22.0
        e1 = (d1[0] - ux * ext, d1[1] - uy * ext)
        e2 = (d2[0] + ux * ext, d2[1] + uy * ext)
        o.append(f'<line x1="{e1[0]:.1f}" y1="{e1[1]:.1f}" x2="{d1[0]:.1f}" y2="{d1[1]:.1f}" '
                 f'stroke="{C_INK}" stroke-width="1.4"/>')
        o.append(f'<line x1="{d2[0]:.1f}" y1="{d2[1]:.1f}" x2="{e2[0]:.1f}" y2="{e2[1]:.1f}" '
                 f'stroke="{C_INK}" stroke-width="1.4"/>')
        o.append(_arrow_tip(d1[0], d1[1], ux, uy, 9, C_INK))
        o.append(_arrow_tip(d2[0], d2[1], -ux, -uy, 9, C_INK))
    t_txt = f'{lab["t"]} = {fmt(t, digits, lang)}'
    # label goes above (or below when there is no room) the dimension arrows,
    # centred on them - never on top of the extension lines
    tx = (d1[0] + d2[0]) / 2.0
    top_y = min(d1[1], d2[1], e1[1], e2[1]) if dgap < 26.0 else min(d1[1], d2[1])
    bot_y = max(d1[1], d2[1], e1[1], e2[1]) if dgap < 26.0 else max(d1[1], d2[1])
    if top_y - 14.0 > 30.0:
        ty = top_y - 14.0
    else:
        ty = bot_y + 30.0
    tx = min(max(tx, 60.0), W - 60.0)
    o.append(f'<text x="{tx:.1f}" y="{ty:.1f}" text-anchor="middle" '
             f'font-size="22" font-weight="700" fill="{C_INK}">{t_txt}</text>')

    # neutral-axis label near the arc midpoint
    nmid = _polar(CTR, neutral_r, (a0 + a1) / 2.0)
    QNM = T(nmid)
    o.append(f'<text x="{QNM[0] + 18:.1f}" y="{QNM[1] - 14:.1f}" text-anchor="start" '
             f'font-size="18" fill="{C_BLUE}">{lab["neutral"]}</text>')

    # legend / formulas
    o.append(f'<line x1="40" y1="470" x2="{W - 40}" y2="470" stroke="{C_LINE}" stroke-width="2"/>')
    o.append(f'<text x="40" y="505" font-size="18" fill="{C_MUTED}">{lab["line1"]}</text>')
    o.append(f'<text x="40" y="537" font-size="18" fill="{C_MUTED}" '
             f'font-family="DejaVu Sans Mono, Liberation Mono, monospace">{lab["line2"]}</text>')
    o.append('</svg>')
    return "\n".join(o)


if __name__ == '__main__':
    print(render(76, 3, 90))
