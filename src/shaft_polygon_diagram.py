#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SVG schematic: a regular polygon cut on a round shaft.

Cross-section of the shaft (circle, diameter D) with the polygon drawn to
scale from the requested edge length.  In the "max" variant the polygon
corners lie on the circumference, in the "edge" variant the polygon keeps
the axis.  Hatched = material removed.

Dimensions drawn: D (diameter), a (edge length), h (cut depth) and, for an
even number of sides, SW (across flats = wrench size).
"""
import math

from svg_number import fmt

W, H = 1000, 560
CX, CY = 330.0, 270.0
MAX_R = 170.0

C_INK = "#16233a"
C_NAVY = "#16336e"
C_STEEL = "#8fa6c8"
C_ACCENT = "#1d4ed8"
C_GREEN = "#0b7a2f"
C_MUTED = "#64748b"
C_FILL = "#dce6f2"

TEXT = {
    'cz': {
        'title_max': "{name} na hřídeli – maximální",
        'title_edge': "{name} na hřídeli – zadaná hrana",
        'title_stock': "{name} – minimální materiál pro hranu",
        'title_ecc': "{name} na hřídeli – excentrický řez",
        'stock_note': "nejmenší kruh, ze kterého jde {name} vyřezat s ostrými rohy",
        'ecc_note': "osa mnohoúhelníku posunutá o e = {e} mm · hloubky řezu po plochách",
        'sub': "Průřez hřídele · D = {d} mm · {name}",
        'bore': "D = {d} mm",
        'edge': "a = {a} mm",
        'depth': "h = {h} mm",
        'sw': "SW = {sw} mm",
        'ecc': "e = {e} mm",
        'ecc_max': "e max = {e} mm",
        'ecc_shim': "podložka 3čelisť. sklíčidla: {s} mm",
        'note_h': "šrafované = odebraný materiál · a – délka hrany · h – hloubka řezu na jednu plošku",
        'note_sw': "SW – velikost klíče (vzdálenost protilehlých ploch)",
        'calc': "Výpočet",
        'calc_max': "a = D · sin(π/n)",
        'calc_edge': "h = R − a / (2·tan(π/n))",
        'calc_stock': "D = a / sin(π/n)",
        'calc_ecc': "h_k = R − r − e·cos(2πk/n)",
    },
    'en': {
        'title_max': "{name} on a shaft – maximum",
        'title_edge': "{name} on a shaft – given edge",
        'title_stock': "{name} – minimum stock for an edge",
        'title_ecc': "{name} on a shaft – eccentric cut",
        'stock_note': "smallest circle that yields the {name} with sharp corners",
        'ecc_note': "polygon axis offset by e = {e} mm · cut depth per face",
        'sub': "Shaft cross-section · D = {d} mm · {name}",
        'bore': "D = {d} mm",
        'edge': "a = {a} mm",
        'depth': "h = {h} mm",
        'sw': "SW = {sw} mm",
        'ecc': "e = {e} mm",
        'ecc_max': "e max = {e} mm",
        'ecc_shim': "3-jaw chuck shim: {s} mm",
        'note_h': "hatched = material removed · a – edge length · h – cut depth per face",
        'note_sw': "SW – wrench size (across flats)",
        'calc': "Calculation",
        'calc_max': "a = D · sin(π/n)",
        'calc_edge': "h = R − a / (2·tan(π/n))",
        'calc_stock': "D = a / sin(π/n)",
        'calc_ecc': "h_k = R − r − e·cos(2πk/n)",
    },
}

NAMES = {
    'cz': {'triangle': 'Trojúhelník', 'square': 'Čtverec', 'hexagon': 'Šestihran',
           'octagon': 'Osmi­hran', 'dodecagon': 'Dvanácti­hran'},
    'en': {'triangle': 'Triangle', 'square': 'Square', 'hexagon': 'Hexagon',
           'octagon': 'Octagon', 'dodecagon': 'Dodecagon'},
}


def _esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _text(x, y, s, size=15, fill=C_INK, weight="normal", anchor="middle"):
    return (f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}">{s}</text>')


def _arrow(x, y, dx, dy, size, colour):
    n = math.hypot(dx, dy) or 1.0
    ux, uy = dx / n, dy / n
    px, py = -uy, ux
    bx, by = x - size * ux, y - size * uy
    w = size * 0.36
    return (f'<path d="M {x:.1f},{y:.1f} L {bx + w * px:.1f},{by + w * py:.1f} '
            f'L {bx - w * px:.1f},{by - w * py:.1f} Z" fill="{colour}"/>')


def _dim(x1, y1, x2, y2, colour):
    """Arrowed dimension line between two points."""
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{colour}" stroke-width="1.8"/>'
            + _arrow(x1, y1, x1 - x2, y1 - y2, 8, colour)
            + _arrow(x2, y2, x2 - x1, y2 - y1, 8, colour))


def _vertex_angles(sides):
    """Vertex angles (deg, screen coords y down); one edge is horizontal."""
    offset = 180.0 / sides - 90.0
    return [offset + k * 360.0 / sides for k in range(sides)]


def _top_or_bottom_edge(pts):
    """The horizontal edge of the polygon: returns (p_left, p_right, y)."""
    edges = list(zip(pts, pts[1:] + pts[:1]))
    horizontal = [e for e in edges if abs(e[0][1] - e[1][1]) < 1e-6]
    if not horizontal:
        return None
    p1, p2 = horizontal[0]
    if p1[0] > p2[0]:
        p1, p2 = p2, p1
    return p1, p2, p1[1]


def _mirror_if_edge_on_top(pts, sides):
    """For odd side counts only one horizontal edge exists; put it below the axis."""
    if sides % 2 == 0:
        return pts
    edge = _top_or_bottom_edge(pts)
    if edge and edge[2] < CY:
        return [(x, 2 * CY - y) for x, y in pts]
    return pts


def render(sides, diameter, edge_length, depth, across_flats, polygon_id, mode,
           lang="cz", eccentricity=0.0):
    """Return the SVG text of the shaft-polygon cross-section.

    sides        - number of polygon sides
    diameter     - shaft diameter D (mm)
    edge_length  - polygon edge a (mm)
    depth        - cut depth h per face (mm)
    across_flats - distance over opposite faces (mm)
    polygon_id   - key into NAMES (triangle, square, hexagon, ...)
    mode         - 'max', 'edge', 'stock' or 'ecc'
    eccentricity - offset of the polygon axis for mode 'ecc' (mm)
    """
    lang = lang if lang in TEXT else 'cz'
    t = TEXT[lang]
    name = NAMES[lang].get(polygon_id, str(sides))

    scale = MAX_R / (diameter / 2.0)
    r_px = MAX_R                                  # shaft radius on screen
    # polygon circumradius from its edge: a = 2 Rc sin(pi/n)
    rc_px = (edge_length / (2.0 * math.sin(math.pi / sides))) * scale
    h_px = depth * scale

    angles = _vertex_angles(sides)
    pts = [(CX + rc_px * math.cos(math.radians(a)),
            CY + rc_px * math.sin(math.radians(a))) for a in angles]
    # choose the orientation that puts a horizontal edge below the axis,
    # so the edge and depth dimensions sit under the polygon
    pts = _mirror_if_edge_on_top(pts, sides)
    e_px = eccentricity * scale if mode == 'ecc' else 0.0
    if e_px:
        # the polygon axis is shifted along the normal of the bottom face
        pts = [(x, y + e_px) for x, y in pts]
    poly = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    inr_px = rc_px * math.cos(math.pi / sides)
    edge = _top_or_bottom_edge(pts)
    depth_max = depth + eccentricity
    depth_min = depth - eccentricity

    o = []
    o.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
             f'viewBox="0 0 {W} {H}" role="img" '
             f'font-family="DejaVu Sans, Liberation Sans, Arial, sans-serif">')
    title = t['title_' + ('max' if mode == 'max' else 'edge' if mode == 'edge'
                          else 'ecc' if mode == 'ecc' else 'stock')].format(name=name)
    o.append(f'<title>{_esc(title)}</title>')
    o.append('<defs><pattern id="hatch" width="9" height="9" patternUnits="userSpaceOnUse" '
             'patternTransform="rotate(45)">'
             '<line x1="0" y1="0" x2="0" y2="9" stroke="#e8c79a" stroke-width="5"/>'
             '</pattern></defs>')
    o.append(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')
    o.append(_text(450, 40, _esc(title), size=24, weight="700"))
    if mode == 'stock':
        subtitle = t['stock_note'].format(name=name)
    elif mode == 'ecc':
        subtitle = t['ecc_note'].format(e=fmt(eccentricity, 4, lang))
    else:
        subtitle = t['sub'].format(d=diameter, name=name)
    o.append(_text(450, 66, _esc(subtitle), size=14, fill=C_MUTED))

    # shaft circle with hatching = material removed outside the polygon
    o.append(f'<circle cx="{CX}" cy="{CY}" r="{r_px}" fill="url(#hatch)" '
             f'stroke="{C_STEEL}" stroke-width="2"/>')
    # polygon body = remaining material
    o.append(f'<polygon points="{poly}" fill="{C_FILL}" stroke="{C_NAVY}" stroke-width="3"/>')
    # axis cross
    o.append(f'<line x1="{CX - 14}" y1="{CY}" x2="{CX + 14}" y2="{CY}" '
             f'stroke="{C_MUTED}" stroke-width="1.2"/>')
    o.append(f'<line x1="{CX}" y1="{CY - 14}" x2="{CX}" y2="{CY + 14}" '
             f'stroke="{C_MUTED}" stroke-width="1.2"/>')

    # --- D: vertical dimension left of the shaft ---------------------------
    dx = CX - r_px - 45
    o.append(_dim(dx, CY - r_px, dx, CY + r_px, C_ACCENT))
    o.append(_text(dx, CY - r_px - 12, _esc(t['bore'].format(d=fmt(diameter, 4, lang))),
                   size=15, weight="700", fill=C_ACCENT))

    # --- a and h at the horizontal edge ------------------------------------
    if edge:
        p1, p2, y_e = edge
        below = y_e > CY
        # the edge dimension sits below the depth dimension when h is large
        if mode == 'ecc':
            offset = 30.0 if below else -30.0
        else:
            offset = max(30.0, h_px + 30.0) if below else -30.0
        dim_y = y_e + offset
        for gx in (p1[0], p2[0]):
            o.append(f'<line x1="{gx:.1f}" y1="{y_e:.1f}" x2="{gx:.1f}" '
                     f'y2="{dim_y + (10 if below else -10):.1f}" stroke="{C_MUTED}" '
                     f'stroke-width="1" stroke-dasharray="4 3"/>')
        o.append(_dim(p1[0], dim_y, p2[0], dim_y, C_ACCENT))
        o.append(_text((p1[0] + p2[0]) / 2, dim_y + (20 if below else -8),
                       _esc(t['edge'].format(a=fmt(edge_length, 4, lang))),
                       size=15, weight="700", fill=C_ACCENT))

        # h: from the circumference to the face, along the edge midpoint
        hx = (p1[0] + p2[0]) / 2
        rim_y = CY + r_px if below else CY - r_px
        h_face = depth_max if below else depth_min
        if max(h_px, e_px) > 0.6:
            o.append(_dim(hx, rim_y, hx, y_e, C_GREEN))
            o.append(_text(hx + 10, (rim_y + y_e) / 2 + 5,
                           _esc(t['depth'].format(h=fmt(h_face, 4, lang))),
                           size=15, weight="700", fill=C_GREEN, anchor="start"))
        if mode == 'ecc' and e_px > 0.6:
            # the opposite face (shallowest cut) on the other side
            top_y = CY - inr_px + e_px if below else CY + inr_px + e_px
            hx2 = hx
            rim2 = CY - r_px if below else CY + r_px
            o.append(_dim(hx2, rim2, hx2, top_y, C_GREEN))
            o.append(_text(hx2 + 10, (rim2 + top_y) / 2 + 5,
                           _esc(t['depth'].format(h=fmt(depth_min, 4, lang))),
                           size=15, weight="700", fill=C_GREEN, anchor="start"))

    # --- SW: across flats (even number of sides) ---------------------------
    if sides % 2 == 0:
        sx = CX + r_px + 45
        o.append(_dim(sx, CY + e_px - inr_px, sx, CY + e_px + inr_px, C_MUTED))
        o.append(_text(sx + 8, CY + e_px + 5,
                       _esc(t['sw'].format(sw=fmt(across_flats, 4, lang))),
                       size=15, weight="700", fill=C_INK, anchor="start"))

    # --- right-hand info panel ---------------------------------------------
    px = 690
    if mode == 'ecc':
        lines = [t['calc_ecc'], f"n = {sides}",
                 t['edge'].format(a=fmt(edge_length, 4, lang)),
                 t['ecc'].format(e=fmt(eccentricity, 4, lang)),
                 t['depth'].format(h=fmt(depth_min, 4, lang)),
                 t['depth'].format(h=fmt(depth_max, 4, lang)),
                 t['ecc_shim'].format(s=fmt(1.5 * eccentricity, 4, lang))]
    else:
        lines = [t['calc_max'] if mode == 'max'
                 else t['calc_stock'] if mode == 'stock' else t['calc_edge'],
                 f"n = {sides}",
                 t['edge'].format(a=fmt(edge_length, 4, lang)),
                 t['depth'].format(h=fmt(depth, 4, lang))]
        if sides % 2 == 0:
            lines.append(t['sw'].format(sw=fmt(across_flats, 4, lang)))
    box_h = 62 + 26 * len(lines) + 14
    o.append(f'<rect x="{px}" y="120" width="270" height="{box_h}" rx="10" '
             f'fill="#f8f9fa" stroke="#cbd5e1" stroke-width="1.5"/>')
    o.append(_text(px + 16, 152, _esc(t['calc']), size=17, weight="700", anchor="start"))
    for i, line in enumerate(lines):
        o.append(_text(px + 16, 186 + i * 26, _esc(line), size=14,
                       weight="700" if i < 2 else "normal",
                       fill=C_GREEN if i == len(lines) - 1 else C_INK, anchor="start"))

    o.append(_text(60, 520, _esc(t['note_h']), size=13, fill=C_MUTED, anchor="start"))
    if sides % 2 == 0:
        o.append(_text(60, 542, _esc(t['note_sw']), size=13, fill=C_MUTED, anchor="start"))
    o.append("</svg>")
    return "\n".join(o)
