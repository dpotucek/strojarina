#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Web GUI pro výpočty dělicí hlavy
"""

from flask import Flask, render_template, request, jsonify, send_from_directory
import logging
from functools import lru_cache
from deleni import DeliciHlava
from differentialThread import DifferentialThread
from DivisionPlatePlain import calculate_disks_radius
from findThread import ThreadPool
from knurling import count_crest_num4_dia
from plochyNaHrideli import PlochyNaHrideli
from pulleys import calculate2_pulleys, find_driven_diameter
from sineBar import calculate_link_sine_bar, calculate_contact_sine_bar
from tappingDrills import MetricThread
from triangles import RightTriangle, CommonTriangle, PrecisionSettings
from daptools.redeni import dilution, mixing
from cutting_conditions import (
    DEFAULT_MACHINE_SPEEDS, MATERIALS, OPERATIONS, TOOLS,
    calculate_conditions, get_recommendations,
)
from tapers import MORSE_TAPERS, ISO_TAPERS, angle_to_ratio, calculate_taper, ratio_to_angle
from hardness_conversion import (
    METAL_REFERENCE_MATERIALS,
    convert_hardness,
)
from dilution_tables import (
    DILUTION_VOLUMES_ML,
    DILUTION_WATER_TABLE,
    MIXING_COMPONENTS_TABLE,
    MIXING_VOLUMES_L,
)
import math
import os
import re
from fractions import Fraction

# Thread pitch constants for performance
STOUPANI_MM = [0.4, 0.45, 0.5, 0.6, 0.7, 0.75, 0.8, 1.0, 1.25, 1.5, 1.75, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0]
STOUPANI_TPI = [4, 4.5, 5, 5.5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16, 18, 20, 24, 28, 32, 36, 40, 44, 48, 56, 64, 72, 80]

def parse_numeric(value):
    """Parse a decimal or fractional number entered in the web UI."""
    if isinstance(value, bool):
        raise ValueError("boolean is not a number")
    if isinstance(value, (int, float)):
        result = float(value)
    else:
        text = str(value).strip().replace(',', '.').replace('⁄', '/')
        if not text:
            raise ValueError("empty value")
        match = re.fullmatch(
            r'([+-]?(?:\d+(?:\.\d*)?|\.\d+))(?:\s+|-)(\d+/\d+)', text
        )
        if match:
            numerator, denominator = match.group(2).split('/')
            if denominator == '0':
                raise ValueError("fraction denominator cannot be zero")
            result = float(match.group(1)) + float(Fraction(int(numerator), int(denominator)))
        elif re.fullmatch(r'[+-]?\d+/\d+', text):
            numerator, denominator = text.split('/')
            if denominator == '0':
                raise ValueError("fraction denominator cannot be zero")
            result = float(Fraction(int(numerator), int(denominator)))
        else:
            result = float(text)
    if not math.isfinite(result):
        raise ValueError("value must be finite")
    return result


def safe_float(value, param_name):
    """Safely convert a decimal or fraction to float with validation."""
    if value is None:
        raise ValueError(f"Missing required parameter: {param_name}")
    try:
        return parse_numeric(value)
    except (ValueError, TypeError, ZeroDivisionError):
        raise ValueError(f"Invalid numeric value for {param_name}: {value}")

def safe_int(value, param_name):
    """Safely convert value to int with validation"""
    if value is None:
        raise ValueError(f"Missing required parameter: {param_name}")
    try:
        return int(value)
    except (ValueError, TypeError):
        raise ValueError(f"Invalid integer value for {param_name}: {value}")

app = Flask(__name__)

logger = logging.getLogger(__name__)

# Generic message for unexpected failures - never leak internals to the client.
_GENERIC_ERROR = 'Internal calculation error. Check server logs for details.'


def api_error_response(error):
    """Map an exception to an API error payload and HTTP code.

    ValueError/TypeError/ZeroDivisionError are treated as bad input (400);
    anything else is logged server-side and masked with a generic message (500).
    """
    if isinstance(error, (ValueError, TypeError, ZeroDivisionError)):
        return jsonify({'success': False, 'error': str(error)}), 400
    logger.exception('Unhandled API error: %s', error)
    return jsonify({'success': False, 'error': _GENERIC_ERROR}), 500


@app.route('/static/data/<path:filename>')
def serve_data_files(filename):
    """Serve files from data directory"""
    return send_from_directory('../data', filename)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/deleni')
def deleni():
    return render_template('deleni.html')

@app.route('/differential')
def differential():
    return render_template('differential.html')

@app.route('/division-plate')
def division_plate():
    return render_template('division_plate.html')

@app.route('/find-thread')
def find_thread():
    return render_template('find_thread.html')

@app.route('/knurling')
def knurling():
    return render_template('knurling.html')

@app.route('/shaft-surfaces')
def shaft_surfaces():
    return render_template('shaft_surfaces.html')

@app.route('/en')
def index_en():
    return render_template('index_en.html')

@app.route('/en/dividing-head')
def dividing_head_en():
    return render_template('deleni_en.html')

@app.route('/en/differential-thread')
def differential_thread_en():
    return render_template('differential_en.html')

@app.route('/en/division-plate')
def division_plate_en():
    return render_template('division_plate_en.html')

@app.route('/en/find-thread')
def find_thread_en():
    return render_template('find_thread_en.html')

@app.route('/en/knurling')
def knurling_en():
    return render_template('knurling_en.html')

@app.route('/en/shaft-surfaces')
def shaft_surfaces_en():
    return render_template('shaft_surfaces_en.html')

@app.route('/material-bending')
def material_bending():
    return render_template('material_bending.html')

@app.route('/en/material-bending')
def material_bending_en():
    return render_template('material_bending_en.html')


@app.route('/hardness')
def hardness():
    return render_template(
        'hardness.html',
        metal_materials=METAL_REFERENCE_MATERIALS,
    )


@app.route('/en/hardness')
def hardness_en():
    return render_template(
        'hardness_en.html',
        metal_materials=METAL_REFERENCE_MATERIALS,
    )

@app.route('/pulleys')
def pulleys():
    return render_template('pulleys.html')

@app.route('/en/pulleys')
def pulleys_en():
    return render_template('pulleys_en.html')

@app.route('/sine-bar')
def sine_bar():
    return render_template('sine_bar.html')

@app.route('/en/sine-bar')
def sine_bar_en():
    return render_template('sine_bar_en.html')

@app.route('/tapping-drills')
def tapping_drills():
    return render_template('tapping_drills.html', **get_tapping_drill_page_data())

@app.route('/en/tapping-drills')
def tapping_drills_en():
    return render_template('tapping_drills_en.html', **get_tapping_drill_page_data())


def _thread_pool():
    """Singleton ThreadPool - parses FINDTHRD.DAT once per process."""
    return _thread_pool_cached()


@lru_cache(maxsize=1)
def _thread_pool_cached():
    return ThreadPool()


@lru_cache(maxsize=1)
def get_tapping_drill_page_data():
    pool = _thread_pool()
    threads = []
    for thread_id, thread in enumerate(pool.threadBin):
        diameter = thread.diaMM
        pitch = thread.pitchMM
        if (not isinstance(diameter, (int, float)) or not isinstance(pitch, (int, float))
                or not math.isfinite(diameter) or not math.isfinite(pitch)
                or diameter <= 0 or pitch <= 0):
            continue
        if thread.is_metric() and 'HOLTZ' in thread.name:
            continue
        threads.append({
            'id': thread_id,
            'name': thread.name,
            'diameter_mm': diameter,
            'pitch_mm': pitch,
            'core_mm': thread.coreMM,
            'is_metric': thread.is_metric(),
        })

    metric_threads = sorted(
        (thread for thread in threads if thread['is_metric']),
        key=lambda thread: (thread['diameter_mm'], thread['pitch_mm'], thread['name']),
    )
    strength_values = MetricThread.sily
    metric_drill_table = []
    for thread in metric_threads:
        metric_drill_table.append({
            **thread,
            'drills': [
                f"{MetricThread.countTapDrillSingle(thread['diameter_mm'], thread['pitch_mm'], strength):.2f}"
                for strength in strength_values
            ],
        })
    return {
        'metric_threads': metric_threads,
        'inch_threads': [thread for thread in threads if not thread['is_metric']],
        'strength_values': strength_values,
        'metric_drill_table': metric_drill_table,
    }

_CUTTING_LABELS = {
    "cs": {
        "title": "Řezné podmínky",
        "description": "Orientační doporučení řezné rychlosti a posuvu podle materiálu, nástroje a operace. Hodnoty upravte podle výrobce nástroje, tuhosti stroje a upnutí.",
        "material": "Materiál obrobku", "tool": "Materiál nástroje", "operation": "Operace",
        "diameter": "Průměr nástroje / obrobku (mm)", "cutting_speed": "Řezná rychlost Vc (m/min)",
        "feed": "Posuv", "teeth": "Počet zubů frézy",
        "machine_speeds": "Dostupné otáčky stroje (ot/min, oddělené čárkou)",
        "calculate": "Vypočítat", "reference": "Tabulka doporučených rychlostí a posuvů",
        "speed": "Řezná rychlost Vc (m/min)", "feed_range": "Doporučený posuv",
        "ideal_rpm": "Teoretické otáčky", "selected_rpm": "Doporučené dostupné otáčky",
        "actual_speed": "Skutečná řezná rychlost", "feed_rate": "Posuv za minutu",
        "machine_list": "Dostupné otáčky pod cílovou hodnotou",
        "no_safe_rpm": "Žádné zadané otáčky nejsou nižší než vypočtené. Zvyšte otáčky stroje nebo snižte řeznou rychlost.",
        "warning": "Jde o orientační výchozí hodnoty, nikoli záruku. Ověřte doporučení výrobce nástroje a bezpečné limity stroje.",
        "initial": "Zadejte parametry a klikněte na Vypočítat.", "back": "Zpět na hlavní stránku",
        "result": "Výsledek výpočtu", "empty": "Nejsou dostupná žádná doporučení.",
        "validation": "Zkontrolujte zadané hodnoty.",
    },
    "en": {
        "title": "Cutting Conditions",
        "description": "Indicative cutting speed and feed recommendations by workpiece material, tool and operation. Adjust for tool-maker data, machine rigidity and workholding.",
        "material": "Workpiece material", "tool": "Tool material", "operation": "Operation",
        "diameter": "Tool / workpiece diameter (mm)", "cutting_speed": "Cutting speed Vc (m/min)",
        "feed": "Feed", "teeth": "Number of milling teeth",
        "machine_speeds": "Available machine speeds (rpm, comma-separated)",
        "calculate": "Calculate", "reference": "Recommended cutting speeds and feeds",
        "speed": "Cutting speed Vc (m/min)", "feed_range": "Recommended feed",
        "ideal_rpm": "Theoretical spindle speed", "selected_rpm": "Recommended available spindle speed",
        "actual_speed": "Actual cutting speed", "feed_rate": "Feed rate",
        "machine_list": "Available speeds at or below target",
        "no_safe_rpm": "None of the entered machine speeds is below the calculated target. Increase the available speeds or reduce cutting speed.",
        "warning": "These are indicative starting values, not guarantees. Check tool-maker recommendations and safe machine limits.",
        "initial": "Enter the parameters and click Calculate.", "back": "Back to main menu",
        "result": "Calculation result", "empty": "No recommendations are available.",
        "validation": "Check the entered values.",
    },
}

@app.route('/cutting-conditions')
def cutting_conditions():
    return render_template('cutting_conditions.html', lang='cs', labels=_CUTTING_LABELS['cs'],
                           materials=MATERIALS, tools=TOOLS, operations=OPERATIONS,
                           defaults=DEFAULT_MACHINE_SPEEDS)

@app.route('/en/cutting-conditions')
def cutting_conditions_en():
    return render_template('cutting_conditions.html', lang='en', labels=_CUTTING_LABELS['en'],
                           materials=MATERIALS, tools=TOOLS, operations=OPERATIONS,
                           defaults=DEFAULT_MACHINE_SPEEDS)

_TAPER_LABELS = {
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

@lru_cache(maxsize=1)
def _taper_static_data():
    """Precompute Morse taper angles and the ISO 7:24 angle once per process."""
    morse_angles = [
        ratio_to_angle(taper["ratio_denominator"]) for taper in MORSE_TAPERS
    ]
    return morse_angles, ratio_to_angle(24 / 7)


def _taper_page(language):
    morse_angles, iso_angle = _taper_static_data()
    return render_template(
        'tapers.html',
        lang=language,
        labels=_TAPER_LABELS[language],
        morse_tapers=MORSE_TAPERS,
        taper_angles=morse_angles,
        iso_tapers=ISO_TAPERS,
        iso_angle=iso_angle,
    )

@app.route('/tapers')
def tapers():
    return _taper_page('cs')

@app.route('/en/tapers')
def tapers_en():
    return _taper_page('en')

@app.route('/triangles')
def triangles():
    return render_template('triangles.html')

@app.route('/en/triangles')
def triangles_en():
    return render_template('triangles_en.html')

@app.route('/redeni')
def redeni():
    return render_template(
        'redeni.html',
        dilution_volumes_ml=DILUTION_VOLUMES_ML,
        dilution_water_table=DILUTION_WATER_TABLE,
        mixing_volumes_l=MIXING_VOLUMES_L,
        mixing_components_table=MIXING_COMPONENTS_TABLE,
    )

@app.route('/en/solution-dilution')
def solution_dilution_en():
    return render_template(
        'redeni_en.html',
        dilution_volumes_ml=DILUTION_VOLUMES_ML,
        dilution_water_table=DILUTION_WATER_TABLE,
        mixing_volumes_l=MIXING_VOLUMES_L,
        mixing_components_table=MIXING_COMPONENTS_TABLE,
    )

@app.route('/api/pocty', methods=['POST'])
def vypocitat_pocty():
    data = request.get_json(silent=True) or {}
    try:
        ratio = safe_int(data.get('ratio', 40), 'ratio')
        ratio_table = safe_int(data.get('ratio_table', 120), 'ratio_table')
        pocet_der = safe_int(data.get('pocet_der'), 'pocet_der')

        hlava = DeliciHlava(ratio, ratio_table)
        deleni = hlava.prozkoumej_deleni(pocet_der)
        max_deleni = pocet_der * ratio
    except Exception as e:
        return api_error_response(e)

    return jsonify({
        'pocet_der': pocet_der,
        'max_deleni': max_deleni,
        'deleni': list(deleni),
        'celkem': len(deleni)
    })

@app.route('/api/deleni', methods=['POST'])
def vypocitat_deleni():
    data = request.get_json(silent=True) or {}
    try:
        ratio = safe_int(data.get('ratio', 40), 'ratio')
        ratio_table = safe_int(data.get('ratio_table', 120), 'ratio_table')
        deleni = safe_int(data.get('deleni'), 'deleni')
        use_table = data.get('use_table', False)

        hlava = DeliciHlava(ratio, ratio_table)
        pocet_der = hlava.vypocti_pocet_der(deleni, use_table)

        result = {
            'deleni': deleni,
            'ratio': ratio,
            'ratio_table': ratio_table,
            'pocet_der': pocet_der,
            'success': pocet_der > 0,
            'use_table': use_table
        }

        if pocet_der > 0:
            result['nasobky'] = [pocet_der * i for i in range(1, 6)]
    except Exception as e:
        return api_error_response(e)

    return jsonify(result)

@app.route('/api/options')
def get_options():
    hlava = DeliciHlava()
    return jsonify({
        'diry': list(hlava.diry),
        'diry2': list(hlava.diry2)
    })

@app.route('/api/differential', methods=['POST'])
def calculate_differential():
    data = request.get_json(silent=True) or {}
    try:
        pozadovane_stoupani = safe_float(data.get('pozadovane_stoupani'), 'pozadovane_stoupani')
        jednotky = data.get('jednotky', 'mm')

        # Kontrola, zda je požadované stoupání přímo dostupné
        dostupne_hodnoty = STOUPANI_MM if jednotky == 'mm' else STOUPANI_TPI
        if pozadovane_stoupani in dostupne_hodnoty:
            return jsonify({
                'success': False,
                'error': f'Stoupání {pozadovane_stoupani} {jednotky} je přímo dostupné - nepotřebujete diferenciální závit!'
            })

        dt = DifferentialThread()

        kombinace = dt.vyzkousej_kombinace(pozadovane_stoupani, STOUPANI_TPI, STOUPANI_MM, jednotky)
        
        if kombinace:
            result = {
                'success': True,
                'pozadovane_stoupani': pozadovane_stoupani,
                'jednotky': jednotky,
                'hruby_zavit': kombinace[0],
                'jemny_zavit': kombinace[1],
                'efektivni_stoupani': kombinace[2],
                'odchylka': abs(pozadovane_stoupani - kombinace[2])
            }
        else:
            result = {
                'success': False,
                'error': 'Nelze najít vhodnou kombinaci'
            }
    except Exception as e:
        return api_error_response(e)
    return jsonify(result)

@app.route('/api/division-plate', methods=['POST'])
def calculate_division_plate():
    data = request.get_json(silent=True) or {}
    try:
        divisions = safe_int(data.get('divisions'), 'divisions')
        diameter = safe_float(data.get('diameter'), 'diameter')
        small_disk_radius = calculate_disks_radius(divisions, diameter)
        small_disk_diameter = small_disk_radius * 2
        
        result = {
            'success': True,
            'divisions': divisions,
            'diameter': diameter,
            'small_disk_radius': round(small_disk_radius, 4),
            'small_disk_diameter': round(small_disk_diameter, 4)
        }
    except Exception as e:
        return api_error_response(e)
    return jsonify(result)

@app.route('/api/find-thread', methods=['POST'])
def find_thread_api():
    data = request.get_json(silent=True) or {}
    try:
        value = safe_float(data.get('value'), 'value')
        units = data.get('units', 'mm')
        criterion = data.get('criterion', 'diameter')

        thread_pool = _thread_pool()
        results = thread_pool.search_threads(value, units, criterion)
        
        threads_data = []
        for thread in results:
            threads_data.append({
                'name': thread.name,
                'diameter_mm': thread.diaMM if thread.diaMM != 'N/A' else None,
                'diameter_in': thread.diaInch if thread.diaInch != 'N/A' else None,
                'pitch_mm': thread.pitchMM if thread.pitchMM != 'N/A' else None,
                'pitch_tpi': thread.pitchTPI if thread.pitchTPI != 'N/A' else None
            })
        
        result = {
            'success': True,
            'value': value,
            'units': units,
            'criterion': criterion,
            'threads': threads_data,
            'count': len(threads_data)
        }
    except Exception as e:
        return api_error_response(e)
    return jsonify(result)

@app.route('/api/knurling', methods=['POST'])
def calculate_knurling():
    data = request.get_json(silent=True) or {}
    try:
        pitch = safe_float(data.get('pitch'), 'pitch')
        diameter = safe_float(data.get('diameter'), 'diameter')
        crest_count, required_circumference, ideal_diameter = count_crest_num4_dia(pitch, diameter)
        
        result = {
            'success': True,
            'pitch': pitch,
            'diameter': diameter,
            'crest_count': crest_count,
            'required_circumference': round(required_circumference, 3),
            'ideal_diameter': round(ideal_diameter, 2),
            'diameter_difference': round(ideal_diameter - diameter, 2)
        }
    except Exception as e:
        return api_error_response(e)
    return jsonify(result)

@app.route('/api/shaft-surfaces', methods=['POST'])
def calculate_shaft_surfaces():
    data = request.get_json(silent=True) or {}
    try:
        calculation_type = data.get('type')  # 'flat' or 'square'
        diameter = safe_float(data.get('diameter'), 'diameter')
        pnh = PlochyNaHrideli()
        
        if calculation_type == 'square':
            depth, edge_length = pnh.hloubka_ctverce(diameter)
            result = {
                'success': True,
                'type': 'square',
                'diameter': diameter,
                'depth': round(depth, 2),
                'edge_length': round(edge_length, 2)
            }
        elif calculation_type == 'square_custom':
            edge_length = safe_float(data.get('edge_length'), 'edge_length')
            depth = pnh.hloubka_ctverce_custom(diameter, edge_length)
            result = {
                'success': True,
                'type': 'square_custom',
                'diameter': diameter,
                'edge_length': edge_length,
                'depth': round(depth, 2)
            }
        else:  # flat surface
            width = safe_float(data.get('width'), 'width')
            depth = pnh.hloubka_plosky(diameter, width)
            result = {
                'success': True,
                'type': 'flat',
                'diameter': diameter,
                'width': width,
                'depth': round(depth, 2)
            }
    except Exception as e:
        return api_error_response(e)
    return jsonify(result)

@app.route('/api/material-bending', methods=['POST'])
def calculate_material_bending():
    data = request.get_json(silent=True) or {}
    try:
        thickness = safe_float(data.get('thickness'), 'thickness')  # mm
        radius = safe_float(data.get('radius'), 'radius')        # mm
        angle = safe_float(data.get('angle'), 'angle')          # degrees

        # Convert to inches for calculation (as in original)
        thickness_in = thickness / 25.4
        radius_in = radius / 25.4
        
        # Convert angle to radians
        angle_rad = math.radians(angle)
        
        # Calculate x factor based on radius/thickness ratio
        x = 0.4 * thickness_in
        if radius_in < (2 * thickness_in):
            x = 0.3333 * thickness_in
        if radius_in > (4 * thickness_in):
            x = 0.5 * thickness_in
        
        # Calculate lengths
        material_length_in = angle_rad * (radius_in + x)
        outer_length_in = angle_rad * (radius_in + thickness_in)
        inner_length_in = angle_rad * radius_in
        
        # Convert back to mm
        material_length = material_length_in * 25.4
        outer_length = outer_length_in * 25.4
        inner_length = inner_length_in * 25.4
        
        result = {
            'success': True,
            'thickness': thickness,
            'radius': radius,
            'angle': angle,
            'material_length': round(material_length, 2),
            'outer_length': round(outer_length, 2),
            'inner_length': round(inner_length, 2)
        }
    except Exception as e:
        return api_error_response(e)
    return jsonify(result)

@app.route('/api/hardness/convert', methods=['POST'])
def convert_hardness_api():
    data = request.get_json(silent=True) or {}
    try:
        value = safe_float(data.get('value'), 'value')
        scale = data.get('scale')
        if not isinstance(scale, str):
            raise ValueError('Scale must be HRC, HB, or HV')
        conversion = convert_hardness(value, scale.upper())
        return jsonify({'success': True, 'input_value': value, 'input_scale': scale.upper(), **conversion})
    except (ValueError, TypeError) as error:
        return jsonify({'success': False, 'error': str(error)}), 400


@app.route('/api/pulleys', methods=['POST'])
def calculate_pulleys():
    data = request.get_json(silent=True) or {}
    calculation_type = data.get('type')
    
    try:
        if calculation_type == 'calculate':
            driver_rpm = safe_float(data.get('driver_rpm'), 'driver_rpm')
            driver_dia = safe_float(data.get('driver_dia'), 'driver_dia')
            driven_dia = safe_float(data.get('driven_dia'), 'driven_dia')
            distance = safe_float(data.get('distance'), 'distance')
            
            driven_rpm, belt_length = calculate2_pulleys(driver_rpm, driver_dia, driven_dia, distance)
            
            result = {
                'success': True,
                'type': 'calculate',
                'driver_rpm': driver_rpm,
                'driver_dia': driver_dia,
                'driven_dia': driven_dia,
                'distance': distance,
                'driven_rpm': round(driven_rpm, 2),
                'belt_length': round(belt_length, 2)
            }
        else:  # find_diameter
            driver_rpm = safe_float(data.get('driver_rpm'), 'driver_rpm')
            driver_dia = safe_float(data.get('driver_dia'), 'driver_dia')
            target_rpm = safe_float(data.get('target_rpm'), 'target_rpm')
            
            driven_dia = find_driven_diameter(driver_rpm, target_rpm, driver_dia)
            
            result = {
                'success': True,
                'type': 'find_diameter',
                'driver_rpm': driver_rpm,
                'driver_dia': driver_dia,
                'target_rpm': target_rpm,
                'driven_dia': round(driven_dia, 2)
            }
    except Exception as e:
        return api_error_response(e)
    return jsonify(result)

@app.route('/api/sine-bar', methods=['POST'])
def calculate_sine_bar():
    data = request.get_json(silent=True) or {}
    try:
        method = data.get('method')  # 'link' or 'contact'
        angle = safe_float(data.get('angle'), 'angle')
        big_cylinder = safe_float(data.get('big_cylinder'), 'big_cylinder')

        if method == 'link':
            center_distance = safe_float(data.get('center_distance'), 'center_distance')
            small_cylinder = 2 * center_distance * math.sin(0.5 * math.radians(angle)) + big_cylinder
            
            result = {
                'success': True,
                'method': 'link',
                'angle': angle,
                'big_cylinder': big_cylinder,
                'center_distance': center_distance,
                'small_cylinder': round(small_cylinder, 4)
            }
        else:  # contact method
            sin_value = math.sin(0.5 * math.radians(angle))
            small_cylinder = big_cylinder * (1 - sin_value) / (1 + sin_value)
            
            result = {
                'success': True,
                'method': 'contact',
                'angle': angle,
                'big_cylinder': big_cylinder,
                'small_cylinder': round(small_cylinder, 4)
            }
    except Exception as e:
        return api_error_response(e)
    return jsonify(result)

@app.route('/api/tapping-drills', methods=['POST'])
def calculate_tapping_drill():
    data = request.get_json(silent=True) or {}
    try:
        thread_strength = safe_float(data.get('thread_strength', 75), 'thread_strength')
        if not 20 < thread_strength <= 100:
            raise ValueError('Thread strength must be greater than 20% and at most 100%')

        if 'thread_id' in data:
            thread_id = safe_int(data.get('thread_id'), 'thread_id')
            pool = _thread_pool()
            if thread_id < 0 or thread_id >= len(pool.threadBin):
                raise ValueError('Unknown thread')
            thread = pool.threadBin[thread_id]
            if (not isinstance(thread.diaMM, (int, float))
                    or not isinstance(thread.pitchMM, (int, float))
                    or not math.isfinite(thread.diaMM) or not math.isfinite(thread.pitchMM)
                    or thread.diaMM <= 0 or thread.pitchMM <= 0):
                raise ValueError('Selected thread does not have usable diameter and pitch data')
            if thread.is_metric() and 'HOLTZ' in thread.name:
                raise ValueError('Unknown thread')
            thread_name = thread.name
            thread_diameter = thread.diaMM
            thread_pitch = thread.pitchMM
            unit = 'mm' if thread.is_metric() else 'in'
        else:
            thread_diameter = safe_float(data.get('thread_diameter'), 'thread_diameter')
            thread_pitch = safe_float(data.get('thread_pitch'), 'thread_pitch')
            if thread_diameter <= 0 or thread_pitch <= 0:
                raise ValueError('Thread diameter and pitch must be greater than 0')
            thread_name = None
            unit = 'mm'

        drill_diameter = MetricThread.countTapDrillSingle(
            thread_diameter, thread_pitch, thread_strength
        )
        result = {
            'success': True,
            'thread_name': thread_name,
            'thread_diameter': thread_diameter,
            'thread_pitch': thread_pitch,
            'thread_strength': thread_strength,
            'unit': unit,
            'drill_diameter': round(drill_diameter, 3),
            'drill_diameter_mm': round(drill_diameter, 3),
            'drill_diameter_in': round(drill_diameter / 25.4, 4),
        }
        return jsonify(result)
    except (ValueError, TypeError) as error:
        return jsonify({'success': False, 'error': str(error)}), 400

@app.route('/api/triangles/right', methods=['POST'])
def calculate_right_triangle():
    data = request.get_json(silent=True) or {}
    precision = data.get('precision', '10min')
    
    try:
        params = {}
        for key in ['a', 'b', 'c', 'angle_A', 'angle_B']:
            value = data.get(key)
            if value is not None and value != '':
                params[key] = safe_float(value, key)
        
        triangle = RightTriangle(precision=precision, **params)
        
        result = {
            'success': True,
            'precision': precision,
            'triangle': triangle.get_rounded_values(),
            'heights': triangle.get_all_heights(),
            'circles_geometry': triangle.get_circles_and_geometry(),
            'mollweide_valid': triangle.verify_mollweide()
        }
    except Exception as e:
        return api_error_response(e)
    return jsonify(result)

@app.route('/api/triangles/common', methods=['POST'])
def calculate_common_triangle():
    data = request.get_json(silent=True) or {}
    precision = data.get('precision', '10min')
    
    try:
        params = {}
        for key in ['a', 'b', 'c', 'angle_A', 'angle_B', 'angle_C']:
            value = data.get(key)
            if value is not None and value != '':
                params[key] = safe_float(value, key)
        
        triangle = CommonTriangle(precision=precision, **params)
        
        result = {
            'success': True,
            'precision': precision,
            'triangle': triangle.get_rounded_values(),
            'heights': triangle.get_all_heights(),
            'circles_geometry': triangle.get_circles_and_geometry(),
            'mollweide_valid': triangle.verify_mollweide(),
            'triangle_type': {
                'right': triangle.is_right_triangle(),
                'isosceles': triangle.is_isosceles(),
                'equilateral': triangle.is_equilateral()
            }
        }
    except Exception as e:
        return api_error_response(e)
    return jsonify(result)

@app.route('/api/redeni/dilution', methods=['POST'])
def calculate_dilution():
    data = request.get_json(silent=True) or {}
    
    try:
        v_start = safe_float(data.get('v_start'), 'v_start')
        c_poc = safe_float(data.get('c_poc'), 'c_poc')
        c_cil = safe_float(data.get('c_cil'), 'c_cil')
        
        v_voda = dilution(v_start, c_poc, c_cil)
        v_final = v_start + v_voda
        
        result = {
            'success': True,
            'v_start': v_start,
            'c_poc': c_poc,
            'c_cil': c_cil,
            'v_voda': round(v_voda, 4),
            'v_voda_ml': round(v_voda * 1000, 1),
            'v_final': round(v_final, 4)
        }
    except Exception as e:
        return api_error_response(e)
    return jsonify(result)

@app.route('/api/cutting-conditions/recommendations')
def cutting_conditions_recommendations():
    return jsonify({
        "materials": MATERIALS,
        "tools": TOOLS,
        "operations": OPERATIONS,
        "recommendations": get_recommendations(),
    })

@app.route('/api/cutting-conditions/calculate', methods=['POST'])
def calculate_cutting_conditions():
    data = request.get_json(silent=True) or {}
    try:
        speed_values = data.get("machine_speeds", DEFAULT_MACHINE_SPEEDS)
        if isinstance(speed_values, str):
            speed_values = [safe_float(value.strip(), "machine_speeds")
                            for value in speed_values.split(",") if value.strip()]
        elif isinstance(speed_values, list):
            speed_values = [safe_float(value, "machine_speeds") for value in speed_values]
        else:
            raise ValueError("Machine speeds must be a comma-separated string or a list")
        result = calculate_conditions(
            material=data.get("material"),
            tool=data.get("tool"),
            operation=data.get("operation"),
            diameter=safe_float(data.get("diameter"), "diameter"),
            cutting_speed=safe_float(data.get("cutting_speed"), "cutting_speed"),
            feed=safe_float(data.get("feed"), "feed"),
            machine_speeds=speed_values,
            teeth=safe_int(data.get("teeth", 1), "teeth"),
        )
        return jsonify({"success": True, **result})
    except (ValueError, TypeError) as error:
        return jsonify({"success": False, "error": str(error)}), 400

@app.route('/api/tapers/calculate', methods=['POST'])
def calculate_taper_api():
    data = request.get_json(silent=True) or {}
    try:
        result = calculate_taper(
            large_diameter=safe_float(data.get('large_diameter'), 'large_diameter'),
            small_diameter=safe_float(data.get('small_diameter'), 'small_diameter'),
            taper_length=safe_float(data.get('taper_length'), 'taper_length'),
            work_length=safe_float(data.get('work_length'), 'work_length'),
        )
        return jsonify({"success": True, **result})
    except (ValueError, TypeError) as error:
        return jsonify({"success": False, "error": str(error)}), 400

@app.route('/api/tapers/ratio-to-angle', methods=['POST'])
def taper_ratio_to_angle_api():
    data = request.get_json(silent=True) or {}
    try:
        result = ratio_to_angle(
            denominator=safe_float(data.get('ratio_denominator'), 'ratio_denominator'),
            numerator=safe_float(data.get('ratio_numerator', 1), 'ratio_numerator'),
        )
        return jsonify({"success": True, **result})
    except (ValueError, TypeError) as error:
        return jsonify({"success": False, "error": str(error)}), 400

@app.route('/api/tapers/angle-to-ratio', methods=['POST'])
def taper_angle_to_ratio_api():
    data = request.get_json(silent=True) or {}
    try:
        result = angle_to_ratio(safe_float(data.get('included_angle_deg'), 'included_angle_deg'))
        return jsonify({"success": True, **result})
    except (ValueError, TypeError) as error:
        return jsonify({"success": False, "error": str(error)}), 400

@app.route('/api/redeni/mixing', methods=['POST'])
def calculate_mixing():
    data = request.get_json(silent=True) or {}
    
    try:
        v_cil = safe_float(data.get('v_cil'), 'v_cil')
        c_poc = safe_float(data.get('c_poc'), 'c_poc')
        c_cil = safe_float(data.get('c_cil'), 'c_cil')
        
        v_alkohol, v_voda = mixing(v_cil, c_poc, c_cil)
        
        result = {
            'success': True,
            'v_cil': v_cil,
            'c_poc': c_poc,
            'c_cil': c_cil,
            'v_alkohol': round(v_alkohol, 4),
            'v_alkohol_ml': round(v_alkohol * 1000, 1),
            'v_voda': round(v_voda, 4),
            'v_voda_ml': round(v_voda * 1000, 1)
        }
    except Exception as e:
        return api_error_response(e)
    return jsonify(result)

if __name__ == '__main__':
    # Dev entrypoint only. In production the app runs under gunicorn
    # (see Dockerfile CMD) and FLASK_DEBUG must never be enabled there.
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=str(os.environ.get('FLASK_DEBUG', '0')).lower() in ('1', 'true', 'yes'),
    )