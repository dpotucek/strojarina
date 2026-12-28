#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Reamer allowance (přídavek na vystružování) for metric holes.

A reamed hole is pre-drilled under its nominal size and finished by the
reamer.  For the ISO H-hole system (lower deviation zero) the finished
hole may be anywhere from the nominal diameter D up to D + T, where T is
the upper deviation of the tolerance class (ISO 286-2, e.g. H7).

    upper limit        = D + T
    midpoint target    = D + T / 2
    pre-drill          = D - A            (A = diametral stock allowance)
    material to remove = A + T / 2

The stock allowance A depends on diameter, material and reamer type;
the table gives the common shop range (0.1 - 0.3 mm on diameter for
small holes, up to 0.4 - 0.6 mm above 50 mm) and the middle of that
range is used for the recommended pre-drill diameter.

Sources: ISO 286-2 hole tolerances (H6..H9); allowance ranges cross
checked with Sandvik Coromant reaming guidance, Czech school texts
("přídavek na vystružování 0,2-0,25 mm") and the FIRGELLI reamer size
calculator formulas.
"""

# ISO 286-2 upper deviations for hole tolerances H6..H9 in micrometres:
# (upper size limit mm, H6, H7, H8, H9)
ISO_HOLE_RANGES = (
    (3, 6, 10, 14, 25),
    (6, 8, 12, 18, 30),
    (10, 9, 15, 22, 36),
    (18, 11, 18, 27, 43),
    (30, 13, 21, 33, 52),
    (50, 16, 25, 39, 62),
    (80, 19, 30, 46, 74),
    (120, 22, 35, 54, 87),
    (180, 25, 40, 63, 100),
    (250, 29, 46, 72, 115),
    (315, 32, 52, 81, 130),
    (400, 36, 57, 89, 140),
    (500, 40, 63, 97, 155),
)

GRADES = ('H6', 'H7', 'H8', 'H9')

# Diametral stock allowance A (mm): (upper size limit mm, min, max)
ALLOWANCE_RANGES = (
    (1.5, 0.05, 0.10),
    (3, 0.08, 0.12),
    (6, 0.10, 0.20),
    (10, 0.15, 0.25),
    (18, 0.20, 0.25),
    (30, 0.20, 0.30),
    (50, 0.25, 0.35),
    (80, 0.30, 0.40),
    (120, 0.40, 0.50),
    (200, 0.40, 0.60),
)

# Nominal hole sizes listed in the table: whole millimetres with the two
# common half-millimetre reamer sizes 2.5 and 3.5; dense below 25 mm,
# coarser above, ending at 50 mm.
REAMER_SIZES = (1.0, 2.0, 2.5, 3.0, 3.5) + tuple(range(4, 26)) + (
    28.0, 30.0, 32.0, 35.0, 40.0, 45.0, 50.0)


def hole_tolerance(diameter, grade='H7'):
    """ISO 286-2 upper deviation of an H-hole in mm (lower deviation is 0)."""
    if grade not in GRADES:
        raise ValueError(f"Unknown tolerance class: {grade}")
    if diameter <= 0:
        raise ValueError("Průměr díry musí být větší než 0")
    if diameter > ISO_HOLE_RANGES[-1][0]:
        raise ValueError("Průměr nad 500 mm tabulka neobsahuje")
    index = GRADES.index(grade) + 1
    for upper, *tolerances in ISO_HOLE_RANGES:
        if diameter <= upper:
            return tolerances[index - 1] / 1000.0
    raise ValueError("Průměr mimo rozsah tabulky")


def allowance_range(diameter):
    """Common diametral stock allowance range (min, max) in mm for a diameter."""
    if diameter <= 0:
        raise ValueError("Průměr díry musí být větší než 0")
    for upper, low, high in ALLOWANCE_RANGES:
        if diameter <= upper:
            return low, high
    return ALLOWANCE_RANGES[-1][1], ALLOWANCE_RANGES[-1][2]


def calculate(diameter, grade='H7'):
    """Full allowance calculation for a hole of nominal diameter and class."""
    tolerance = hole_tolerance(diameter, grade)
    low, high = allowance_range(diameter)
    allowance = (low + high) / 2.0
    return {
        'diameter': diameter,
        'grade': grade,
        'tolerance': tolerance,
        'upper_limit': diameter + tolerance,
        'midpoint': diameter + tolerance / 2.0,
        'allowance_min': low,
        'allowance_max': high,
        'allowance': allowance,
        'pre_drill': diameter - allowance,
        'pre_drill_min': diameter - high,
        'pre_drill_max': diameter - low,
        'increase': allowance + tolerance / 2.0,
    }


def reamer_table():
    """Rows for the table page: nominal size, H6..H9 and the allowance."""
    rows = []
    for size in REAMER_SIZES:
        low, high = allowance_range(size)
        allowance = (low + high) / 2.0
        rows.append({
            'size': size,
            'h6': hole_tolerance(size, 'H6'),
            'h7': hole_tolerance(size, 'H7'),
            'h8': hole_tolerance(size, 'H8'),
            'h9': hole_tolerance(size, 'H9'),
            'allowance_min': low,
            'allowance_max': high,
            'allowance': allowance,
            'pre_drill': size - allowance,
        })
    return rows
