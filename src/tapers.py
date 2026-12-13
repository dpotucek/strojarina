"""Taper reference dimensions and workshop calculations (dimensions in mm)."""

import math


# Large-end diameter and diameter taper ratio from the ISO 296 Morse series.
MORSE_TAPERS = [
    {"name": "MT0", "large_diameter": 9.045, "ratio_denominator": 19.212},
    {"name": "MT1", "large_diameter": 12.065, "ratio_denominator": 20.047},
    {"name": "MT2", "large_diameter": 17.780, "ratio_denominator": 20.020},
    {"name": "MT3", "large_diameter": 23.825, "ratio_denominator": 19.922},
    {"name": "MT4", "large_diameter": 31.267, "ratio_denominator": 19.254},
    {"name": "MT5", "large_diameter": 44.399, "ratio_denominator": 19.002},
    {"name": "MT6", "large_diameter": 63.348, "ratio_denominator": 19.180},
]

# Basic ISO 7:24 taper sizes. The diameter is specified at the gauge line.
ISO_TAPERS = [
    {"name": "ISO 30", "gauge_diameter": 31.750, "ratio_numerator": 7, "ratio_denominator": 24},
    {"name": "ISO 40", "gauge_diameter": 44.450, "ratio_numerator": 7, "ratio_denominator": 24},
    {"name": "ISO 50", "gauge_diameter": 69.850, "ratio_numerator": 7, "ratio_denominator": 24},
]


def ratio_to_angle(denominator, numerator=1):
    """Convert a diameter taper ratio numerator:denominator to cone angles."""
    denominator = _positive(denominator, "ratio denominator")
    numerator = _positive(numerator, "ratio numerator")
    half_angle = math.degrees(math.atan(numerator / (2 * denominator)))
    return {
        "ratio_numerator": numerator,
        "ratio_denominator": denominator,
        "half_angle_deg": half_angle,
        "included_angle_deg": 2 * half_angle,
    }


def angle_to_ratio(included_angle_deg):
    """Convert an included cone angle in degrees to diameter ratio 1:n."""
    angle = _positive(included_angle_deg, "included angle")
    if angle >= 180:
        raise ValueError("Included angle must be less than 180 degrees")
    half_angle = math.radians(angle / 2)
    denominator = 1 / (2 * math.tan(half_angle))
    return {
        "included_angle_deg": angle,
        "half_angle_deg": angle / 2,
        "ratio_numerator": 1,
        "ratio_denominator": denominator,
    }


def calculate_taper(large_diameter, small_diameter, taper_length, work_length):
    """Calculate taper ratio, angles, tailstock offset and inspection diameters."""
    large = _positive(large_diameter, "large diameter")
    small = _positive(small_diameter, "small diameter")
    length = _positive(taper_length, "taper length")
    between_centers = _positive(work_length, "work length")
    if large <= small:
        raise ValueError("Large diameter must be greater than small diameter")

    diameter_difference = large - small
    denominator = length / diameter_difference
    half_angle = math.atan(diameter_difference / (2 * length))
    checkpoints = [
        {
            "distance": length * fraction,
            "diameter": large - diameter_difference * fraction,
        }
        for fraction in (0.25, 0.5, 0.75)
    ]
    return {
        "diameter_difference": diameter_difference,
        "ratio_denominator": denominator,
        "half_angle_deg": math.degrees(half_angle),
        "included_angle_deg": math.degrees(2 * half_angle),
        "tailstock_offset": between_centers * math.tan(half_angle),
        "top_slide_angle_deg": math.degrees(half_angle),
        "checkpoints": checkpoints,
    }


def _positive(value, name):
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{name} must be a number")
    if not math.isfinite(number) or number <= 0:
        raise ValueError(f"{name} must be positive and finite")
    return number


