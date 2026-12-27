#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Thread ordering shared by every place the app lists threads.

Order: metric threads first (M...), then imperial (their names carry an
inch-based diameter or an imperial standard suffix - UNC, BSF, Whitworth,
BA, Model Engineer, ...), then everything else (Thury, Holtzapffel...).
Inside each group the threads sort by major diameter, then by name.
"""
import re

# Imperial threads carry an inch diameter (4-40 UNC, 1/4-20 BSW, 1 1/8-7)
# or a suffix of an inch-based standard. THURY/HOLTZ are excluded even
# though some of their names start with a digit. BOM-code names that end
# bare after an inch figure ("1 1/8", "1 3/4") are the plain fractional
# imperial sizes.
_IMPERIAL_SUFFIX = re.compile(
    r"(UNC|UNF|UNEF|UN\b|BS[WF]?|BA\b|CEI|WHIT(?:WORTH)?|W\.INS|WINS|"
    r"GAS|BSP|WPIPE|ADM|BRASS|Model Engineer|ME\b|PROG|SPARK|CYCLE)",
    re.IGNORECASE,
)
_THURY_HOLTZ = re.compile(r"THURY|HOLTZ", re.IGNORECASE)


def _is_imperial_name(name):
    """Imperial = inch diameter naming or an inch standard suffix,
    minus the lathe-thread families (Thury, Holtzapffel)."""
    if not name:
        return False
    if _THURY_HOLTZ.search(name):
        return False
    if _IMPERIAL_SUFFIX.search(name):
        return True
    # 4-40 UNC, 1/4 UNC, 1 1/8-7, 12MM SPARK ... -> an inch figure up front;
    # a slash or space in the figure (fraction, mixed fraction) is imperial
    # even without a suffix, a bare integer stays 'other' (Waltham 23, ...)
    head = re.match(r"^[\d./ ]*[\d/]", name)
    if not head:
        return False
    figure = head.group(0).strip()
    return "/" in figure or "." in figure or " " in figure


def thread_rank(name):
    """0 = metric, 1 = imperial, 2 = other."""
    if not name:
        return 2
    if name[0] == 'M':
        return 0
    if _is_imperial_name(name):
        return 1
    return 2


def sort_key(thread_like):
    """Sort key accepting Thread objects or dicts with 'name' (+ optional
    'diameter_mm'). Metric first, then imperial, then others; each group
    ordered by major diameter, then name."""
    if isinstance(thread_like, dict):
        name = thread_like.get('name') or ''
        dia = thread_like.get('diameter_mm') or 0
    else:
        name = getattr(thread_like, 'name', '') or ''
        dia = getattr(thread_like, 'diaMM', 0) or 0
    return (thread_rank(name), dia, name)


def sorted_threads(items):
    """Return a new list sorted with sort_key."""
    return sorted(items, key=sort_key)
