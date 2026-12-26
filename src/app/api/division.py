"""Division head and division plate calculations."""


from flask import Blueprint, jsonify, request

from app.common import api_error_response, safe_float, safe_int
from deleni import DeliciHlava
from division_plate_diagram import render as render_plate_diagram
from DivisionPlatePlain import calculate_disks_radius


bp = Blueprint('division', __name__)


@bp.route('/api/pocty', methods=['POST'])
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


@bp.route('/api/deleni', methods=['POST'])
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


@bp.route('/api/options')
def get_options():
    hlava = DeliciHlava()
    return jsonify({
        'diry': list(hlava.diry),
        'diry2': list(hlava.diry2)
    })


@bp.route('/api/division-plate', methods=['POST'])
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
            'small_disk_diameter': round(small_disk_diameter, 4),
            'diagram': render_plate_diagram(divisions, diameter, small_disk_radius,
                                            lang=data.get('lang', 'cz')),
        }
    except Exception as e:
        return api_error_response(e)
    return jsonify(result)