# UI labels per language for the tapers page.
TAPER_LABELS = {
    "cs": {
        "title": "Kužely",
        "description": "Výpočet kuželovitosti, úhlu, posuvu koníku, nastavení horních saní a kontrolních průměrů. Rozměry tabulek jsou v mm.",
        "large_diameter": "Velký průměr D (mm)",
        "small_diameter": "Malý průměr d (mm)",
        "taper_length": "Délka kužele l (mm)",
        "work_length": "Délka obrobku mezi hroty (mm)",
        "calculate": "Vypočítat kužel",
        "ratio": "Kuželovitost (poměr průměrů 1:n)",
        "included_angle": "Vrcholový úhel kužele (°)",
        "half_angle": "Poloviční úhel kužele (°)",
        "diameter_difference": "Rozdíl průměrů D − d (mm)",
        "tailstock_offset": "Posuv koníku (mm)",
        "top_slide_angle": "Nastavení horních saní od osy (°)",
        "check_dimensions": "Kontrolní rozměry",
        "distance": "Vzdálenost od velkého konce (mm)",
        "check_diameter": "Kontrolní průměr (mm)",
        "ratio_converter": "Převod poměru a úhlu",
        "ratio_numerator": "Čitatel poměru",
        "ratio_denominator": "Jmenovatel poměru",
        "convert_ratio": "Převést poměr na úhel",
        "convert_angle": "Převést úhel na poměr",
        "morse_table": "Morse kužely MT0–MT6 (ISO 296)",
        "iso_table": "Kužely ISO 30, ISO 40 a ISO 50 (7:24)",
        "taper_size": "Označení",
        "large_end": "Velký průměr (mm)",
        "diameter_change": "Změna průměru na délce 100 mm (mm)",
        "reference_diameter": "Průměr 24 mm od roviny měrky (mm)",
        "cone_ratio": "Poměr",
        "reference_angle": "Vrcholový úhel (°)",
        "angle": "Úhel",
        "reference_note": "Morse: průměr A, poměr a úhel na stranu dle ISO 296. ISO: jmenovitý průměr v rovině měrky; druhý průměr je odvozen 24 mm směrem ke špičce z poměru 7:24. Ověřte podle konkrétní normy a provedení držáku.",
        "calculation_note": "Posuv koníku předpokládá soustružení mezi hroty; délka obrobku je vzdálenost mezi hroty. Horní saně se nastavují na poloviční úhel.",
        "required": "Zadejte všechny rozměry jako kladná čísla.",
        "error": "Výpočet se nepodařil. Zkontrolujte zadané hodnoty.",
        "back": "Zpět na hlavní stránku",
        "result": "Výsledek",
        "ratio_result": "Poměr",
    },
    "en": {
        "title": "Tapers",
        "description": "Calculate taper ratio, angle, tailstock offset, compound-slide setting and inspection diameters. Table dimensions are in mm.",
        "large_diameter": "Large diameter D (mm)",
        "small_diameter": "Small diameter d (mm)",
        "taper_length": "Taper length l (mm)",
        "work_length": "Workpiece length between centers (mm)",
        "calculate": "Calculate taper",
        "ratio": "Taper (diameter ratio 1:n)",
        "included_angle": "Included cone angle (°)",
        "half_angle": "Half angle (°)",
        "diameter_difference": "Diameter difference D − d (mm)",
        "tailstock_offset": "Tailstock offset (mm)",
        "top_slide_angle": "Compound-slide setting from axis (°)",
        "check_dimensions": "Inspection dimensions",
        "distance": "Distance from large end (mm)",
        "check_diameter": "Inspection diameter (mm)",
        "ratio_converter": "Ratio and angle conversion",
        "ratio_numerator": "Ratio numerator",
        "ratio_denominator": "Ratio denominator",
        "convert_ratio": "Convert ratio to angle",
        "convert_angle": "Convert angle to ratio",
        "morse_table": "Morse tapers MT0–MT6 (ISO 296)",
        "iso_table": "ISO 30, ISO 40 and ISO 50 tapers (7:24)",
        "taper_size": "Designation",
        "large_end": "Large-end diameter (mm)",
        "diameter_change": "Diameter change per 100 mm length (mm)",
        "reference_diameter": "Diameter 24 mm from gauge line (mm)",
        "cone_ratio": "Diameter taper",
        "reference_angle": "Half-angle / included angle (°)",
        "angle": "Angle",
        "reference_note": "Morse: diameter A, taper ratio and half-angle per ISO 296. ISO: nominal diameter at gauge line; second diameter is derived 24 mm toward the nose using the 7:24 ratio. Check the applicable standard and holder design.",
        "calculation_note": "Tailstock offset assumes turning between centers; workpiece length is the distance between centers. Set the compound slide to the half-angle.",
        "required": "Enter all dimensions as positive numbers.",
        "error": "Calculation failed. Check the entered values.",
        "back": "Back to main menu",
        "result": "Result",
        "ratio_result": "Ratio",
    },
}


def taper_static_data():
    """Precompute Morse taper angles and the ISO 7:24 angle once per process."""
    morse_angles = [
        ratio_to_angle(taper["ratio_denominator"]) for taper in MORSE_TAPERS
    ]
    return morse_angles, ratio_to_angle(24 / 7)
