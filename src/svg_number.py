#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Number formatting shared by the SVG schematics.

Values are rounded to a number of significant digits (the same way the
calculation modules round) and printed with the decimal separator of the
language: comma for Czech, point for English.
"""
import math


def fmt(v, digits, lang):
    """Round to `digits` significant digits, locale decimal separator."""
    if v == 0:
        return "0"
    d = max(digits - int(math.floor(math.log10(abs(v)))) - 1, 0)
    s = f"{round(v, d):.{d}f}"
    if "." in s:                       # strip only fractional zeros: 110 must not become 11
        s = s.rstrip("0").rstrip(".")
    if s in ("-0", ""):
        s = "0"
    return s.replace(".", "," if lang == "cz" else ".")
