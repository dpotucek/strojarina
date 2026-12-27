#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SVG diagram of a calculated triangle.

Notation: sides A, B, C and angles alpha, beta, gamma; side A is opposite
angle alpha.  Values entered by the user are highlighted, calculated values
are drawn in ink.  The triangle is drawn to scale.
"""
import math

from svg_number import fmt

W, H = 820, 620
REGION = (140.0, 140.0, 680.0, 440.0)      # area the triangle must fit into

C_INK = "#16233a"
C_MUTED = "#64748b"
C_LINE = "#cbd5e1"
C_FILL = "#eef2f7"
C_GIVEN = "#1d4ed8"

GREEK = {'alpha': '\u03b1', 'beta': '\u03b2', 'gamma': '\u03b3'}

LABELS = {
    'cz': {'given': 'zadan\u00e1 hodnota', 'calc': 'vypo\u010dten\u00e1 hodnota'},
    'en': {'given': 'entered value', 'calc': 'calculated value'},
}

# side key -> the two vertices it connects (side A is opposite alpha, etc.)
SIDE_VERTICES = {'A': ('beta', 'gamma'), 'B': ('alpha', 'gamma'), 'C': ('alpha', 'beta')}
# vertex -> its two neighbours
NEIGHBOURS = {'alpha': ('beta', 'gamma'), 'beta': ('alpha', 'gamma'), 'gamma': ('alpha', 'beta')}


def _unit(dx, dy):
    n = math.hypot(dx, dy) or 1.0
    return dx / n, dy / n


def _cross(ax, ay, bx, by):
    return ax * by - ay * bx


DEFAULT_SHAPE = {
    'right': ({'A': 3.0, 'B': 4.0, 'C': 5.0},
              {'alpha': math.degrees(math.atan2(3.0, 4.0)), 'gamma': 90.0}),
    'general': ({'A': 5.0, 'B': 6.0, 'C': 7.0}, {'alpha': 44.4, 'beta': 57.1, 'gamma': 78.5}),
    # isosceles: legs A = B, base C, apex angle gamma, base angles alpha = beta
    'isosceles': ({'A': 5.0, 'B': 5.0, 'C': 6.0},
                  {'alpha': 53.13, 'beta': 53.13, 'gamma': 73.74}),
}


def render(sides=None, angles=None, given=(), lang="cz", kind="right", digits=3):
    """Return the SVG text of the triangle diagram.

    sides:  {'A': float, 'B': float, 'C': float}, or None for a symbol-only sketch
    angles: {'alpha': float, 'beta': float, 'gamma': float} in degrees, or None
    given:  iterable of keys entered by the user ('A', ..., 'alpha', ...)
    """
    given = set(given)

    def f(v):
        return fmt(v, digits, lang)
    blank = sides is None or angles is None
    if blank:
        sides, angles = DEFAULT_SHAPE[kind]
        angles = dict(angles)
        if kind == 'right':
            angles['beta'] = 90.0 - angles['alpha']
        else:
            angles['beta'] = angles['beta']
            angles['gamma'] = 180.0 - angles['alpha'] - angles['beta']

    # mathematical model: alpha at the origin, beta on the x axis, gamma above
    A_rad = math.radians(angles['alpha'])
    model = {
        'alpha': (0.0, 0.0),
        'beta': (sides['C'], 0.0),
        'gamma': (sides['B'] * math.cos(A_rad), sides['B'] * math.sin(A_rad)),
    }
    xs = [p[0] for p in model.values()]
    ys = [p[1] for p in model.values()]
    minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)
    x0, y0, x1, y1 = REGION
    bw, bh = max(maxx - minx, 1e-9), max(maxy - miny, 1e-9)
    scale = min((x1 - x0) / bw, (y1 - y0) / bh)
    mcx, mcy = (minx + maxx) / 2, (miny + maxy) / 2
    scx, scy = (x0 + x1) / 2, (y0 + y1) / 2

    V = {k: (scx + (p[0] - mcx) * scale, scy - (p[1] - mcy) * scale)
         for k, p in model.items()}

    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
         f'font-family="DejaVu Sans, Liberation Sans, Arial, sans-serif">',
         f'<rect width="{W}" height="{H}" fill="#ffffff"/>']

    pts = " ".join(f"{V[k][0]:.1f},{V[k][1]:.1f}" for k in ('alpha', 'beta', 'gamma'))
    o.append(f'<polygon points="{pts}" fill="{C_FILL}" stroke="{C_INK}" stroke-width="3.2" '
             f'stroke-linejoin="round"/>')

    # ---- angles -----------------------------------------------------------
    for vkey, (n1, n2) in NEIGHBOURS.items():
        Px, Py = V[vkey]
        Q1, Q2 = V[n1], V[n2]
        u1 = _unit(Q1[0] - Px, Q1[1] - Py)
        u2 = _unit(Q2[0] - Px, Q2[1] - Py)
        l1 = math.hypot(Q1[0] - Px, Q1[1] - Py)
        l2 = math.hypot(Q2[0] - Px, Q2[1] - Py)
        bx, by = _unit(u1[0] + u2[0], u1[1] + u2[1])          # inward bisector
        ang = angles[vkey]

        if abs(ang - 90.0) < 1e-9:
            m = 22.0
            pts2 = [(Px + u1[0] * m, Py + u1[1] * m),
                    (Px + (u1[0] + u2[0]) * m, Py + (u1[1] + u2[1]) * m),
                    (Px + u2[0] * m, Py + u2[1] * m)]
            o.append('<polyline points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts2) +
                     f'" fill="none" stroke="{C_INK}" stroke-width="2.4"/>')
            r = m
        else:
            r = max(24.0, min(0.30 * min(l1, l2), 56.0))
            sx, sy = Px + u1[0] * r, Py + u1[1] * r
            ex, ey = Px + u2[0] * r, Py + u2[1] * r
            sweep = 1 if _cross(u1[0], u1[1], u2[0], u2[1]) > 0 else 0
            o.append(f'<path d="M {sx:.1f},{sy:.1f} A {r:.1f},{r:.1f} 0 0 {sweep} {ex:.1f},{ey:.1f}" '
                     f'fill="none" stroke="{C_INK}" stroke-width="2.4"/>')

        # label outside the corner, along the outward bisector, clamped to canvas
        ox_, oy_ = -bx, -by
        off = r + 26.0
        lx, ly = Px + ox_ * off, Py + oy_ * off
        anchor = "start" if ox_ > 0.30 else ("end" if ox_ < -0.30 else "middle")
        txt = GREEK[vkey] if blank else f"{GREEK[vkey]} = {f(ang)}\u00b0"
        tw = len(txt) * 13.0 if not blank else 24.0
        if anchor == "start":
            lx = min(lx, W - 24 - tw)
        elif anchor == "end":
            lx = max(lx, 24 + tw)
        lx = max(24 + tw / 2, min(W - 24 - tw / 2, lx))
        ly = max(48.0, min(486.0, ly))
        colour = C_GIVEN if vkey in given else C_INK
        o.append(f'<text x="{lx:.1f}" y="{ly + 7:.1f}" text-anchor="{anchor}" font-size="22" '
                 f'font-weight="700" fill="{colour}">{txt}</text>')

    # ---- sides ------------------------------------------------------------
    for skey, (p, q) in SIDE_VERTICES.items():
        P, Q = V[p], V[q]
        third = ({'alpha', 'beta', 'gamma'} - {p, q}).pop()
        mx, my = (P[0] + Q[0]) / 2, (P[1] + Q[1]) / 2
        nx, ny = _unit(-(Q[1] - P[1]), Q[0] - P[0])
        if (mx - V[third][0]) * nx + (my - V[third][1]) * ny < 0:
            nx, ny = -nx, -ny
        lx, ly = mx + nx * 46, my + ny * 46
        colour = C_GIVEN if skey in given else C_INK
        txt = skey if blank else f"{skey} = {f(sides[skey])}"
        o.append(f'<text x="{lx:.1f}" y="{ly + 8:.1f}" text-anchor="middle" font-size="23" '
                 f'font-weight="700" fill="{colour}">{txt}</text>')

    # ---- legend and formulas ---------------------------------------------
    o.append(f'<line x1="40" y1="500" x2="{W - 40}" y2="500" stroke="{C_LINE}" stroke-width="2"/>')
    if not blank:
        lab = LABELS[lang]
        o.append(f'<circle cx="64" cy="530" r="7" fill="{C_GIVEN}"/>')
        o.append(f'<text x="80" y="537" font-size="19" fill="{C_INK}">{lab["given"]}</text>')
        o.append(f'<circle cx="330" cy="530" r="7" fill="{C_INK}"/>')
        o.append(f'<text x="346" y="537" font-size="19" fill="{C_INK}">{lab["calc"]}</text>')

    if kind == "right":
        lines = ["C\u00b2 = A\u00b2 + B\u00b2     \u00b7     \u03b1 + \u03b2 + \u03b3 = 180\u00b0"
                 "     \u00b7     \u03b3 = 90\u00b0"]
    elif kind == "isosceles":
        lines = ["A = B     \u00b7     \u03b1 = \u03b2 = (180\u00b0 \u2212 \u03b3) / 2"
                 "     \u00b7     C = 2\u00b7A\u00b7sin(\u03b3/2)",
                 "A\u00b2 = (C/2)\u00b2 + h\u00b2     \u00b7     \u03b3 + 2\u00b7\u03b1 = 180\u00b0"]
    else:
        lines = ["A / sin \u03b1 = B / sin \u03b2 = C / sin \u03b3",
                 "A\u00b2 = B\u00b2 + C\u00b2 \u2212 2\u00b7B\u00b7C\u00b7cos \u03b1     \u00b7     "
                 "\u03b1 + \u03b2 + \u03b3 = 180\u00b0"]
    yy = 574
    for line in lines:
        o.append(f'<text x="40" y="{yy}" font-size="19" fill="{C_MUTED}" '
                 f'font-family="DejaVu Sans Mono, Liberation Mono, monospace">{line}</text>')
        yy += 30

    o.append('</svg>')
    return "\n".join(o)
