#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Explanatory schematics for the eccentric polygon cut and the three-jaw shim.

Two static pictures shown above the eccentric-cut form:

  eccentric - what the eccentricity e means: the polygon axis is moved off
              the shaft axis by e, so the cut depths differ per face
                  h_k = R - r - e*cos(2*pi*k/n),
              h_max = R - r + e (nearest face), h_min = R - r - e.
  shim      - a three-jaw chuck with a shim under one jaw: the shim
              thickness is s = 1.5*e (e = 2s/3), because the two free jaws
              let the workpiece move by e/2 and the shimmed jaw adds e.
"""
import math


C_INK = "#16233a"
C_NAVY = "#16336e"
C_STEEL = "#8fa6c8"
C_ACCENT = "#1d4ed8"
C_GREEN = "#0b7a2f"
C_MUTED = "#64748b"
C_FILL = "#dce6f2"
C_POLY = "#f5f9ff"
C_SHIM = "#c9e7c9"

TEXT = {
    'cz': {
        'ecc_title': "Co je excentricita e",
        'ecc_sub': "osa mnohoúhelníku je posunutá od osy hřídele o e",
        'shaft_axis': "osa hřídele",
        'poly_axis': "osa mnohoúhelníku",
        'ecc_formula': "h_k = R − r − e·cos(2πk/n)",
        'ecc_hmax': "nejbližší plocha: h_max = R − r + e",
        'ecc_hmin': "nejvzdálenější plocha: h_min = R − r − e",
        'shim_title': "Excentricita v tříčelisťovém sklíčidle",
        'shim_sub': "podložka pod jednou čelistí posune osu hřídele",
        'shim_label': "podložka s = 1,5·e",
        'shim_note': "tři čelisti po 120° · e = 2s/3",
        'shim_jaw': "čelist",
    },
    'en': {
        'ecc_title': "What the eccentricity e means",
        'ecc_sub': "the polygon axis is offset from the shaft axis by e",
        'shaft_axis': "shaft axis",
        'poly_axis': "polygon axis",
        'ecc_formula': "h_k = R − r − e·cos(2πk/n)",
        'ecc_hmax': "nearest face: h_max = R − r + e",
        'ecc_hmin': "farthest face: h_min = R − r − e",
        'shim_title': "Eccentricity in a three-jaw chuck",
        'shim_sub': "a shim under one jaw shifts the shaft axis",
        'shim_label': "shim s = 1.5·e",
        'shim_note': "three jaws 120° apart · e = 2s/3",
        'shim_jaw': "jaw",
    },
}

W, H = 520, 430


def _esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _text(x, y, s, size=14, fill=C_INK, weight="normal", anchor="middle"):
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


def _dim(x1, y1, x2, y2, colour, size=7):
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{colour}" stroke-width="1.6"/>'
            + _arrow(x1, y1, x1 - x2, y1 - y2, size, colour)
            + _arrow(x2, y2, x2 - x1, y2 - y1, size, colour))


def _cross(x, y, size=9, colour=C_MUTED):
    return (f'<line x1="{x - size}" y1="{y}" x2="{x + size}" y2="{y}" '
            f'stroke="{colour}" stroke-width="1.3"/>'
            f'<line x1="{x}" y1="{y - size}" x2="{x}" y2="{y + size}" '
            f'stroke="{colour}" stroke-width="1.3"/>')


def _svg_open(title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
            f'viewBox="0 0 {W} {H}" role="img" '
            f'font-family="DejaVu Sans, Liberation Sans, Arial, sans-serif">'
            f'<title>{_esc(title)}</title>'
            f'<rect width="{W}" height="{H}" fill="#ffffff"/>')


def render_eccentric(lang="cz"):
    """Picture: polygon axis shifted by e from the shaft axis."""
    lang = lang if lang in TEXT else 'cz'
    t = TEXT[lang]
    cx, cy, r = 260.0, 205.0, 120.0
    e_px = 48.0                                  # exaggerated for clarity
    rc = 88.0                                    # polygon circumradius

    o = [_svg_open(t['ecc_title'])]
    o.append(_text(260, 32, _esc(t['ecc_title']), size=20, weight="700"))
    o.append(_text(260, 54, _esc(t['ecc_sub']), size=13, fill=C_MUTED))

    # shaft circle and the offset hexagon
    o.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{C_FILL}" '
             f'stroke="{C_STEEL}" stroke-width="2"/>')
    pts = []
    for k in range(6):
        a = math.radians(-60.0 + 60.0 * k)
        pts.append((cx + e_px + rc * math.cos(a), cy + rc * math.sin(a)))
    o.append('<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) +
             f'" fill="{C_POLY}" stroke="{C_NAVY}" stroke-width="2.6"/>')

    # axes: shaft (cross) and the shifted polygon centre (dot)
    o.append(_cross(cx, cy, 10))
    o.append(_text(cx, cy + 92, _esc(t['shaft_axis']), size=12, fill=C_MUTED, anchor="start"))
    o.append(f'<circle cx="{cx + e_px:.1f}" cy="{cy}" r="4.2" fill="{C_ACCENT}"/>')
    o.append(_text(cx + e_px + 12, cy - 16, _esc(t['poly_axis']), size=12,
                   fill=C_ACCENT, anchor="start"))
    o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" '
             'stroke-width="1.2" stroke-dasharray="4 3"/>'
             % (cx, cy, cx + e_px, cy, C_ACCENT))

    # e dimension between the two centres
    o.append(_dim(cx, cy + 14, cx + e_px, cy + 14, C_ACCENT))
    o.append(_text(cx + e_px / 2, cy + 30, "e", size=15, weight="700", fill=C_ACCENT))

    # formula band
    o.append('<rect x="40" y="330" width="440" height="80" rx="8" '
             'fill="#f8f9fa" stroke="#cbd5e1" stroke-width="1.5"/>')
    o.append(_text(260, 358, _esc(t['ecc_formula']), size=16, weight="700"))
    o.append(_text(260, 382, _esc(t['ecc_hmax']), size=12, fill=C_INK))
    o.append(_text(260, 400, _esc(t['ecc_hmin']), size=12, fill=C_INK))
    o.append("</svg>")
    return "\n".join(o)


def render_shim(lang="cz"):
    """Picture: three-jaw chuck with a shim under one jaw, s = 1.5*e."""
    lang = lang if lang in TEXT else 'cz'
    t = TEXT[lang]
    cx, cyw = 260.0, 250.0                     # workpiece centre
    rw = 78.0                                   # workpiece radius on screen
    e_px = 26.0                                 # axis shift (exaggerated)
    s_px = 1.5 * e_px                           # shim = 1.5 * e
    cyc = cyw - e_px                            # chuck axis (workpiece pushed up)
    half_jaw = 40.0

    o = [_svg_open(t['shim_title'])]
    o.append(_text(260, 30, _esc(t['shim_title']), size=20, weight="700"))
    o.append(_text(260, 52, _esc(t['shim_sub']), size=13, fill=C_MUTED))

    # workpiece (shaft) circle
    o.append(f'<circle cx="{cx}" cy="{cyw}" r="{rw}" fill="{C_FILL}" '
             f'stroke="{C_NAVY}" stroke-width="2.4"/>')
    # chuck axis cross and workpiece centre dot
    o.append(_cross(cx, cyc, 9))
    o.append(f'<circle cx="{cx}" cy="{cyw}" r="4.2" fill="{C_ACCENT}"/>')

    # two lower jaws, faces tangent to the workpiece (the part rests on them)
    for ang in (30.0, 150.0):
        a = math.radians(ang)
        nx, ny = math.cos(a), math.sin(a)          # outward normal of the face
        px, py = cx + rw * nx, cyw + rw * ny       # face midpoint (on the workpiece)
        tx, ty = -ny, nx
        x1, y1 = px - half_jaw * tx, py - half_jaw * ty
        x2, y2 = px + half_jaw * tx, py + half_jaw * ty
        o.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                 f'stroke="{C_INK}" stroke-width="7" stroke-linecap="round"/>')
        bx1, by1 = x1 + 24 * nx, y1 + 24 * ny
        bx2, by2 = x2 + 24 * nx, y2 + 24 * ny
        o.append(f'<line x1="{bx1:.1f}" y1="{by1:.1f}" x2="{bx2:.1f}" y2="{by2:.1f}" '
                 f'stroke="#9aa7b8" stroke-width="14" stroke-linecap="round"/>')

    # top jaw: face above the workpiece by the shim thickness
    face_y = cyw - rw - s_px
    o.append(f'<line x1="{cx - half_jaw:.1f}" y1="{face_y:.1f}" '
             f'x2="{cx + half_jaw:.1f}" y2="{face_y:.1f}" '
             f'stroke="{C_INK}" stroke-width="7" stroke-linecap="round"/>')
    o.append(f'<line x1="{cx - half_jaw:.1f}" y1="{face_y - 22:.1f}" '
             f'x2="{cx + half_jaw:.1f}" y2="{face_y - 22:.1f}" '
             f'stroke="#9aa7b8" stroke-width="14" stroke-linecap="round"/>')

    # the shim fills the gap between the top jaw face and the workpiece
    o.append(f'<rect x="{cx - half_jaw:.1f}" y="{face_y:.1f}" width="{2 * half_jaw:.1f}" '
             f'height="{s_px:.1f}" fill="{C_SHIM}" stroke="{C_GREEN}" stroke-width="1.8"/>')
    o.append(_text(cx + half_jaw + 14, face_y + s_px / 2 + 5,
                   _esc(t['shim_label']), size=13, weight="700", fill=C_GREEN,
                   anchor="start"))

    # e between the chuck axis and the workpiece centre
    ex = cx - rw - 34
    o.append(_dim(ex, cyc, ex, cyw, C_ACCENT))
    o.append(_text(ex - 8, (cyc + cyw) / 2 + 5, "e", size=15, weight="700",
                   fill=C_ACCENT, anchor="end"))

    o.append(_text(260, 400, _esc(t['shim_note']), size=13, fill=C_MUTED))
    o.append("</svg>")
    return "\n".join(o)


if __name__ == "__main__":
    print(render_eccentric("cz"))
    print(render_shim("cz"))
