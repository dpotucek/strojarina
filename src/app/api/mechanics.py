"""Classic mechanics endpoints: belt pulleys, triangle geometry."""

from flask import Blueprint, jsonify, request

from app.common import api_error_response, safe_float
from pulleys import calculate2_pulleys, find_driven_diameter
from triangles import CommonTriangle, RightTriangle


bp = Blueprint('mechanics', __name__)


@bp.route('/api/pulleys', methods=['POST'])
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


@bp.route('/api/triangles/right', methods=['POST'])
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


@bp.route('/api/triangles/common', methods=['POST'])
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
