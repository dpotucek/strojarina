"""Classic mechanics endpoints: belt pulleys, triangle geometry."""

from flask import Blueprint, jsonify, request

from app.common import api_error_response, safe_float
from pulleys import calculate2_pulleys, calculate_compound_pulleys, find_driven_diameter
from triangle_diagram import render as render_triangle_diagram
from triangles import CommonTriangle, IsoscelesTriangle, RightTriangle, PrecisionSettings


bp = Blueprint('mechanics', __name__)


@bp.route('/api/pulleys', methods=['POST'])
def calculate_pulleys():
    data = request.get_json(silent=True) or {}
    calculation_type = data.get('type')

    try:
        if calculation_type == 'compound':
            driver_rpm = safe_float(data.get('driver_rpm'), 'driver_rpm')
            d1 = safe_float(data.get('d1'), 'd1')
            d2 = safe_float(data.get('d2'), 'd2')
            d3 = safe_float(data.get('d3'), 'd3')
            d4 = safe_float(data.get('d4'), 'd4')
            c1 = safe_float(data.get('c1'), 'c1')
            c2 = safe_float(data.get('c2'), 'c2')

            n2, n4, ratio, length1, length2 = calculate_compound_pulleys(
                driver_rpm, d1, d2, d3, d4, c1, c2)

            result = {
                'success': True,
                'type': 'compound',
                'driver_rpm': driver_rpm,
                'd1': d1, 'd2': d2, 'd3': d3, 'd4': d4,
                'c1': c1, 'c2': c2,
                'n2': round(n2, 2),
                'n4': round(n4, 2),
                'ratio': round(ratio, 3),
                'belt_length1': round(length1, 2),
                'belt_length2': round(length2, 2)
            }
        elif calculation_type == 'calculate':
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


DIAGRAM_KEYS = {
    'a': 'A', 'b': 'B', 'c': 'C',
    'angle_A': 'alpha', 'angle_B': 'beta', 'angle_C': 'gamma',
}


def _triangle_diagram_values(triangle):
    """Sides and angles of a solved triangle, keyed as the diagram expects.

    API/module keys are lower-case (a, b, c, angle_A, angle_B, angle_C), the
    diagram uses upper-case sides A, B, C and Greek angle names.
    """
    sides = {'A': triangle.a, 'B': triangle.b, 'C': triangle.c}
    angles = {'alpha': triangle.angle_A, 'beta': triangle.angle_B, 'gamma': triangle.angle_C}
    return sides, angles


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

        sides, angles = _triangle_diagram_values(triangle)
        result = {
            'success': True,
            'precision': precision,
            'triangle': triangle.get_rounded_values(),
            'heights': triangle.get_all_heights(),
            'circles_geometry': triangle.get_circles_and_geometry(),
            'mollweide_valid': triangle.verify_mollweide(),
            'given': sorted(params.keys()),
            'diagram': render_triangle_diagram(
                sides, angles, given=[DIAGRAM_KEYS[k] for k in params],
                lang=data.get('lang', 'cz'), kind='right',
                digits=PrecisionSettings.get_digits(precision)),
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

        sides, angles = _triangle_diagram_values(triangle)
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
            },
            'given': sorted(params.keys()),
            'diagram': render_triangle_diagram(
                sides, angles, given=[DIAGRAM_KEYS[k] for k in params],
                lang=data.get('lang', 'cz'), kind='general',
                digits=PrecisionSettings.get_digits(precision)),
        }
    except Exception as e:
        return api_error_response(e)
    return jsonify(result)


@bp.route('/api/triangles/isosceles', methods=['POST'])
def calculate_isosceles_triangle():
    data = request.get_json(silent=True) or {}
    precision = data.get('precision', '10min')

    try:
        params = {}
        for key in ['a', 'b', 'c', 'angle_A', 'angle_B', 'angle_C']:
            value = data.get(key)
            if value is not None and value != '':
                params[key] = safe_float(value, key)

        triangle = IsoscelesTriangle(precision=precision, **params)

        sides, angles = _triangle_diagram_values(triangle)
        result = {
            'success': True,
            'precision': precision,
            'triangle': triangle.get_rounded_values(),
            'heights': triangle.get_all_heights(),
            'height_to_base': triangle.get_height_to_base(),
            'circles_geometry': triangle.get_circles_and_geometry(),
            'mollweide_valid': triangle.verify_mollweide(),
            'given': sorted(params.keys()),
            'diagram': render_triangle_diagram(
                sides, angles, given=[DIAGRAM_KEYS[k] for k in params],
                lang=data.get('lang', 'cz'), kind='isosceles',
                digits=PrecisionSettings.get_digits(precision)),
        }
    except Exception as e:
        return api_error_response(e)
    return jsonify(result)
