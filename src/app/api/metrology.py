"""Metrology endpoints: sine bar, hardness conversion, tapers."""

import math

from flask import Blueprint, jsonify, request

from app.common import api_error_response, safe_float
from tapers import angle_to_ratio, calculate_taper, ratio_to_angle
from hardness_conversion import convert_hardness


bp = Blueprint('metrology', __name__)


@bp.route('/api/sine-bar', methods=['POST'])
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


@bp.route('/api/hardness/convert', methods=['POST'])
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


@bp.route('/api/tapers/calculate', methods=['POST'])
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


@bp.route('/api/tapers/ratio-to-angle', methods=['POST'])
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


@bp.route('/api/tapers/angle-to-ratio', methods=['POST'])
def taper_angle_to_ratio_api():
    data = request.get_json(silent=True) or {}
    try:
        result = angle_to_ratio(safe_float(data.get('included_angle_deg'), 'included_angle_deg'))
        return jsonify({"success": True, **result})
    except (ValueError, TypeError) as error:
        return jsonify({"success": False, "error": str(error)}), 400
