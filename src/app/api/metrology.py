"""Metrology endpoints: sine bar, hardness conversion, tapers."""

import math

from flask import Blueprint, jsonify, request

from app.common import api_error_response, safe_float
from tapers import angle_to_ratio, calculate_taper, ratio_to_angle
from hardness_conversion import convert_hardness
from reamer_allowance import calculate as reamer_calculate
from sine_bar_diagram import render as render_sine_bar_diagram
from sineBar import validate_sine_bar_geometry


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
            sin_half = math.sin(math.radians(angle) / 2)
            small_cylinder = 2 * center_distance * sin_half + big_cylinder

            # rollers must not overlap: L >= (d1 + d2) / 2.  Substituting
            # d2 = 2 L sin(a/2) + d1 gives L * (1 - sin(a/2)) >= d1.
            min_center = big_cylinder / (1 - sin_half)
            if center_distance + 1e-9 < min_center:
                raise ValueError(
                    "centre distance {} is too small: rollers would overlap "
                    "(need at least {:.2f})".format(center_distance, min_center))

            result = {
                'success': True,
                'method': 'link',
                'angle': angle,
                'big_cylinder': big_cylinder,
                'center_distance': center_distance,
                'small_cylinder': round(small_cylinder, 4),
                # smallest L with L >= (d1 + d2)/2, i.e. L * (1 - sin(a/2)) >= d1
                'min_center_distance': round(min_center, 4),
                'diagram': render_sine_bar_diagram(angle, big_cylinder, small_cylinder,
                                                   center_distance,
                                                   lang=data.get('lang', 'cz'),
                                                   method='link'),
            }
        else:  # contact method
            sin_value = math.sin(0.5 * math.radians(angle))
            small_cylinder = big_cylinder * (1 - sin_value) / (1 + sin_value)

            # the rollers touch, so the centre distance is exactly (d1 + d2) / 2
            center_distance = (big_cylinder + small_cylinder) / 2
            validate_sine_bar_geometry(angle, big_cylinder, small_cylinder, center_distance)

            result = {
                'success': True,
                'method': 'contact',
                'angle': angle,
                'big_cylinder': big_cylinder,
                'center_distance': round(center_distance, 4),
                'small_cylinder': round(small_cylinder, 4),
                'diagram': render_sine_bar_diagram(angle, big_cylinder, small_cylinder,
                                                   center_distance,
                                                   lang=data.get('lang', 'cz'),
                                                   method='contact'),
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


@bp.route('/api/reamers/calculate', methods=['POST'])
def calculate_reamers():
    """Reamer allowance for a metric H-hole: tolerance, pre-drill, stock."""
    data = request.get_json(silent=True) or {}
    try:
        diameter = safe_float(data.get('diameter'), 'diameter')
        grade = str(data.get('grade', 'H7')).upper()
        result = reamer_calculate(diameter, grade)
    except Exception as e:
        return api_error_response(e)
    return jsonify({'success': True, **{k: round(v, 4) if isinstance(v, float) else v
                                        for k, v in result.items()}})
