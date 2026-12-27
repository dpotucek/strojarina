#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Static SVG schematic of a two-pulley open belt drive.

Draws the approved schematic for the pulleys module: two toothed pulleys
(driver d1, driven d2) connected by an open belt tangent to both pulley
circles, centre distance c, rotation arrows and labels matching the
form fields (d1, n1, d2, n2, c).

Geometry is exact: for unequal radii the common external tangent normals
are computed from the centre-line angle gamma and half-wrap correction
beta = acos((r2 - r1) / c_distance).
"""
import math

INK   = "#16233a"
BLUE  = "#1d4ed8"
NAVY  = "#16336e"
FILL  = "#dce6f2"
MUTED = "#64748b"

W, H = 1000, 660
C1 = (300.0, 420.0); r1 = 95.0      # driver pulley (small)
C2 = (760.0, 350.0); r2 = 170.0     # driven pulley (large)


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
    x1 = c[0] + r_arc * math.cos(a1); y1 = c[1] + r_arc * math.sin(a1)
    x2 = c[0] + r_arc * math.cos(a2); y2 = c[1] + r_arc * math.sin(a2)
    sweep = 1 if a2 > a1 else 0
    large = 1 if abs(a2 - a1) > math.pi else 0
    tx = c[0] + (r_arc + 9) * math.cos(a2); ty = c[1] + (r_arc + 9) * math.sin(a2)
    return (
        f'<path d="M {_fmt(x1)},{_fmt(y1)} A {_fmt(r_arc)},{_fmt(r_arc)} 0 {large} {sweep} '
        f'{_fmt(x2)},{_fmt(y2)}" fill="none" stroke="{colour}" stroke-width="{width}"/>'
        f'<circle cx="{_fmt(tx)}" cy="{_fmt(ty)}" r="{width + 1.5}" fill="{colour}"/>'
    )


def render():
    """Return the SVG text of the belt-drive schematic."""
    dx, dy = C2[0] - C1[0], C2[1] - C1[1]
    dist = math.hypot(dx, dy)
    gamma = math.atan2(dy, dx)
    beta = math.acos((r2 - r1) / dist)

    n_up = (math.cos(gamma - beta), math.sin(gamma - beta))
    n_lo = (math.cos(gamma + beta), math.sin(gamma + beta))

    def on_circle(c, r, nv):
        return (c[0] + r * nv[0], c[1] + r * nv[1])

    T1u = on_circle(C1, r1, n_up); T2u = on_circle(C2, r2, n_up)
    T1l = on_circle(C1, r1, n_lo); T2l = on_circle(C2, r2, n_lo)

    mid = ((C1[0] + C2[0]) / 2, (C1[1] + C2[1]) / 2)
    slope = dy / dx

    o = []
    o.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
             f'font-family="DejaVu Sans, Liberation Sans, Arial, sans-serif">')
    o.append(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')

    # centre line and vertical axis with arrowhead
    o.append(f'<line x1="{_fmt(C1[0] - 60)}" y1="{_fmt(C1[1] - (C1[0] - 240) * slope)}" '
             f'x2="{_fmt(C2[0] + 60)}" y2="{_fmt(C1[1] + (C2[0] + 60 - C1[0]) * slope)}" '
             f'stroke="{MUTED}" stroke-width="2.5" stroke-dasharray="12 9"/>')
    o.append(f'<line x1="{_fmt(mid[0])}" y1="588" x2="{_fmt(mid[0])}" y2="128" '
             f'stroke="{MUTED}" stroke-width="2.5" stroke-dasharray="12 9"/>')
    o.append(f'<path d="M {_fmt(mid[0])},118 L {_fmt(mid[0] - 9)},142 L {_fmt(mid[0] + 9)},142 Z" '
             f'fill="{MUTED}"/>')

    # vertical drop lines from centres down to the c dimension line
    for c in (C1, C2):
        o.append(f'<line x1="{_fmt(c[0])}" y1="{_fmt(c[1])}" x2="{_fmt(c[0])}" y2="588" '
                 f'stroke="{MUTED}" stroke-width="1.6" stroke-dasharray="6 6" opacity="0.7"/>')

    # pulleys: teeth, body, hub
    o.append(_teeth(C1, r1, round(2 * math.pi * r1 / 26)))
    o.append(_teeth(C2, r2, round(2 * math.pi * r2 / 26)))
    o.append(f'<circle cx="{_fmt(C1[0])}" cy="{_fmt(C1[1])}" r="{_fmt(r1)}" '
             f'fill="{FILL}" stroke="{NAVY}" stroke-width="5"/>')
    o.append(f'<circle cx="{_fmt(C2[0])}" cy="{_fmt(C2[1])}" r="{_fmt(r2)}" '
             f'fill="{FILL}" stroke="{NAVY}" stroke-width="5"/>')
    o.append(f'<circle cx="{_fmt(C1[0])}" cy="{_fmt(C1[1])}" r="20" fill="#ffffff" '
             f'stroke="{INK}" stroke-width="4"/>')
    o.append(f'<circle cx="{_fmt(C2[0])}" cy="{_fmt(C2[1])}" r="30" fill="#ffffff" '
             f'stroke="{INK}" stroke-width="4"/>')

    # rotation arrows
    o.append(_rot_arrow(C1, 48, math.radians(-160), math.radians(-70)))
    o.append(_rot_arrow(C2, 72, math.radians(-150), math.radians(-60)))

    # belt: upper tangent -> wrap on driven -> lower tangent -> wrap on driver
    o.append(f'<path d="M {_fmt(T1u[0])},{_fmt(T1u[1])} '
             f'L {_fmt(T2u[0])},{_fmt(T2u[1])} '
             f'A {_fmt(r2)},{_fmt(r2)} 0 0 1 {_fmt(T2l[0])},{_fmt(T2l[1])} '
             f'L {_fmt(T1l[0])},{_fmt(T1l[1])} '
             f'A {_fmt(r1)},{_fmt(r1)} 0 1 1 {_fmt(T1u[0])},{_fmt(T1u[1])} Z" '
             f'fill="none" stroke="{NAVY}" stroke-width="18" stroke-linejoin="round"/>')

    # centre-distance dimension line with arrowheads
    cy = 588
    o.append(f'<line x1="{_fmt(C1[0] + 10)}" y1="{cy}" x2="{_fmt(C2[0] - 10)}" y2="{cy}" '
             f'stroke="{MUTED}" stroke-width="2.5" stroke-dasharray="12 9"/>')
    o.append(f'<path d="M {_fmt(C1[0])},{cy} L {_fmt(C1[0] + 22)},{cy - 8} L {_fmt(C1[0] + 22)},{cy + 8} Z" '
             f'fill="{MUTED}"/>')
    o.append(f'<path d="M {_fmt(C2[0])},{cy} L {_fmt(C2[0] - 22)},{cy - 8} L {_fmt(C2[0] - 22)},{cy + 8} Z" '
             f'fill="{MUTED}"/>')

    # labels (tspan subscripts survive every renderer)
    o.append(f'<text x="150" y="245" font-size="44" font-weight="700" fill="{INK}">'
             f'd<tspan dy="12" font-size="30">1</tspan><tspan dy="-12"> , n</tspan>'
             f'<tspan dy="12" font-size="30">1</tspan></text>')
    o.append(f'<text x="795" y="115" font-size="44" font-weight="700" fill="{INK}">'
             f'd<tspan dy="12" font-size="30">2</tspan><tspan dy="-12"> , n</tspan>'
             f'<tspan dy="12" font-size="30">2</tspan></text>')
    o.append(f'<text x="{_fmt(mid[0])}" y="648" text-anchor="middle" font-size="44" '
             f'font-weight="700" font-style="italic" fill="{INK}">c</text>')

    o.append('</svg>')
    return "\n".join(o)


if __name__ == '__main__':
    print(render())
