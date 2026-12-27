#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SVG schematics of a two-pulley open belt drive for the pulleys module.

Two approved variants, selected by `kind`:

- 'drive'  - calculation of driven RPM and belt length: small driver
  pulley (d1, n1), large driven pulley (d2, n2), centre distance c.
- 'find'   - finding the driven diameter: large driver pulley (d1, n1),
  unknown driven pulley drawn dashed with "d2 = ?", target RPM n2.

Geometry is exact: for unequal radii the common external tangent normals
are computed from the centre-line angle gamma and half-wrap correction
beta = acos((r1 - r2) / c_distance).  Labels use tspan subscripts so the
symbols match the form fields (d1, n1, d2, n2, c).
"""
import math

INK   = "#16233a"
BLUE  = "#1d4ed8"
NAVY  = "#16336e"
FILL  = "#dce6f2"
MUTED = "#64748b"

W, H = 1000, 660


def _fmt(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def _teeth(c, r, count, height=10, halfw=7):
    out = []
    base_half_ang = math.atan2(halfw, r)
    for k in range(count):
        a = 2 * math.pi * k / count - math.pi / 2
        b1 = a - base_half_ang
        b2 = a + base_half_ang
        p1 = (c[0] + (r - 3) * math.cos(b1), c[1] + (r - 3) * math.sin(b1))
        p2 = (c[0] + (r - 3) * math.cos(b2), c[1] + (r - 3) * math.sin(b2))
        ap = (c[0] + (r + height) * math.cos(a), c[1] + (r + height) * math.sin(a))
        out.append(
            f'<polygon points="{_fmt(p1[0])},{_fmt(p1[1])} {_fmt(ap[0])},{_fmt(ap[1])} '
            f'{_fmt(p2[0])},{_fmt(p2[1])}" fill="{NAVY}"/>'
        )
    return "\n    ".join(out)


def _rot_arrow(c, r_arc, a1, a2, colour=BLUE, width=4):
    x1 = c[0] + r_arc * math.cos(a1)
    y1 = c[1] + r_arc * math.sin(a1)
    x2 = c[0] + r_arc * math.cos(a2)
    y2 = c[1] + r_arc * math.sin(a2)
    sweep = 1 if a2 > a1 else 0
    large = 1 if abs(a2 - a1) > math.pi else 0
    tx = c[0] + (r_arc + 9) * math.cos(a2)
    ty = c[1] + (r_arc + 9) * math.sin(a2)
    return (
        f'<path d="M {_fmt(x1)},{_fmt(y1)} A {_fmt(r_arc)},{_fmt(r_arc)} 0 {large} {sweep} '
        f'{_fmt(x2)},{_fmt(y2)}" fill="none" stroke="{colour}" stroke-width="{width}"/>'
        f'<circle cx="{_fmt(tx)}" cy="{_fmt(ty)}" r="{width + 1.5}" fill="{colour}"/>'
    )


def _sub_label(x, y, sym, idx, extra="", size=44, sub=30):
    """Label like d<sub>1</sub> , n<sub>1</sub> or d<sub>2</sub> = ?"""
    if extra:
        return (f'<text x="{_fmt(x)}" y="{_fmt(y)}" font-size="{size}" font-weight="700" fill="{INK}">'
                f'{sym}<tspan dy="12" font-size="{sub}">{idx}</tspan>'
                f'<tspan dy="-12"> {extra}</tspan></text>')
    return (f'<text x="{_fmt(x)}" y="{_fmt(y)}" font-size="{size}" font-weight="700" fill="{INK}">'
            f'{sym}<tspan dy="12" font-size="{sub}">{idx}</tspan>'
            f'<tspan dy="-12"> , n</tspan><tspan dy="12" font-size="{sub}">{idx}</tspan></text>')



def _arc_flags(c, p_from, p_to, sweep=1):
    """Return the SVG large-arc flag for an arc around centre c from p_from
    to p_to travelled in the direction given by sweep (1 = clockwise in
    SVG's y-down coordinates).  large=1 when the covered angle exceeds 180."""
    a1 = math.atan2(p_from[1] - c[1], p_from[0] - c[0])
    a2 = math.atan2(p_to[1] - c[1], p_to[0] - c[0])
    if sweep:
        span = (a2 - a1) % (2 * math.pi)
    else:
        span = (a1 - a2) % (2 * math.pi)
    return 1 if span > math.pi else 0


def _build(c1, r1, c2, r2, label1, label2, dashed2=False):
    """Draw the drive with driver (c1, r1) and driven (c2, r2) pulleys."""
    dx, dy = c2[0] - c1[0], c2[1] - c1[1]
    dist = math.hypot(dx, dy)
    gamma = math.atan2(dy, dx)
    beta = math.acos((r1 - r2) / dist)

    n_up = (math.cos(gamma - beta), math.sin(gamma - beta))
    n_lo = (math.cos(gamma + beta), math.sin(gamma + beta))

    def on_circle(c, r, nv):
        return (c[0] + r * nv[0], c[1] + r * nv[1])

    T1u = on_circle(c1, r1, n_up)
    T2u = on_circle(c2, r2, n_up)
    T1l = on_circle(c1, r1, n_lo)
    T2l = on_circle(c2, r2, n_lo)

    mid = ((c1[0] + c2[0]) / 2, (c1[1] + c2[1]) / 2)
    slope = dy / dx

    o = []
    o.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
             f'font-family="DejaVu Sans, Liberation Sans, Arial, sans-serif">')
    o.append(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')

    # centre line and vertical axis with arrowhead
    o.append(f'<line x1="{_fmt(c1[0] - 60)}" y1="{_fmt(c1[1] - (c1[0] - 240) * slope)}" '
             f'x2="{_fmt(c2[0] + 60)}" y2="{_fmt(c1[1] + (c2[0] + 60 - c1[0]) * slope)}" '
             f'stroke="{MUTED}" stroke-width="2.5" stroke-dasharray="12 9"/>')
    o.append(f'<line x1="{_fmt(mid[0])}" y1="588" x2="{_fmt(mid[0])}" y2="128" '
             f'stroke="{MUTED}" stroke-width="2.5" stroke-dasharray="12 9"/>')
    o.append(f'<path d="M {_fmt(mid[0])},118 L {_fmt(mid[0] - 9)},142 L {_fmt(mid[0] + 9)},142 Z" '
             f'fill="{MUTED}"/>')

    # vertical drop lines from centres down to the c dimension line
    for c in (c1, c2):
        o.append(f'<line x1="{_fmt(c[0])}" y1="{_fmt(c[1])}" x2="{_fmt(c[0])}" y2="588" '
                 f'stroke="{MUTED}" stroke-width="1.6" stroke-dasharray="6 6" opacity="0.7"/>')

    # driven pulley may be unknown: dashed outline, no teeth, lighter fill
    o.append(_teeth(c1, r1, round(2 * math.pi * r1 / 26)))
    if not dashed2:
        o.append(_teeth(c2, r2, round(2 * math.pi * r2 / 26)))
    if dashed2:
        o.append(f'<circle cx="{_fmt(c2[0])}" cy="{_fmt(c2[1])}" r="{_fmt(r2)}" fill="#f1f5f9" '
                 f'stroke="{NAVY}" stroke-width="4" stroke-dasharray="14 10"/>')
    else:
        o.append(f'<circle cx="{_fmt(c2[0])}" cy="{_fmt(c2[1])}" r="{_fmt(r2)}" '
                 f'fill="{FILL}" stroke="{NAVY}" stroke-width="5"/>')
    o.append(f'<circle cx="{_fmt(c1[0])}" cy="{_fmt(c1[1])}" r="{_fmt(r1)}" '
             f'fill="{FILL}" stroke="{NAVY}" stroke-width="5"/>')
    o.append(f'<circle cx="{_fmt(c1[0])}" cy="{_fmt(c1[1])}" r="20" fill="#ffffff" '
             f'stroke="{INK}" stroke-width="4"/>')
    if dashed2:
        o.append(f'<circle cx="{_fmt(c2[0])}" cy="{_fmt(c2[1])}" r="30" fill="#ffffff" '
                 f'stroke="{INK}" stroke-width="4" stroke-dasharray="10 8"/>')
    else:
        o.append(f'<circle cx="{_fmt(c2[0])}" cy="{_fmt(c2[1])}" r="30" fill="#ffffff" '
                 f'stroke="{INK}" stroke-width="4"/>')

    # rotation arrows
    o.append(_rot_arrow(c1, 48, math.radians(-160), math.radians(-70)))
    o.append(_rot_arrow(c2, 72, math.radians(-150), math.radians(-60)))

    # belt: upper tangent -> wrap on driven -> lower tangent -> wrap on driver
    belt_common = f'fill="none" stroke="{NAVY}" stroke-width="18" stroke-linejoin="round"'
    # the belt itself is always a solid band - only the unknown pulley is dashed
    la2 = _arc_flags(c2, T2u, T2l, 1)     # wrap around the driven pulley
    la1 = _arc_flags(c1, T1l, T1u, 1)     # wrap around the driver pulley
    o.append(f'<path d="M {_fmt(T1u[0])},{_fmt(T1u[1])} '
             f'L {_fmt(T2u[0])},{_fmt(T2u[1])} '
             f'A {_fmt(r2)},{_fmt(r2)} 0 {la2} 1 {_fmt(T2l[0])},{_fmt(T2l[1])} '
             f'L {_fmt(T1l[0])},{_fmt(T1l[1])} '
             f'A {_fmt(r1)},{_fmt(r1)} 0 {la1} 1 {_fmt(T1u[0])},{_fmt(T1u[1])} Z" '
             f'{belt_common}/>')

    # centre-distance dimension line with arrowheads
    cy = 588
    o.append(f'<line x1="{_fmt(c1[0] + 10)}" y1="{cy}" x2="{_fmt(c2[0] - 10)}" y2="{cy}" '
             f'stroke="{MUTED}" stroke-width="2.5" stroke-dasharray="12 9"/>')
    o.append(f'<path d="M {_fmt(c1[0])},{cy} L {_fmt(c1[0] + 22)},{cy - 8} L {_fmt(c1[0] + 22)},{cy + 8} Z" '
             f'fill="{MUTED}"/>')
    o.append(f'<path d="M {_fmt(c2[0])},{cy} L {_fmt(c2[0] - 22)},{cy - 8} L {_fmt(c2[0] - 22)},{cy + 8} Z" '
             f'fill="{MUTED}"/>')

    # labels
    o.append(label1)
    o.append(label2)
    o.append(f'<text x="{_fmt(mid[0])}" y="648" text-anchor="middle" font-size="44" '
             f'font-weight="700" font-style="italic" fill="{INK}">c</text>')

    o.append('</svg>')
    return "\n".join(o)


def render(kind='drive', lang='cz'):
    """Return the SVG text of the belt-drive schematic for the given tab."""
    if kind == 'compound':
        return _compound(lang)

    if kind == 'drive':
        c1, r1 = (300.0, 420.0), 95.0      # driver pulley (small)
        c2, r2 = (760.0, 350.0), 170.0     # driven pulley (large)
        label1 = _sub_label(150, 245, 'd', '1')
        label2 = _sub_label(770, 115, 'd', '2')
        return _build(c1, r1, c2, r2, label1, label2)

    if kind == 'find':
        c1, r1 = (300.0, 380.0), 170.0     # driver pulley (large, known)
        c2, r2 = (760.0, 420.0), 95.0      # driven pulley (small, sought)
        label1 = _sub_label(140, 130, 'd', '1')
        label2 = _sub_label(795, 648, 'd', '2', extra='= ?')
        return _build(c1, r1, c2, r2, label1, label2, dashed2=True)

    raise ValueError(f"unknown schematic kind: {kind!r}")


# ---------------------------------------------------------------------------
# two-stage compound drive: d1 -> d2 (stage 1), d2 and d3 on one shaft,
# d3 -> d4 (stage 2)
# ---------------------------------------------------------------------------

COMPOUND_LABELS = {
    'cz': {'shaft': 'spole\u010dn\u00e1 h\u0159\u00eddel',
           'formula': 'n\u2082 = n\u2081\u00b7(d\u2081/d\u2082)   '
                      'n\u2084 = n\u2082\u00b7(d\u2083/d\u2084) = '
                      'n\u2081\u00b7(d\u2081/d\u2082)\u00b7(d\u2083/d\u2084)'},
    'en': {'shaft': 'common shaft',
           'formula': 'n\u2082 = n\u2081\u00b7(d\u2081/d\u2082)   '
                      'n\u2084 = n\u2082\u00b7(d\u2083/d\u2084) = '
                      'n\u2081\u00b7(d\u2081/d\u2082)\u00b7(d\u2083/d\u2084)'},
}


def _belt_path(c1, r1, c2, r2):
    """Closed open-belt outline around two pulleys (exact external tangents)."""
    dx, dy = c2[0] - c1[0], c2[1] - c1[1]
    dist = math.hypot(dx, dy)
    gamma = math.atan2(dy, dx)
    beta = math.acos((r1 - r2) / dist)
    n_up = (math.cos(gamma - beta), math.sin(gamma - beta))
    n_lo = (math.cos(gamma + beta), math.sin(gamma + beta))
    T1u = (c1[0] + r1 * n_up[0], c1[1] + r1 * n_up[1])
    T2u = (c2[0] + r2 * n_up[0], c2[1] + r2 * n_up[1])
    T1l = (c1[0] + r1 * n_lo[0], c1[1] + r1 * n_lo[1])
    T2l = (c2[0] + r2 * n_lo[0], c2[1] + r2 * n_lo[1])
    la2 = _arc_flags(c2, T2u, T2l, 1)
    la1 = _arc_flags(c1, T1l, T1u, 1)
    return (f'M {_fmt(T1u[0])},{_fmt(T1u[1])} '
            f'L {_fmt(T2u[0])},{_fmt(T2u[1])} '
            f'A {_fmt(r2)},{_fmt(r2)} 0 {la2} 1 {_fmt(T2l[0])},{_fmt(T2l[1])} '
            f'L {_fmt(T1l[0])},{_fmt(T1l[1])} '
            f'A {_fmt(r1)},{_fmt(r1)} 0 {la1} 1 {_fmt(T1u[0])},{_fmt(T1u[1])} Z')


def _pulley_icon(c, r, hub_r=22):
    """Body, hub and radial spokes so the rotation reads clearly."""
    o = [f'<circle cx="{_fmt(c[0])}" cy="{_fmt(c[1])}" r="{_fmt(r)}" '
         f'fill="{FILL}" stroke="{NAVY}" stroke-width="5"/>']
    n_spokes = max(10, round(2 * math.pi * r / 34))
    for k in range(n_spokes):
        a = 2 * math.pi * k / n_spokes
        x1 = c[0] + (hub_r + 6) * math.cos(a)
        y1 = c[1] + (hub_r + 6) * math.sin(a)
        x2 = c[0] + (r - 8) * math.cos(a)
        y2 = c[1] + (r - 8) * math.sin(a)
        o.append(f'<line x1="{_fmt(x1)}" y1="{_fmt(y1)}" x2="{_fmt(x2)}" y2="{_fmt(y2)}" '
                 f'stroke="{NAVY}" stroke-width="3" opacity="0.45"/>')
    o.append(f'<circle cx="{_fmt(c[0])}" cy="{_fmt(c[1])}" r="{_fmt(hub_r)}" fill="#ffffff" '
             f'stroke="{INK}" stroke-width="4"/>')
    return "\n    ".join(o)


def _compound_label(x, y, idx, anchor='middle'):
    """Bold 'd<sub>idx</sub> , n<sub>idx</sub>' label."""
    sub = 30
    return (f'<text x="{_fmt(x)}" y="{_fmt(y)}" text-anchor="{anchor}" font-size="44" '
            f'font-weight="700" fill="{INK}">d<tspan dy="12" font-size="{sub}">{idx}</tspan>'
            f'<tspan dy="-12"> , n</tspan><tspan dy="12" font-size="{sub}">{idx}</tspan></text>')


def _compound(lang='cz'):
    """Two-stage compound drive: d1 -> d2 on the intermediate shaft, then
    d3 (same shaft) -> d4."""
    lab = COMPOUND_LABELS.get(lang, COMPOUND_LABELS['cz'])
    w, h = 1000, 780

    c1, r1 = (160.0, 430.0), 60.0       # driver pulley d1
    c2, r2 = (470.0, 240.0), 105.0      # driven pulley d2 (stage 1)
    c3, r3 = (470.0, 520.0), 70.0       # driving pulley d3 (stage 2, same shaft)
    c4, r4 = (800.0, 520.0), 110.0      # final driven pulley d4

    o = []
    o.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
             f'font-family="DejaVu Sans, Liberation Sans, Arial, sans-serif">')
    o.append(f'<rect width="{w}" height="{h}" fill="#ffffff"/>')

    # common intermediate shaft - dashed line through d2 and d3
    o.append(f'<line x1="{_fmt(c2[0])}" y1="110" x2="{_fmt(c2[0])}" y2="610" '
             f'stroke="{MUTED}" stroke-width="6" stroke-dasharray="26 14" opacity="0.5"/>')
    o.append(f'<text x="{_fmt(c2[0] + 18)}" y="122" font-size="20" fill="{MUTED}" '
             f'font-style="italic">{lab["shaft"]}</text>')

    # belts
    o.append(f'<path d="{_belt_path(c1, r1, c2, r2)}" fill="none" stroke="{NAVY}" '
             f'stroke-width="16" stroke-linejoin="round"/>')
    o.append(f'<path d="{_belt_path(c3, r3, c4, r4)}" fill="none" stroke="{NAVY}" '
             f'stroke-width="16" stroke-linejoin="round"/>')

    # pulleys
    o.append(_pulley_icon(c1, r1, 18))
    o.append(_pulley_icon(c2, r2, 26))
    o.append(_pulley_icon(c3, r3, 20))
    o.append(_pulley_icon(c4, r4, 30))

    # rotation arrows on the outer pulleys
    o.append(_rot_arrow(c1, 34, math.radians(-160), math.radians(-70)))
    o.append(_rot_arrow(c4, 90, math.radians(-150), math.radians(-60)))

    # labels
    o.append(_compound_label(c1[0], c1[1] + r1 + 62, '1'))
    o.append(_compound_label(c2[0] + r2 + 18, c2[1] + 16, '2', anchor='start'))
    o.append(_compound_label(c3[0], c3[1] + r3 + 66, '3'))
    o.append(_compound_label(c4[0], c4[1] - r4 - 40, '4'))

    # legend / formula strip
    o.append(f'<line x1="40" y1="690" x2="{w - 40}" y2="690" stroke="#cbd5e1" stroke-width="2"/>')
    o.append(f'<text x="40" y="725" font-size="19" fill="{MUTED}" '
             f'font-family="DejaVu Sans Mono, Liberation Mono, monospace">{lab["formula"]}</text>')

    o.append('</svg>')
    return "\n".join(o)


if __name__ == '__main__':
    print(render())
