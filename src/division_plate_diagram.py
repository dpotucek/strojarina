#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SVG schematic 'dividing with touching discs' for given N and R.

Geometry is exact - the small discs touch the main disc AND their two
neighbours, which fixes r from R and N:
    s = sin(pi/N)
    2*(R+r)*s = 2*r   ->   r = R*s/(1-s)

The drawing is normalised: the whole rosette is scaled to fit the canvas,
the numbers printed are the real millimetres of the calculation.
"""
import math

from svg_number import fmt as _fmt

W, H = 1200, 850
CX, CY = 580.0, 432.0
MAX_OUTER = 270.0                    # px radius of the rosette on the canvas

C_INK = "#16233a"
C_MUTED = "#64748b"
C_BLUE = "#1d4ed8"
C_BLUE_F = "#dbe8fb"
C_OR = "#b45309"
C_OR_F = "#fbd38d"
C_OR_S = "#c2410c"
C_GREEN = "#15803d"

TEXT = {
    'cz': {
        'title': 'D\u011blen\u00ed pomoc\u00ed dot\u00fdkaj\u00edc\u00edch se kotou\u010dk\u016f',
        'subtitle': 'Pohled shora \u00b7 N = {n} d\u00edl\u016f \u00b7 mal\u00e9 kotou\u010dky se dot\u00fdkaj\u00ed '
                    'hlavn\u00edho kotou\u010de i obou soused\u016f',
        'main': 'HLAVN\u00cd KOTOU\u010c',
        'main_r': 'polom\u011br R = {R} mm',
        'same1': 'Stejn\u00e9 mal\u00e9 kotou\u010dky',
        'same2': 'polom\u011br r = {r} mm',
        'same3': 'pr\u016fm\u011br {d} mm',
        'same4': 'dot\u00fdkaj\u00ed se navz\u00e1jem',
        'dr': 'tmav\u011b oran\u017eov\u00e9 = dot\u00fdkaj\u00ed se soused\u00e9',
        'centres1': 'St\u0159edy kotou\u010dk\u016f',
        'centres2': 'jsou body d\u011blen\u00ed',
        'legend1': 'dotykov\u00e9 body',
        'legend2': 'mezi sousedy i s hl. kotou\u010dem',
        'formula': 'Pro N = {n}:  r = R \u00b7 sin(180\u00b0 / N) / [1 \u2212 sin(180\u00b0 / N)] = {r} mm',
        'line2': 'Vzd\u00e1lenost st\u0159ed\u016f sousedn\u00edch kotou\u010dk\u016f je 2r = {d} mm; '
                 'st\u0159edy le\u017e\u00ed na kru\u017enici o polom\u011bru R + r = {rr} mm.',
        'caption': 'hlavn\u00ed kotou\u010d R = {R} mm \u00b7 mal\u00fd kotou\u010dek r = {r} mm',
    },
    'en': {
        'title': 'Dividing with touching discs',
        'subtitle': 'Top view \u00b7 N = {n} divisions \u00b7 the small discs touch the main disc '
                    'and both neighbours',
        'main': 'MAIN DISC',
        'main_r': 'radius R = {R} mm',
        'same1': 'Identical small discs',
        'same2': 'radius r = {r} mm',
        'same3': 'diameter {d} mm',
        'same4': 'touching each other',
        'dr': 'darker orange = touches the neighbours',
        'centres1': 'Disc centres',
        'centres2': 'are the division points',
        'legend1': 'contact points',
        'legend2': 'between neighbours and the main disc',
        'formula': 'For N = {n}:  r = R \u00b7 sin(180\u00b0 / N) / [1 \u2212 sin(180\u00b0 / N)] = {r} mm',
        'line2': 'Centres of neighbouring discs are 2r = {d} mm apart; the centres lie on a '
                 'circle of radius R + r = {rr} mm.',
        'caption': 'main disc R = {R} mm \u00b7 small disc r = {r} mm',
    },
}


def _n(v):
    """SVG coordinate / attribute number."""
    return f"{v:.1f}".rstrip("0").rstrip(".")


def render(divisions, diameter, small_radius, lang="cz"):
    """Return the SVG of the division-plate rosette for the calculation.

    divisions: number of divisions N
    diameter:  main disc diameter in mm
    small_radius: radius r of the small discs in mm (from calculate_disks_radius)
    """
    t = TEXT[lang if lang in TEXT else 'cz']
    f = lambda v: _fmt(v, 4, lang if lang in TEXT else 'cz')   # noqa: E731
    N = int(divisions)
    R_mm = diameter / 2.0
    r_mm = small_radius
    scale = MAX_OUTER / (R_mm + 2 * r_mm)
    Rp, rp = R_mm * scale, r_mm * scale
    orbit = Rp + rp
    text_in = Rp >= 100              # main disc big enough to carry its own label

    def pt(a_deg, rad):
        a = math.radians(a_deg)
        return CX + rad * math.cos(a), CY + rad * math.sin(a)

    def arrow(x1, y1, x2, y2, colour, width=2.2, size=12):
        dx, dy = x2 - x1, y2 - y1
        n = math.hypot(dx, dy) or 1.0
        ux, uy = dx / n, dy / n
        px, py = -uy, ux
        bx, by = x2 - ux * size, y2 - uy * size
        w = size * 0.5
        return (f'<line x1="{_n(x1)}" y1="{_n(y1)}" x2="{_n(bx)}" y2="{_n(by)}" stroke="{colour}" '
                f'stroke-width="{width}"/>'
                f'<path d="M {_n(x2)},{_n(y2)} L {_n(bx + px * w)},{_n(by + py * w)} '
                f'L {_n(bx - px * w)},{_n(by - py * w)} Z" fill="{colour}"/>')

    o = []
    o.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
             f'viewBox="0 0 {W} {H}" font-family="DejaVu Sans, Liberation Sans, Arial, sans-serif">')
    o.append(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')

    # ---- title ------------------------------------------------------------
    o.append(f'<text x="600" y="58" text-anchor="middle" font-size="40" font-weight="700" '
             f'fill="{C_INK}">{t["title"]}</text>')
    o.append(f'<text x="600" y="94" text-anchor="middle" font-size="19" fill="{C_MUTED}">'
             f'{t["subtitle"].format(n=N)}</text>')
    if not text_in:
        o.append(f'<text x="600" y="122" text-anchor="middle" font-size="17" '
                 f'fill="{C_BLUE}">{t["caption"].format(R=f(R_mm), r=f(r_mm), n=N)}</text>')

    # ---- orbit circle and radii --------------------------------------------
    o.append(f'<circle cx="{_n(CX)}" cy="{_n(CY)}" r="{_n(orbit)}" fill="none" stroke="#94a3b8" '
             f'stroke-width="2" stroke-dasharray="10 7"/>')
    for k in range(N):
        x, y = pt(360.0 * k / N, orbit)
        o.append(f'<line x1="{_n(CX)}" y1="{_n(CY)}" x2="{_n(x)}" y2="{_n(y)}" stroke="#94a3b8" '
                 f'stroke-width="1.4" stroke-dasharray="6 5"/>')

    # ---- small discs ---------------------------------------------------------
    small = [pt(360.0 * k / N, orbit) for k in range(N)]
    for x, y in small:
        o.append(f'<circle cx="{_n(x)}" cy="{_n(y)}" r="{_n(rp)}" fill="{C_OR_F}" stroke="{C_OR}" '
                 f'stroke-width="3"/>')
    hub = max(2.0, min(5.5, rp * 0.16))
    for x, y in small:
        o.append(f'<circle cx="{_n(x)}" cy="{_n(y)}" r="{_n(hub)}" fill="#ffffff" stroke="{C_INK}" '
                 f'stroke-width="{max(1.5, min(3.0, hub * 0.55)):.1f}"/>')

    # ---- main disc ------------------------------------------------------------
    o.append(f'<circle cx="{_n(CX)}" cy="{_n(CY)}" r="{_n(Rp)}" fill="{C_BLUE_F}" stroke="{C_BLUE}" '
             f'stroke-width="3.5"/>')
    o.append(f'<circle cx="{_n(CX)}" cy="{_n(CY)}" r="{_n(max(1.5, min(5.5, Rp * 0.05)))}" fill="{C_INK}"/>')

    # ---- tangency markers -----------------------------------------------------
    if rp >= 6:
        for k in range(N):
            tx, ty = pt(360.0 * k / N, Rp)      # main disc <-> small disc
            o.append(f'<circle cx="{_n(tx)}" cy="{_n(ty)}" r="4.8" fill="{C_GREEN}" stroke="#ffffff" '
                     f'stroke-width="1.4"/>')
        for k in range(N):                      # small disc <-> neighbour
            x1, y1 = small[k]
            x2, y2 = small[(k + 1) % N]
            o.append(f'<circle cx="{_n((x1 + x2) / 2)}" cy="{_n((y1 + y2) / 2)}" r="4.8" '
                     f'fill="{C_GREEN}" stroke="#ffffff" stroke-width="1.4"/>')

    # ---- numbering ------------------------------------------------------------
    n = len(str(N))
    num_fs = max(0.0, min(19.0, rp * 0.62, 34.0 / n))
    left_k = min(range(N), key=lambda i: small[i][0])
    up = max(range(N), key=lambda i: small[i][0] - (small[i][1] - CY) * 0.6)
    dn = max(range(N), key=lambda i: small[i][0] + (small[i][1] - CY) * 0.6)
    if num_fs >= 10 and rp >= 26:
        for k in range(N):
            if k == dn or (k == left_k and rp >= 40):
                continue                    # r dimension / centre highlight sits here
            x, y = small[k]
            ox, oy = x - CX, y - CY
            d = math.hypot(ox, oy) or 1.0
            lx, ly = x + ox / d * rp * 0.55, y + oy / d * rp * 0.55
            o.append(f'<text x="{_n(lx)}" y="{_n(ly + num_fs * 0.36)}" text-anchor="middle" '
                     f'font-size="{num_fs:.1f}" font-weight="700" fill="{C_OR_S}">{k + 1}</text>')

    # ---- main disc lettering ---------------------------------------------------
    if text_in:
        fs1 = min(20.0, Rp * 0.145)
        fs2 = min(16.0, Rp * 0.115)
        o.append(f'<text x="{_n(CX)}" y="{_n(CY - Rp * 0.32)}" text-anchor="middle" '
                 f'font-size="{fs1:.1f}" font-weight="700" fill="{C_INK}">{t["main"]}</text>')
        o.append(f'<text x="{_n(CX)}" y="{_n(CY + Rp * 0.52)}" text-anchor="middle" '
                 f'font-size="{fs2:.1f}" fill="{C_BLUE}">{t["main_r"].format(R=f(R_mm))}</text>')
        # dimension R
        o.append(arrow(CX, CY, CX + Rp, CY, C_BLUE, 2.2, 11))
        o.append(f'<text x="{_n(CX + Rp * 0.55)}" y="{_n(CY - 10)}" text-anchor="middle" font-size="19" '
                 f'font-weight="700" fill="{C_BLUE}">R</text>')

    # ---- dimension r on the left-most disc ----------------------------------------
    dx0, dy0 = small[left_k]
    dim_r = text_in and rp >= 40
    if dim_r:
        o.append(arrow(dx0, dy0, dx0 - rp, dy0, C_OR_S, 2.2, 11))
        o.append(f'<text x="{_n(dx0 - rp * 0.5)}" y="{_n(dy0 + 24)}" text-anchor="middle" font-size="19" '
                 f'font-weight="700" fill="{C_OR_S}">r</text>')

    # ---- callouts on the right ---------------------------------------------------
    bx, by = small[up]
    dx, dy = 902 - bx, 232 - by
    dn_ = math.hypot(dx, dy) or 1.0
    ax, ay = bx + dx / dn_ * rp * 0.85, by + dy / dn_ * rp * 0.85
    o.append(f'<path d="M 902,232 L {_n(ax)},{_n(ay)}" fill="none" stroke="{C_OR}" stroke-width="2"/>')
    o.append(f'<circle cx="{_n(ax)}" cy="{_n(ay)}" r="4.2" fill="{C_OR}"/>')
    o.append(f'<rect x="900" y="152" width="270" height="118" rx="10" fill="#fffaf0" stroke="{C_OR}" '
             f'stroke-width="2.4"/>')
    o.append(f'<text x="1035" y="182" text-anchor="middle" font-size="19" font-weight="700" '
             f'fill="{C_INK}">{t["same1"]}</text>')
    o.append(f'<text x="1035" y="207" text-anchor="middle" font-size="16" fill="{C_MUTED}">'
             f'{t["same2"].format(r=f(r_mm))}</text>')
    o.append(f'<text x="1035" y="229" text-anchor="middle" font-size="16" fill="{C_MUTED}">'
             f'{t["same3"].format(d=f(2 * r_mm))}</text>')
    o.append(f'<text x="1035" y="251" text-anchor="middle" font-size="14" fill="{C_MUTED}">'
             f'{t["same4"]}</text>')

    cx2, cy2 = small[dn]
    o.append(f'<circle cx="{_n(cx2)}" cy="{_n(cy2)}" r="11" fill="none" stroke="{C_GREEN}" '
             f'stroke-width="2" stroke-dasharray="5 3"/>')
    o.append(f'<path d="M {_n(cx2 + 11)},{_n(cy2)} L 902,{_n(cy2 - 8)}" fill="none" '
             f'stroke="{C_GREEN}" stroke-width="2"/>')
    o.append(f'<rect x="900" y="518" width="270" height="76" rx="10" fill="#f6fdf7" '
             f'stroke="{C_GREEN}" stroke-width="2.4"/>')
    o.append(f'<text x="1035" y="548" text-anchor="middle" font-size="20" font-weight="700" '
             f'fill="{C_INK}">{t["centres1"]}</text>')
    o.append(f'<text x="1035" y="574" text-anchor="middle" font-size="16" fill="{C_MUTED}">'
             f'{t["centres2"]}</text>')

    # ---- legend: tangency points ------------------------------------------------
    o.append(f'<rect x="30" y="596" width="262" height="80" rx="10" fill="#f6fdf7" stroke="{C_GREEN}" '
             f'stroke-width="2.4"/>')
    o.append(f'<circle cx="62" cy="626" r="6" fill="{C_GREEN}"/>')
    o.append(f'<text x="78" y="632" font-size="17" fill="{C_INK}">{t["legend1"]}</text>')
    o.append(f'<text x="44" y="660" font-size="14" fill="{C_MUTED}">{t["legend2"]}</text>')

    # ---- formula band -----------------------------------------------------------
    o.append('<rect x="48" y="722" width="1104" height="88" rx="12" fill="#f0f9ff" '
             'stroke="#7dd3fc" stroke-width="2"/>')
    o.append(f'<text x="600" y="762" text-anchor="middle" font-size="24" font-weight="700" '
             f'fill="{C_INK}">{t["formula"].format(n=N, r=f(r_mm))}</text>')
    o.append(f'<text x="600" y="794" text-anchor="middle" font-size="17" fill="{C_MUTED}">'
             f'{t["line2"].format(d=f(2 * r_mm), rr=f(R_mm + r_mm))}</text>')

    o.append('</svg>')
    return "\n".join(o)
