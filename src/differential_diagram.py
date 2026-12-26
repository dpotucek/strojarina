#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SVG working-principle schematic of a differential thread.

Two threads of slightly different pitch on one bolt: one turn moves the
moving nut by the difference of the pitches.  Both thread profiles and
the three displacement bars use one common scale; the numbers printed are
the real values of the calculation (p1 = coarse, p2 = fine, effective pitch).
"""
import math

from svg_number import fmt as _fmt

W, H = 1200, 760
LOGICAL_W, LOGICAL_H = 1600, 1600 * 760 / 1200      # 1013.33
AXIS = 410
R_CREST = 52
D_A, D_B = 34.0, 30.0

C_INK = "#16233a"
C_TXT = "#334155"
C_MUTED = "#64748b"
C_LINE = "#cbd5e1"
C_STEEL_F = "#e6ecf3"
C_STEEL_S = "#7c8ba1"
C_A = "#c2410c"
C_A_F = "#fff1e0"
C_A_H = "#f6c08a"
C_B = "#1d4ed8"
C_B_F = "#e8f0fe"
C_B_H = "#a7c0f7"
C_G = "#15803d"

TEXT = {
    'cz': {
        'title': 'Diferenciální závit \u2014 princip',
        'sub': 'Jeden šroub nese dva závity s mírně odlišným stoupáním. Jedna otáčka posune '
               'matici o <tspan font-weight="700" fill="#15803d">rozdíl</tspan> stoupání, ne o jedno z nich.',
        'turn1': '1 otáčka',
        'turn2': '360°',
        'change': 'změna stoupání',
        'th_a': 'ZÁVIT A \u2014 hrubý',
        'th_b': 'ZÁVIT B \u2014 jemný',
        'fixed': 'PEVNÁ MATICE (závit A) \u2014 přišroubovaná k rámu',
        'moving': 'POHYBLIVÁ MATICE (závit B) — jezdí v drážce rámu',
        'slot1': 'drážka v rámu (vůle)',
        'slot2': '← matice se zde posouvá →',
        'p1': 'jeden stoupání závitu',
        'after': 'PO JEDNÉ OTÁČCE (360°) ŠROUBU',
        'same': 'všechny tři pruhy: stejné měřítko',
        'bar1': 'Šroub postoupí v pevné matici',
        'bar2': 'Pohyblivá matice je držená na závitu B',
        'bar3': 'Výsledný posun pohyblivé matice',
        'finer': '{x}× jemnější než hrubé stoupání',
        'band1': 'Efektivní stoupání = p₁ − p₂ = {p1} − {p2} = {pe} na jednu otáčku',
        'band2': 'Závity stejného smyslu se odečítají; opačného smyslu se sčítají (p₁ + p₂).',
        'note': 'Schéma \u2014 řez je zjednodušený (průměry ani poměr stoupání v řezu nejsou v měřítku); '
                'pruhy posuvu jsou ve společném měřítku. Šrafování značí řezaný materiál matice.',
        'phase': 'přibližná kombinace (odchylka {dev})',
        'tpi': 'TPI',
    },
    'en': {
        'title': 'Differential thread — working principle',
        'sub': 'One bolt carries two threads of slightly different pitch. One turn moves the nut by the '
               '<tspan font-weight="700" fill="#15803d">difference</tspan> of the pitches, not by either one.',
        'turn1': '1 turn',
        'turn2': '360°',
        'change': 'thread change',
        'th_a': 'THREAD A — coarse',
        'th_b': 'THREAD B — fine',
        'fixed': 'FIXED NUT (thread A) — bolted to the frame',
        'moving': 'MOVING NUT (thread B) — slides in the frame slot',
        'slot1': 'guide slot in frame (clearance)',
        'slot2': '← nut slides here →',
        'p1': 'one thread pitch',
        'after': 'AFTER ONE TURN (360°) OF THE BOLT',
        'same': 'all three bars: same scale',
        'bar1': 'Bolt advances in the fixed nut',
        'bar2': 'Moving nut is held back on thread B',
        'bar3': 'Net travel of the moving nut',
        'finer': '{x}× finer than the coarse pitch',
        'band1': 'Effective pitch = p₁ − p₂ = {p1} − {p2} = {pe} per revolution',
        'band2': 'Same-hand threads subtract; opposite-hand threads add (p₁ + p₂). '
                 'Inch threads: effective pitch = 1/TPI₁ − 1/TPI₂ (inches per turn).',
        'note': 'Schematic - the section is simplified (diameters and the pitch ratio in the section are '
                'not to scale); the travel bars share one scale. Hatching marks sectioned nut material.',
        'phase': 'approximate combination (deviation {dev})',
        'tpi': 'TPI',
    },
}


def _f(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def _rprof(x, x0, p, depth):
    return R_CREST - depth * 0.5 * (1.0 - math.cos(2 * math.pi * (x - x0) / p))


def _xs(a, b, step=1.5):
    n = max(2, int(abs(b - a) / step) + 1)
    return [a + (b - a) * i / (n - 1) for i in range(n)]


def _arrow_head(x, y, dx, dy, colour, size=13):
    n = math.hypot(dx, dy)
    ux, uy = dx / n, dy / n
    px, py = -uy, ux
    bx, by = x - ux * size, y - uy * size
    w = size * 0.52
    return (f'<path d="M {_f(x)},{_f(y)} L {_f(bx + px * w)},{_f(by + py * w)} '
            f'L {_f(bx - px * w)},{_f(by - py * w)} Z" fill="{colour}"/>')


def _dim_h(x1, x2, y, colour, ext_from=None, ext_to=None):
    s = []
    if ext_from is not None:
        s.append(f'<line x1="{_f(x1)}" y1="{_f(ext_from)}" x2="{_f(x1)}" y2="{_f(ext_to)}" '
                 f'stroke="{colour}" stroke-width="1.6"/>')
        s.append(f'<line x1="{_f(x2)}" y1="{_f(ext_from)}" x2="{_f(x2)}" y2="{_f(ext_to)}" '
                 f'stroke="{colour}" stroke-width="1.6"/>')
    s.append(f'<line x1="{_f(x1 + 10)}" y1="{_f(y)}" x2="{_f(x2 - 10)}" y2="{_f(y)}" '
             f'stroke="{colour}" stroke-width="2.4"/>')
    s.append(_arrow_head(x1, y, -1, 0, colour, 12))
    s.append(_arrow_head(x2, y, 1, 0, colour, 12))
    return "\n".join(s)


def _hatch_rail(x0, x1, y0, y1, colour="#475569"):
    s = [f'<rect x="{_f(x0)}" y="{_f(y0)}" width="{_f(x1 - x0)}" height="{_f(y1 - y0)}" '
         f'fill="#f1f5f9" stroke="{colour}" stroke-width="2"/>']
    x = x0 + 4
    while x + (y1 - y0) <= x1 - 2:
        s.append(f'<line x1="{_f(x)}" y1="{_f(y1)}" x2="{_f(x + (y1 - y0))}" y2="{_f(y0)}" '
                 f'stroke="{colour}" stroke-width="1.8"/>')
        x += 12
    return "\n".join(s)


def render(coarse, fine, effective, lang="cz", tpi=False, deviation=None, precise=True):
    """Return the SVG of the differential-thread principle.

    coarse, fine, effective: the calculated pitches (p1, p2, p_eff)
    lang: 'cz' or 'en'
    tpi:  True when the values are threads per inch instead of mm pitches
    deviation: deviation from the requested pitch (shown as a note when given)
    precise: True when the combination hits the request exactly (deviation ~ 0)
    """
    t = TEXT[lang if lang in TEXT else 'cz']
    lang = lang if lang in TEXT else 'cz'
    f3 = lambda v: _fmt(v, 3, lang)      # noqa: E731

    # layout: thread A spans 6 pitches, thread B 9 pitches, common scale
    p1_px, p2_px = 84.0, 73.5                   # reference scale of the drawing
    span_a, span_b = 6 * p1_px, 9 * p2_px
    a_x0 = 258.0
    a_x1 = a_x0 + span_a
    b_x0 = a_x1
    b_x1 = b_x0 + span_b

    def screw_section(x0, x1, p, depth):
        up = [(x, AXIS - _rprof(x, x0, p, depth)) for x in _xs(x0, x1)]
        lo = [(x, AXIS + _rprof(x, x0, p, depth)) for x in _xs(x0, x1)]
        pts = up + lo[::-1]
        d = "M " + " L ".join(f"{_f(x)},{_f(y)}" for x, y in pts) + " Z"
        return f'<path d="{d}" fill="{C_STEEL_F}" stroke="{C_STEEL_S}" stroke-width="2"/>'

    nut_top, nut_bot = AXIS - 100, AXIS + 100

    def nut_part(a, b, p, x0, depth, top):
        ys = (lambda x: AXIS - _rprof(x, x0, p, depth)) if top else (lambda x: AXIS + _rprof(x, x0, p, depth))
        outer = nut_top if top else nut_bot
        d = [f"M {_f(a)},{_f(outer)}", f"L {_f(b)},{_f(outer)}", f"L {_f(b)},{_f(ys(b))}"]
        for x in _xs(b, a):
            d.append(f"L {_f(x)},{_f(ys(x))}")
        d.append("Z")
        return " ".join(d)

    def nut(a, b, p, x0, depth, fill, hatch, stroke, clip_id):
        top = nut_part(a, b, p, x0, depth, True)
        bot = nut_part(a, b, p, x0, depth, False)
        parts = []
        parts.append(f'<defs><clipPath id="{clip_id}"><path d="{top}"/><path d="{bot}"/></clipPath></defs>')
        parts.append(f'<path d="{top}" fill="{fill}"/><path d="{bot}" fill="{fill}"/>')
        hl = []
        for c in range(int(a) - 220, int(b) + 40, 14):
            hl.append(f'<line x1="{_f(c)}" y1="{_f(nut_bot)}" x2="{_f(c + 200)}" y2="{_f(nut_top)}"/>')
        parts.append(f'<g clip-path="url(#{clip_id})" stroke="{hatch}" stroke-width="2" fill="none">'
                     + "".join(hl) + "</g>")
        parts.append(f'<path d="{top}" fill="none" stroke="{stroke}" stroke-width="3"/>')
        parts.append(f'<path d="{bot}" fill="none" stroke="{stroke}" stroke-width="3"/>')
        return "\n".join(parts)

    o = []
    o.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
             f'viewBox="0 0 {LOGICAL_W} {LOGICAL_H:.2f}" '
             f'font-family="DejaVu Sans, Liberation Sans, Arial, sans-serif">')
    o.append(f'<rect width="{LOGICAL_W}" height="{LOGICAL_H:.2f}" fill="#ffffff"/>')

    o.append(f'<text x="800" y="60" text-anchor="middle" font-size="44" font-weight="700" '
             f'fill="{C_INK}">{t["title"]}</text>')
    o.append(f'<text x="800" y="100" text-anchor="middle" font-size="21" fill="#475569">'
             f'{t["sub"]}</text>')

    # ---- rotation arrow -------------------------------------------------------
    o.append(f'<line x1="112" y1="{AXIS}" x2="258" y2="{AXIS}" stroke="#94a3b8" '
             f'stroke-width="1.6" stroke-dasharray="14 5 3 5"/>')
    cx, cy, R = 185.0, float(AXIS), 62.0
    a1, a2 = math.radians(40), math.radians(320)
    sx, sy = cx + R * math.cos(a1), cy + R * math.sin(a1)
    ex, ey = cx + R * math.cos(a2), cy + R * math.sin(a2)
    o.append(f'<path d="M {_f(sx)},{_f(sy)} A {_f(R)},{_f(R)} 0 1 1 {_f(ex)},{_f(ey)}" fill="none" '
             f'stroke="{C_INK}" stroke-width="4" stroke-linecap="round"/>')
    o.append(_arrow_head(ex, ey, -math.sin(a2), math.cos(a2), C_INK, 17))
    o.append(f'<text x="185" y="406" text-anchor="middle" font-size="21" font-weight="700" '
             f'fill="{C_INK}">{t["turn1"]}</text>')
    o.append(f'<text x="185" y="430" text-anchor="middle" font-size="15" fill="{C_MUTED}">{t["turn2"]}</text>')

    # ---- bolt, thread change, head ---------------------------------------------
    o.append(screw_section(a_x0, a_x1, p1_px, D_A))
    o.append(screw_section(b_x0, b_x1, p2_px, D_B))
    o.append(f'<rect x="{_f(b_x1)}" y="{AXIS - 64}" width="68" height="128" rx="6" '
             f'fill="#d7dee8" stroke="{C_STEEL_S}" stroke-width="2.5"/>')
    o.append(f'<line x1="{_f(b_x1 + 13)}" y1="{AXIS - 57}" x2="{_f(b_x1 + 13)}" y2="{AXIS + 57}" stroke="#aeb9c9" stroke-width="2"/>')
    o.append(f'<line x1="{_f(b_x1 + 55)}" y1="{AXIS - 57}" x2="{_f(b_x1 + 55)}" y2="{AXIS + 57}" stroke="#aeb9c9" stroke-width="2"/>')
    o.append(f'<line x1="{_f(b_x0)}" y1="{AXIS - 108}" x2="{_f(b_x0)}" y2="{AXIS - 62}" stroke="#94a3b8" '
             f'stroke-width="1.6" stroke-dasharray="5 4"/>')
    o.append(f'<text x="{_f(b_x0)}" y="{AXIS - 116}" text-anchor="middle" font-size="15" fill="{C_MUTED}">'
             f'{t["change"]}</text>')

    # ---- nuts ----------------------------------------------------------------------
    nut_a = (a_x0 + 100.0, a_x0 + 100.0 + 150.0)
    nut_b = (b_x0 + 100.0, b_x0 + 100.0 + 150.0)
    o.append(nut(nut_a[0], nut_a[1], p1_px, a_x0, D_A, C_A_F, C_A_H, C_A, "nutA"))
    o.append(nut(nut_b[0], nut_b[1], p2_px, b_x0, D_B, C_B_F, C_B_H, C_B, "nutB"))

    # ---- guide rails ----------------------------------------------------------------
    o.append(_hatch_rail(nut_a[0] - 20, nut_a[1] + 20, 282, 298))
    o.append(f'<rect x="{_f(nut_a[0] + 60)}" y="296" width="50" height="16" fill="#d7dee8" stroke="#475569" stroke-width="2"/>')
    o.append(_hatch_rail(nut_b[0] - 20, nut_b[0] + 50, 282, 298))
    o.append(_hatch_rail(nut_b[1] - 40, nut_b[1] + 40, 282, 298))
    o.append(f'<rect x="{_f(nut_b[0] + 50)}" y="296" width="32" height="18" fill="#d7dee8" stroke="#475569" stroke-width="2"/>')
    for gx in (nut_b[0] + 50, nut_b[0] + 82):
        o.append(f'<line x1="{_f(gx)}" y1="290" x2="{_f(gx)}" y2="314" stroke="{C_B}" stroke-width="1.6" stroke-dasharray="4 3"/>')
    o.append(f'<text x="{_f(nut_b[1] + 52)}" y="296" font-size="14" fill="{C_MUTED}">{t["slot1"]}</text>')
    o.append(f'<text x="{_f(nut_b[1] + 52)}" y="316" font-size="14" fill="{C_MUTED}">{t["slot2"]}</text>')

    # ---- thread names ------------------------------------------------------------------
    o.append(f'<text x="{_f((a_x0 + a_x1) / 2)}" y="205" text-anchor="middle" font-size="27" font-weight="700" '
             f'fill="{C_A}">{t["th_a"]}</text>')
    o.append(f'<text x="{_f((b_x0 + b_x1) / 2)}" y="205" text-anchor="middle" font-size="27" font-weight="700" '
             f'fill="{C_B}">{t["th_b"]}</text>')
    o.append(f'<text x="{_f(nut_a[0])}" y="262" font-size="17" font-weight="700" fill="{C_A}">{t["fixed"]}</text>')
    o.append(f'<text x="{_f(nut_b[0])}" y="262" font-size="17" font-weight="700" fill="{C_B}">{t["moving"]}</text>')

    # ---- pitch dimensions ---------------------------------------------------------------
    # which pitch is bigger? (mm pitches: coarse > fine; TPI: coarse TPI < fine TPI)
    crestA = [a_x0 + p1_px * k for k in range(0, 7)]
    crestB = [b_x0 + p2_px * k for k in range(0, 10)]
    x1a, x2a = crestA[4], crestA[5]
    x1b, x2b = crestB[5], crestB[6]
    o.append(_dim_h(x1a, x2a, 545, C_A, AXIS + R_CREST + 6, 554))
    o.append(_dim_h(x1b, x2b, 545, C_B, AXIS + R_CREST + 6, 554))
    unit1 = t["tpi"] if tpi else "mm"
    o.append(f'<text x="{_f((x1a + x2a) / 2)}" y="580" text-anchor="middle" font-size="21" '
             f'font-weight="700" fill="{C_A}">p₁ = {f3(coarse)} {unit1}</text>')
    o.append(f'<text x="{_f((x1b + x2b) / 2)}" y="580" text-anchor="middle" font-size="21" '
             f'font-weight="700" fill="{C_B}">p₂ = {f3(fine)} {unit1}</text>')
    o.append(f'<text x="{_f((x1a + x2a) / 2)}" y="601" text-anchor="middle" font-size="15" '
             f'fill="{C_MUTED}">{t["p1"]}</text>')
    o.append(f'<text x="{_f((x1b + x2b) / 2)}" y="601" text-anchor="middle" font-size="15" '
             f'fill="{C_MUTED}">{t["p1"]}</text>')

    o.append(f'<line x1="60" y1="626" x2="1540" y2="626" stroke="{C_LINE}" stroke-width="2"/>')

    # ---- displacement diagram -----------------------------------------------------------
    # bars on a common scale: bar lengths are proportional to the pitches.
    p1_mm = 1.0 / coarse if tpi else coarse
    p2_mm = 1.0 / fine if tpi else fine
    pe_mm = abs(p1_mm - p2_mm) if tpi else effective
    scale = 170.0 / max(p1_mm, p2_mm)          # px per unit of the larger pitch
    X0 = 520.0
    x_end1 = X0 + p1_mm * scale
    x_end2 = X0 + p2_mm * scale
    x_min, x_max = sorted((x_end2, x_end1))

    o.append(f'<text x="60" y="652" font-size="20" font-weight="700" fill="{C_INK}">{t["after"]}</text>')
    o.append(f'<text x="1540" y="652" text-anchor="end" font-size="16" fill="{C_MUTED}">{t["same"]}</text>')

    rows = [(686, 30), (748, 30), (810, 30)]
    def hbar(xa, xb, yc, h, colour, label):
        """Horizontal arrow bar; label goes inside when it fits, else right."""
        s = []
        if xb < xa:
            xa, xb = xb, xa
        s.append(f'<rect x="{_f(xa)}" y="{_f(yc - h / 2)}" width="{_f(max(2, xb - xa - 12))}" height="{h}" rx="4" '
                 f'fill="{colour}"/>')
        s.append(f'<path d="M {_f(xb - 12)},{_f(yc - h / 2)} L {_f(xb)},{_f(yc)} L {_f(xb - 12)},{_f(yc + h / 2)} Z" '
                 f'fill="{colour}"/>')
        if label:
            tw = len(label) * 10.6            # rough width of the bold 19 px text
            if xb - xa - 12 >= tw + 30:
                s.append(f'<text x="{_f(xb - 21)}" y="{_f(yc + 6.5)}" text-anchor="end" font-size="19" '
                         f'font-weight="700" fill="#ffffff">{label}</text>')
            else:
                s.append(f'<text x="{_f(xb + 10)}" y="{_f(yc + 6.5)}" text-anchor="start" font-size="19" '
                         f'font-weight="700" fill="{colour}">{label}</text>')
        return "\n".join(s)
        return "\n".join(s)

    inch = tpi
    lab1 = (f"{f3(coarse)} TPI = {f3(p1_mm)} in" if inch else f"{f3(p1_mm)} mm")
    lab2 = (f"{f3(fine)} TPI = {f3(p2_mm)} in" if inch else f"{f3(p2_mm)} mm")
    labe = f"{f3(pe_mm)} in" if inch else f"{f3(pe_mm)} mm"
    pe_tpi = (1.0 / pe_mm) if (inch and pe_mm > 0) else None

    o.append(hbar(X0, x_end1, rows[0][0], rows[0][1], C_A, lab1))
    o.append(hbar(X0, x_end2, rows[1][0], rows[1][1], C_B, lab2))
    o.append(hbar(x_min, x_max, rows[2][0], rows[2][1], C_G, ""))

    label_x = 400
    o.append(f'<text x="{label_x}" y="{rows[0][0] + 6}" text-anchor="end" font-size="19" fill="{C_TXT}">'
             f'{t["bar1"]}</text>')
    o.append(f'<text x="{label_x}" y="{rows[1][0] + 6}" text-anchor="end" font-size="19" fill="{C_TXT}">'
             f'{t["bar2"]}</text>')
    o.append(f'<text x="{label_x}" y="{rows[2][0] + 6}" text-anchor="end" font-size="19" font-weight="700" '
             f'fill="{C_G}">{t["bar3"]}</text>')
    o.append(f'<text x="{_f(max(x_end1, x_end2) + 14)}" y="{rows[2][0] + 8}" font-size="24" font-weight="700" '
             f'fill="{C_G}">{labe}</text>')
    o.append(f'<text x="432" y="{rows[1][0] + 8}" text-anchor="middle" font-size="26" '
             f'font-weight="700" fill="{C_MUTED}">−</text>')
    o.append(f'<text x="432" y="{rows[2][0] + 8}" text-anchor="middle" font-size="26" '
             f'font-weight="700" fill="{C_MUTED}">=</text>')

    ratio = max(p1_mm, p2_mm) / pe_mm if pe_mm > 0 else 0
    if ratio >= 1.5:
        o.append(f'<text x="{_f(max(x_end1, x_end2) + 30)}" y="{rows[2][0] - 26}" font-size="17" '
                 f'font-weight="700" fill="{C_G}">{t["finer"].format(x=_fmt(ratio, 3, lang))}</text>')

    for gx in (x_end2, x_end1):
        o.append(f'<line x1="{_f(gx)}" y1="664" x2="{_f(gx)}" y2="842" stroke="#94a3b8" '
                 f'stroke-width="1.6" stroke-dasharray="5 4"/>')

    # ---- result band ------------------------------------------------------------------
    if inch:
        if lang == 'cz':
            band = (f"Efektivn\u00ed stoup\u00e1n\u00ed = 1/TPI\u2081 \u2212 1/TPI\u2082 = "
                    f"1/{f3(coarse)} \u2212 1/{f3(fine)} = {f3(pe_mm)} in/ot (TPI {f3(pe_tpi)})")
        else:
            band = (f"Effective pitch = 1/TPI\u2081 \u2212 1/TPI\u2082 = "
                    f"1/{f3(coarse)} \u2212 1/{f3(fine)} = {f3(pe_mm)} in/turn (TPI {f3(pe_tpi)})")
    else:
        band = t["band1"].format(p1=f3(coarse), p2=f3(fine), pe=f3(effective))

    o.append('<rect x="60" y="862" width="1480" height="76" rx="12" fill="#f0fdf4" stroke="#86efac" stroke-width="2"/>')
    o.append(f'<text x="800" y="896" text-anchor="middle" font-size="25" font-weight="700" fill="#14532d">'
             f'{band}</text>')
    o.append(f'<text x="800" y="924" text-anchor="middle" font-size="17" fill="#3f6212">{t["band2"]}</text>')

    if deviation is not None and precise is False:
        o.append(f'<text x="60" y="955" font-size="15" fill="{C_MUTED}">'
                 f'{t["phase"].format(dev=f3(deviation))}</text>')
        o.append(f'<text x="60" y="972" font-size="15" fill="{C_MUTED}">{t["note"]}</text>')
    else:
        o.append(f'<text x="60" y="972" font-size="15" fill="{C_MUTED}">{t["note"]}</text>')

    o.append("</svg>")
    return "\n".join(o)
