#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SVG schematic of a sine bar set by two rollers of unequal diameter.

The bar rests on a big roller d1 and a small roller d2, both standing on
the surface plate, whose centres are L apart.  The lower face of the bar
is the common tangent to the two roller circles, so the bar is inclined
by alpha against the plate where

    sin(alpha / 2) = |d1 - d2| / (2 L)

Both calculator methods solve exactly this relation:
  link method    d2 = 2 L sin(alpha/2) + d1
  contact method the rollers touch, L = (d1 + d2)/2, so
                 d2 = d1 (1 - sin(alpha/2)) / (1 + sin(alpha/2))

Geometry is drawn to scale from the actual values (angle, d1, d2, L).
"""
import math

from svg_number import fmt

W, H = 900, 700
# geometry lives here; the band left of/above it is reserved for the
# angle callout so it never collides with the drawing
AREA = (250.0, 120.0, 830.0, 470.0)      # drawing area inside the canvas (px)

C_INK = "#16233a"
C_NAVY = "#16336e"
C_BLUE = "#1d4ed8"
C_FILL = "#dce6f2"
C_MUTED = "#64748b"
C_LINE = "#cbd5e1"

LABELS = {
    'cz': {
        'line1a': '\u03b1 \u2013 \u00fahel naklon\u011bn\u00ed (\u00b0)   \u00b7   '
                  'd\u2081 \u2013 pr\u016fm\u011br v\u00e1le\u010dku 1 (mm)   \u00b7   '
                  'd\u2082 \u2013 pr\u016fm\u011br v\u00e1le\u010dku 2 (mm)',
        'line1b': 'L \u2013 vzd\u00e1lenost st\u0159ed\u016f v\u00e1le\u010dk\u016f (mm)   \u00b7   '
                  'sin(\u03b1/2) = |d\u2081 \u2212 d\u2082| / (2L)',
        'link': {
            'line1b': 'L \u2013 vzd\u00e1lenost st\u0159ed\u016f v\u00e1le\u010dk\u016f, '
                      'd\u00e1na d\u00e9lkou spojky (mm)   \u00b7   '
                      'sin(\u03b1/2) = |d\u2081 \u2212 d\u2082| / (2L)',
            'badge': 'metoda spojek',
            'part': 'spojka',
        },
        'contact': {
            'line1b': 'v\u00e1le\u010dky se navz\u00e1jem dot\u00fdkaj\u00ed: '
                      'L = (d\u2081 + d\u2082) / 2   \u00b7   '
                      'sin(\u03b1/2) = |d\u2081 \u2212 d\u2082| / (2L)',
            'badge': 'metoda dot\u00fdkaj\u00edc\u00edch se v\u00e1le\u010dk\u016f',
            'part': 'dotyk v\u00e1le\u010dk\u016f',
        },
    },
    'en': {
        'line1a': '\u03b1 \u2013 tilt angle (\u00b0)   \u00b7   '
                  'd\u2081 \u2013 roller 1 diameter (mm)   \u00b7   '
                  'd\u2082 \u2013 roller 2 diameter (mm)',
        'line1b': 'L \u2013 roller centre distance (mm)   \u00b7   '
                  'sin(\u03b1/2) = |d\u2081 \u2212 d\u2082| / (2L)',
        'link': {
            'line1b': 'L \u2013 roller centre distance, set by the link length (mm)   \u00b7   '
                      'sin(\u03b1/2) = |d\u2081 \u2212 d\u2082| / (2L)',
            'badge': 'link method',
            'part': 'link',
        },
        'contact': {
            'line1b': 'the rollers touch each other: L = (d\u2081 + d\u2082) / 2   \u00b7   '
                      'sin(\u03b1/2) = |d\u2081 \u2212 d\u2082| / (2L)',
            'badge': 'contact method',
            'part': 'roller contact',
        },
    },
}


def _arrow(x, y, ux, uy, size, colour):
    """Filled arrowhead, tip at (x, y), pointing along (ux, uy)."""
    n = math.hypot(ux, uy) or 1.0
    ux, uy = ux / n, uy / n
    px, py = -uy, ux
    bx, by = x - size * ux, y - size * uy
    w = size * 0.34
    return (f'<path d="M {x:.1f},{y:.1f} L {bx + w * px:.1f},{by + w * py:.1f} '
            f'L {bx - w * px:.1f},{by - w * py:.1f} Z" fill="{colour}"/>')


def render(angle, d1, d2, length, lang="cz", digits=4, method=None):
    """Return the SVG text of the sine-bar schematic.

    angle  - bar inclination in degrees (positive = bar drops to the right)
    d1, d2 - roller diameters
    length - distance between the roller centres
    method - 'link' or 'contact'; selects the visual variant (None keeps
             both drawings neutral)
    """
    if angle <= 0 or angle >= 90:
        raise ValueError("angle must be between 0 and 90 degrees")
    if d1 <= 0 or d2 <= 0 or length <= 0:
        raise ValueError("diameters and centre distance must be positive")

    lab = dict(LABELS.get(lang, LABELS['cz']))
    if method in lab:
        lab.update(lab[method])
    r1, r2 = d1 / 2.0, d2 / 2.0
    delta = r1 - r2
    if length + 1e-9 < (r1 + r2):
        raise ValueError(
            "centre distance too small: rollers would overlap "
            "(need at least {:.2f})".format((d1 + d2) / 2))

    # geometry follows the actual diameters and centre distance (always
    # geometrically valid); for values from the calculator the resulting
    # angle equals the entered one
    dx = math.sqrt(length ** 2 - delta ** 2)
    a = 2.0 * math.asin(delta / length)         # signed bar inclination
    ca, sa = math.cos(a), math.sin(a)
    angle_draw = abs(math.degrees(a))           # angle actually drawn

    c1 = (0.0, r1)                              # big roller centre
    c2 = (dx, r2)                               # small roller centre
    t1 = (c1[0] + r1 * sa, c1[1] + r1 * ca)     # tangent point, roller 1
    t2 = (c2[0] + r2 * sa, c2[1] + r2 * ca)     # tangent point, roller 2

    tb = 0.30 * min(r1, r2)                     # bar thickness
    left_ext = 0.28 * r1
    right_ext = 0.80 * r2
    if sa > 1e-9:
        right_ext = min(right_ext, 0.6 * t2[1] / sa)
    p_l = (t1[0] - left_ext * ca, t1[1] + left_ext * sa)
    p_r = (t2[0] + right_ext * ca, t2[1] - right_ext * sa)

    # world bounding box (y up, plate at y = 0)
    xmin = min(-r1, p_l[0])
    xmax = max(dx + r2, p_r[0], t2[0] + 1.15 * r2)
    ymin = 0.0
    ymax = max(2 * r1, 2 * r2, p_l[1] + tb * ca, p_r[1] + tb * ca,
               t1[1] + tb * ca)

    aw = AREA[2] - AREA[0]
    ah = AREA[3] - AREA[1]
    scale = min(aw / (xmax - xmin), ah / (ymax - ymin))
    ox = AREA[0] + (aw - scale * (xmax - xmin)) / 2.0
    oy = AREA[3] - 46.0

    def P(p):
        """World (x, y-up) -> screen (x, y-down)."""
        return (ox + scale * (p[0] - xmin), oy - scale * (p[1] - ymin))

    S1, S2 = P(c1), P(c2)
    SPL, SPR = P(p_l), P(p_r)

    o = []
    o.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
             f'font-family="DejaVu Sans, Liberation Sans, Arial, sans-serif">')
    o.append(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')

    # surface plate with hatching
    plate_x0 = AREA[0] + 10.0
    plate_x1 = AREA[2] - 10.0
    o.append(f'<line x1="{plate_x0:.1f}" y1="{oy:.1f}" x2="{plate_x1:.1f}" '
             f'y2="{oy:.1f}" stroke="{C_NAVY}" stroke-width="4"/>')
    hatch = []
    x = plate_x0 + 14.0
    while x < plate_x1 - 6.0:
        hatch.append(f'<line x1="{x:.1f}" y1="{oy + 2:.1f}" '
                     f'x2="{x - 14:.1f}" y2="{oy + 16:.1f}" '
                     f'stroke="{C_MUTED}" stroke-width="2" opacity="0.7"/>')
        x += 26.0
    o.extend(hatch)

    # rollers
    for sc, rad in ((S1, r1 * scale), (S2, r2 * scale)):
        o.append(f'<circle cx="{sc[0]:.1f}" cy="{sc[1]:.1f}" r="{rad:.1f}" '
                 f'fill="{C_FILL}" stroke="{C_NAVY}" stroke-width="4"/>')
    o.append(f'<circle cx="{S2[0]:.1f}" cy="{S2[1]:.1f}" r="{r2 * scale:.1f}" '
             f'fill="{C_FILL}" stroke="{C_NAVY}" stroke-width="4"/>')

    # bar loaded on the two rollers: lower face is the common tangent
    tb_px = tb * scale
    ux, uy = sa, -ca                     # upward normal in screen coords
    bp = [SPL, SPR,
          (SPR[0] + tb_px * ux, SPR[1] + tb_px * uy),
          (SPL[0] + tb_px * ux, SPL[1] + tb_px * uy)]
    poly = " ".join(f"{px:.1f},{py:.1f}" for px, py in bp)
    o.append(f'<polygon points="{poly}" fill="{C_FILL}" stroke="{C_NAVY}" '
             f'stroke-width="4" stroke-linejoin="round"/>')

    # method-specific visuals
    if method == 'contact':
        # point where the two rollers touch: on the centre line at r1 from
        # the big roller only when r1 == r2; in general the contact point
        # lies between the centres at fractions r1:(r2) of the distance
        # measured along the centre line (both circles pass through it)
        cps = (S1[0] + (S2[0] - S1[0]) * r1 / (r1 + r2),
               S1[1] + (S2[1] - S1[1]) * r1 / (r1 + r2))
        o.append(f'<circle cx="{cps[0]:.1f}" cy="{cps[1]:.1f}" r="7" '
                 f'fill="{C_INK}"/>')
        o.append(f'<circle cx="{cps[0]:.1f}" cy="{cps[1]:.1f}" r="15" '
                 f'fill="none" stroke="{C_BLUE}" stroke-width="3"/>')
        # leader below the rollers, label to the right of the small roller
        o.append(f'<line x1="{cps[0] + 10:.1f}" y1="{cps[1] + 13:.1f}" '
                 f'x2="{cps[0] + 70:.1f}" y2="{cps[1] + 88:.1f}" '
                 f'stroke="{C_MUTED}" stroke-width="1.6"/>')
        o.append(f'<text x="{cps[0] + 76:.1f}" y="{cps[1] + 95:.1f}" '
                 f'font-size="19" font-style="italic" fill="{C_INK}">{lab["part"]}</text>')

    # centre-to-centre line with the L dimension
    o.append(f'<line x1="{S1[0]:.1f}" y1="{S1[1]:.1f}" x2="{S2[0]:.1f}" '
             f'y2="{S2[1]:.1f}" stroke="{C_MUTED}" stroke-width="2" '
             f'stroke-dasharray="10 7"/>')
    for sc, other in ((S1, S2), (S2, S1)):
        ddx, ddy = other[0] - sc[0], other[1] - sc[1]
        o.append(_arrow(sc[0], sc[1], ddx, ddy, 12.0, C_MUTED))
    # L label sits above the centre-to-centre line, clear of the line,
    # the strap and the touch marker
    ddx, ddy = S2[0] - S1[0], S2[1] - S1[1]
    dist_px = math.hypot(ddx, ddy) or 1.0
    nux, nuy = -ddy / dist_px, ddx / dist_px
    if nuy > 0:                        # want the upward normal (screen y down)
        nux, nuy = -nux, -nuy
    mid = ((S1[0] + S2[0]) / 2 + nux * 30.0,
           (S1[1] + S2[1]) / 2 + nuy * 30.0)
    o.append(f'<ellipse cx="{mid[0]:.1f}" cy="{mid[1]:.1f}" rx="24" ry="14" '
             f'fill="#ffffff" opacity="0.92"/>')
    o.append(f'<text x="{mid[0]:.1f}" y="{mid[1] + 7:.1f}" text-anchor="middle" '
             f'font-size="20" font-weight="700" fill="{C_INK}">L</text>')

    # angle alpha: at the bar's top-left corner, between the horizontal ray
    # to the left and the underside of the bar rising to the left
    tl = (SPL[0] + tb_px * ux, SPL[1] + tb_px * uy)
    arc_r = 130.0
    o.append(f'<line x1="{tl[0]:.1f}" y1="{tl[1]:.1f}" '
             f'x2="{tl[0] - arc_r - 30:.1f}" y2="{tl[1]:.1f}" '
             f'stroke="{C_MUTED}" stroke-width="2" stroke-dasharray="8 6"/>')

    # angle alpha: at the bar's top-left corner, in the free wedge between
    # the horizontal ray to the right and the descending top face of the bar
    o.append(f'<line x1="{tl[0]:.1f}" y1="{tl[1]:.1f}" '
             f'x2="{tl[0] + arc_r + 30:.1f}" y2="{tl[1]:.1f}" '
             f'stroke="{C_MUTED}" stroke-width="2" stroke-dasharray="8 6"/>')

    n_pts = 16
    pts = []
    for i in range(n_pts + 1):
        th = a * i / n_pts
        pts.append((tl[0] + arc_r * math.cos(th), tl[1] + arc_r * math.sin(th)))
    path = " L ".join(f"{px:.1f},{py:.1f}" for px, py in pts)
    o.append(f'<path d="M {path}" fill="none" stroke="{C_BLUE}" stroke-width="3"/>')
    if a >= math.radians(8.0):
        o.append(_arrow(pts[0][0], pts[0][1], -math.sin(0.0), math.cos(0.0), 11.0, C_BLUE))
        o.append(_arrow(pts[-1][0], pts[-1][1], math.sin(a), -math.cos(a), 11.0, C_BLUE))

    lx = tl[0] + 16.0
    ly = tl[1] - 14.0
    o.append(f'<text x="{lx:.1f}" y="{ly:.1f}" '
             f'font-size="24" font-weight="700" fill="{C_BLUE}">'
             f'\u03b1 = {fmt(angle_draw, digits, lang)}\u00b0</text>')

    # roller labels with leader lines, placed outside the pair
    label1_x = S1[0] - 26.0
    o.append(f'<line x1="{label1_x + 6:.1f}" y1="{S1[1] - 6:.1f}" '
             f'x2="{S1[0] - r1 * scale * 0.72:.1f}" y2="{S1[1] - r1 * scale * 0.72:.1f}" '
             f'stroke="{C_MUTED}" stroke-width="1.6"/>')
    o.append(f'<text x="{label1_x:.1f}" y="{S1[1] - 14:.1f}" text-anchor="end" '
             f'font-size="21" font-weight="700" fill="{C_INK}">'
             f'd\u2081 = {fmt(d1, digits, lang)}</text>')
    label2_x = S2[0]
    o.append(f'<text x="{label2_x:.1f}" y="{oy + 40:.1f}" text-anchor="middle" '
             f'font-size="21" font-weight="700" fill="{C_INK}">'
             f'd\u2082 = {fmt(d2, digits, lang)}</text>')

    # caption strip (two legend lines, formula in mono below)
    o.append(f'<line x1="40" y1="540" x2="{W - 40}" y2="540" '
             f'stroke="{C_LINE}" stroke-width="2"/>')
    o.append(f'<text x="40" y="575" font-size="17" fill="{C_MUTED}">{lab["line1a"]}</text>')
    o.append(f'<text x="40" y="605" font-size="17" fill="{C_MUTED}">{lab["line1b"]}</text>')

    # the link (strap) drawn in the FOREGROUND: it runs through both roller
    # centres, extends past each axis and carries a hub pin at both ends -
    # pinned through the roller axes, hence drawn above everything else
    if method == 'link':
        lw = 12.0
        ddx, ddy = S2[0] - S1[0], S2[1] - S1[1]
        dist_px = math.hypot(ddx, ddy) or 1.0
        ux, uy = ddx / dist_px, ddy / dist_px
        nxs, nys = -uy, ux
        if nys < 0:                       # label below the strap
            nxs, nys = -nxs, -nys
        ext = 16.0                        # overshoot past each centre
        ax = S1[0] - ux * ext
        ay = S1[1] - uy * ext
        bx = S2[0] + ux * ext
        by = S2[1] + uy * ext
        strap = [(ax + nxs * lw / 2, ay + nys * lw / 2),
                 (bx + nxs * lw / 2, by + nys * lw / 2),
                 (bx - nxs * lw / 2, by - nys * lw / 2),
                 (ax - nxs * lw / 2, ay - nys * lw / 2)]
        poly_txt = " ".join(f"{px:.1f},{py:.1f}" for px, py in strap)
        o.append(f'<polygon points="{poly_txt}" fill="#e2e8f0" '
                 f'stroke="{C_INK}" stroke-width="4" stroke-linejoin="round"/>')
        # hub pins on top of the strap ends, exactly at the roller axes
        for sc in (S1, S2):
            o.append(f'<circle cx="{sc[0]:.1f}" cy="{sc[1]:.1f}" r="11" '
                     f'fill="#ffffff" stroke="{C_INK}" stroke-width="4"/>')
            o.append(f'<circle cx="{sc[0]:.1f}" cy="{sc[1]:.1f}" r="3.5" '
                     f'fill="{C_INK}"/>')
        mlx = (S1[0] + S2[0]) / 2 + nxs * (lw / 2 + 24)
        mly = (S1[1] + S2[1]) / 2 + nys * (lw / 2 + 24)
        o.append(f'<text x="{mlx:.1f}" y="{mly:.1f}" text-anchor="middle" '
                 f'font-size="19" font-style="italic" fill="{C_INK}">{lab["part"]}</text>')
    if method:
        o.append(f'<text x="{W - 40}" y="42" text-anchor="end" font-size="21" '
                 f'font-weight="700" fill="{C_NAVY}">{lab["badge"]}</text>')
    o.append(f'<text x="40" y="650" font-size="21" fill="{C_INK}" '
             f'font-family="DejaVu Sans Mono, Liberation Mono, monospace">'
             f'\u03b1 = {fmt(angle_draw, digits, lang)}\u00b0</text>')

    o.append('</svg>')
    return "\n".join(o)


if __name__ == '__main__':
    print(render(15.0, 20.0, 15.38, 17.69))
